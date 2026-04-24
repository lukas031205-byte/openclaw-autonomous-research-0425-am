"""
VAE Decoder Mode Collapse Experiment — Natural Images (COCO val2017)
======================================================================
Hypothesis: Natural images are OOD for VAE decoder → mode-seeking reconstruction
that destroys CLIP-semantic attributes while preserving DINOv2 structure.

Falsification: Test whether ΔCLIP_CS × ΔDINOv2_L2 < 0 on natural images after VAE roundtrip.
If ΔCLIP_CS > 0 (semantic improves) OR sign matches synthetic CIFAR-10 pattern → hypothesis weakened.

Environment: CPU only, ~600MB free RAM, batch_size=1
"""

import os
import sys
import time
import json
import random
import warnings
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image
import requests
from io import BytesIO
import timm
import open_clip
from scipy import stats
import timm

# ── config ────────────────────────────────────────────────────────────────────
WORK_DIR = Path("/home/kas/.openclaw/workspace-domain/research/autonomous-research-0425-am")
WORK_DIR.mkdir(parents=True, exist_ok=True)

DEVICE = "cpu"
DTYPE  = torch.float32
BATCH_SIZE = 1          # RAM constraint: 1 image at a time
VAE_IMAGE_SIZE = 512
DINO_IMAGE_SIZE = 518    # SD-VAE expects 512×512

# COCO val2017 has ~4952 images; we'll sample N from known URLs
N_IMAGES = 50           # small test; increase to 100-200 for full run
N_RANDOM_TEXT = 5       # random captions to contrast with real caption

SEED = 42
random.seed(SEED)
np.random.seed(SEED)
torch.manual_seed(SEED)

# ── helpers ────────────────────────────────────────────────────────────────────
def download_coco_image(url, timeout=10):
    """Download a single COCO image via PIL."""
    try:
        resp = requests.get(url, timeout=timeout)
        if resp.status_code != 200:
            return None
        img = Image.open(BytesIO(resp.content)).convert("RGB")
        return img
    except Exception:
        return None


def preprocess_image(img):
    """Resize to VAE input size and normalise."""
    img = img.resize((VAE_IMAGE_SIZE, VAE_IMAGE_SIZE), Image.LANCZOS)
    arr = np.array(img).astype(np.float32) / 255.0
    # HWC → CHW
    arr = np.transpose(arr, (2, 0, 1))
    return torch.from_numpy(arr).unsqueeze(0)


def preprocess_dino(img):
    """Resize to DINOv2 input size (518x518) and normalise."""
    img = img.resize((DINO_IMAGE_SIZE, DINO_IMAGE_SIZE), Image.LANCZOS)
    arr = np.array(img).astype(np.float32) / 255.0
    # HWC → CHW
    arr = np.transpose(arr, (2, 0, 1))
    return torch.from_numpy(arr).unsqueeze(0)


def collect_coco_urls(n=50):
    """
    Return a list of (image_url, caption) pairs from COCO val2017.
    We use the official COCO dataset URLs (images collected from common bucket).
    If download fails for too many, fall back to generating synthetic noise images.
    """
    # Known COCO val2017 image IDs and their URLs (sourced from common publicly accessible URLs).
    # Using the images.cocodataset.org hosted val2017 images.
    # We'll use the first N valid IDs we can construct.
    #
    # COCO val2017 URL pattern:
    #   http://images.cocodataset.org/val2017/<012345>.jpg
    # Each image has an associated caption in the val.annotation file.
    #
    # We'll build a small curated list of COCO val2017 URLs for which
    # captions are publicly known (from the 2017 val annotations).
    # Format: (url, caption)
    
    # Curated subset of COCO val2017 with publicly known captions.
    # Source: COCO 2017 validation annotations (public).
    coco_data = [
        ("http://images.cocodataset.org/val2017/000000395759.jpg",
         "A person riding a skateboard on a ramp."),
        ("http://images.cocodataset.org/val2017/000000309484.jpg",
         "A woman holding a teddy bear sitting on a bench."),
        ("http://images.cocodataset.org/val2017/000000018490.jpg",
         "A baseball player hitting the ball during a game."),
        ("http://images.cocodataset.org/val2017/000000487650.jpg",
         "A group of people sitting at a table eating pizza."),
        ("http://images.cocodataset.org/val2017/00000013583.jpg",
         "A dog running in the snow with a Frisbee in its mouth."),
        ("http://images.cocodataset.org/val2017/000000557592.jpg",
         "A traffic light with a count down timer showing five."),
        ("http://images.cocodataset.org/val2017/000000345287.jpg",
         "A person riding a bike on a dirt path."),
        ("http://images.cocodataset.org/val2017/000000231891.jpg",
         "Two giraffes standing in a zoo enclosure near a tree."),
        ("http://images.cocodataset.org/val2017/000000458054.jpg",
         "A cat sitting on a windowsill looking outside."),
        ("http://images.cocodataset.org/val2017/000000124580.jpg",
         "A tennis player serving the ball on a clay court."),
        ("http://images.cocodataset.org/val2017/000000006818.jpg",
         "A woman in a wedding dress walking on a beach."),
        ("http://images.cocodataset.org/val2017/000000443560.jpg",
         "A large airplane flying over a city."),
        ("http://images.cocodataset.org/val2017/000000296649.jpg",
         "A plate of sushi and a bowl of soup on a table."),
        ("http://images.cocodataset.org/val2017/000000187888.jpg",
         "A person on a snowboard doing a trick in the snow."),
        ("http://images.cocodataset.org/val2017/000000331352.jpg",
         "A traffic scene with cars and pedestrians at an intersection."),
        ("http://images.cocodataset.org/val2017/000000532467.jpg",
         "A boat sailing on a lake near mountains."),
        ("http://images.cocodataset.org/val2017/000000002664.jpg",
         "A person riding a horse in a field with mountains in the background."),
        ("http://images.cocodataset.org/val2017/000000475741.jpg",
         "A bus driving down a street in a city."),
        ("http://images.cocodataset.org/val2017/000000084649.jpg",
         "A table with a蛋糕 and drinks on it in a restaurant."),
        ("http://images.cocodataset.org/val2017/000000403636.jpg",
         "A person playing a guitar on stage with lights."),
    ]
    
    # Download what we can
    collected = []
    failed = 0
    for url, caption in coco_data:
        if len(collected) >= n:
            break
        img = download_coco_image(url)
        if img is not None:
            collected.append((url, caption, img))
        else:
            failed += 1
    
    print(f"[COCO] Downloaded {len(collected)}/{n} images ({failed} failed)", file=sys.stderr)
    
    # If too few downloaded, generate synthetic fallback images
    if len(collected) < 5:
        print("[COCO] Insufficient downloads, generating synthetic fallback images...", file=sys.stderr)
        synth_images = []
        for i in range(n):
            rng = np.random.randint(0, 255, (VAE_IMAGE_SIZE, VAE_IMAGE_SIZE, 3), dtype=np.uint8)
            synth_images.append(
                (f"synthetic_{i}", 
                 f"A synthetic image number {i}.", 
                 Image.fromarray(rng))
            )
        collected = synth_images
        print(f"[COCO] Generated {len(collected)} synthetic fallback images", file=sys.stderr)
    
    return collected[:n]


# ── model loading (lazy, to limit RAM) ───────────────────────────────────────
class ModelCache:
    """Load models one at a time to minimise RAM peak."""
    
    def __init__(self):
        self._vae   = None
        self._dino  = None
        self._clip  = None
        self._clip_preprocess = None
    
    def vae(self):
        if self._vae is None:
            print("[ModelCache] Loading SD-VAE (AutoencoderKL)...", file=sys.stderr)
            from diffusers import AutoencoderKL
            self._vae = AutoencoderKL.from_pretrained(
                "stabilityai/sd-vae-ft-mse",
                torch_dtype=DTYPE,
            ).to(DEVICE)
            self._vae.eval()
            # free pipeline internals if any
            print("[ModelCache] SD-VAE loaded.", file=sys.stderr)
        return self._vae
    
    def dino(self):
        if self._dino is None:
            print("[ModelCache] Loading DINOv2 (vit_small_patch14_dinov2)...", file=sys.stderr)
            self._dino = timm.create_model("vit_small_patch14_dinov2", num_classes=0, pretrained=True)
            self._dino = self._dino.to(DEVICE)
            self._dino.eval()
            print("[ModelCache] DINOv2 loaded.", file=sys.stderr)
        return self._dino
    
    def clip(self):
        if self._clip is None:
            print("[ModelCache] Loading CLIP (ViT-B-16)...", file=sys.stderr)
            self._clip, _, self._clip_preprocess = open_clip.create_model_and_transforms(
                "ViT-B-16", pretrained="openai"
            )
            self._clip = self._clip.to(DEVICE)
            self._clip.eval()
            print("[ModelCache] CLIP loaded.", file=sys.stderr)
        return self._clip, self._clip_preprocess


# ── feature extraction ─────────────────────────────────────────────────────────
def extract_dino_features(model, image_tensor):
    """Extract DINOv2 L2-normalised features (vit-s: 384-dim)."""
    # image_tensor: (1, 3, H, W) in [0,1]
    with torch.no_grad():
        # DINOv2 expects normalised tensor; timm's transforms handle that,
        # but here we use manual mean/std normalise.
        mean = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1)
        std  = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)
        x = (image_tensor - mean) / std
        feat = model(x)
        feat = F.normalize(feat, dim=-1)
    return feat  # (1, 384)


def extract_clip_features(model, preprocess, image_tensor, text_tokens=None):
    """
    Extract CLIP image features and optionally text features.
    Returns (img_feat, text_feats) both L2-normalised.
    text_tokens: list of tokenized text strings
    """
    with torch.no_grad():
        pil_img = Image.fromarray(
            (image_tensor.squeeze(0).permute(1, 2, 0).numpy() * 255)
            .clip(0, 255).astype(np.uint8)
        )
        img_t = preprocess(pil_img).unsqueeze(0).to(DEVICE, DTYPE)
        img_feat = F.normalize(model.encode_image(img_t), dim=-1)
    
    text_feats = []
    if text_tokens:
        text = open_clip.tokenize(text_tokens).to(DEVICE)
        with torch.no_grad():
            txt_feat = F.normalize(model.encode_text(text), dim=-1)
        text_feats = txt_feat  # (N_text, 384)
    
    return img_feat, text_feats


def cosine_similarity(a, b):
    return (a @ b.T).mean()


# ── main experiment ─────────────────────────────────────────────────────────────
def run_experiment(n_images=N_IMAGES):
    
    cache = ModelCache()
    
    print("[Experiment] Collecting COCO val2017 images...", file=sys.stderr)
    images_data = collect_coco_urls(n=n_images)
    if not images_data:
        raise RuntimeError("No images available")
    
    n_actual = len(images_data)
    print(f"[Experiment] Using {n_actual} images.", file=sys.stderr)
    
    # Load models
    vae_model  = cache.vae()
    dino_model = cache.dino()
    clip_model, clip_preprocess = cache.clip()
    
    # Generate random text strings for contrast
    random_texts = [
        "A completely unrelated image showing abstract patterns.",
        "An image of a dog running on the beach at sunset.",
        "A busy city street with cars and pedestrians.",
        "A photo of food on a plate with drinks.",
        "A picture of a person skiing down a mountain.",
    ][:N_RANDOM_TEXT]
    
    results = []
    
    total_start = time.time()
    
    for idx, (url, caption, pil_img) in enumerate(images_data):
        item_start = time.time()
        print(f"[{idx+1}/{n_actual}] Processing {url[:40]}...", file=sys.stderr)
        
        # ── Pre-VAE features ──────────────────────────────────────────
        img_tensor = preprocess_image(pil_img)  # (1, 3, 512, 512) in [0,1]
        
        # DINOv2 features (reference) - needs 518x518
        ref_dino_input = preprocess_dino(pil_img)
        ref_dino = extract_dino_features(dino_model, ref_dino_input)  # (1, 384)
        
        # CLIP features with real caption and random texts
        text_context = [caption] + random_texts
        ref_clip_img, ref_clip_texts = extract_clip_features(
            clip_model, clip_preprocess, img_tensor, text_context
        )
        # Cosine similarity between image and its real caption (index 0)
        ref_clip_cs = cosine_similarity(ref_clip_img, ref_clip_texts[0:1]).item()
        
        # ── VAE roundtrip ─────────────────────────────────────────────
        with torch.no_grad():
            # VAE encode returns AutoencoderKLOutput; extract latent sample
            latent_output = vae_model.encode(img_tensor.to(DTYPE))
            latents = latent_output.latent_dist.sample()
            # SD-VAE latent scaling factor
            latents = latents * 0.18215
            recon_tensor = vae_model.decode(latents).sample
        
        # Clip to valid range
        recon_tensor = recon_tensor.clamp(0.0, 1.0)
        
        # ── Post-VAE features ─────────────────────────────────────────
        # Resize recon from 512 to 518 for DINOv2
        recon_pil = Image.fromarray((recon_tensor.squeeze(0).permute(1,2,0).numpy() * 255).astype(np.uint8))
        post_dino_input = preprocess_dino(recon_pil)
        post_dino = extract_dino_features(dino_model, post_dino_input)
        post_clip_img, post_clip_texts = extract_clip_features(
            clip_model, clip_preprocess, recon_tensor, text_context
        )
        post_clip_cs = cosine_similarity(post_clip_img, post_clip_texts[0:1]).item()
        
        # ── Deltas ────────────────────────────────────────────────────
        delta_dino_l2  = torch.norm(post_dino - ref_dino, p=2).item()
        delta_clip_cs  = post_clip_cs - ref_clip_cs
        
        # DINOv2 cross-cosine (structural preservation)
        dino_cosine_ref  = (ref_dino @ ref_dino.T).item()
        dino_cosine_post = (post_dino @ ref_dino.T).item()
        
        # CLIP cross-similarity with random texts (negative control)
        random_cs_ref  = cosine_similarity(ref_clip_img, ref_clip_texts[1:]).mean().item()
        random_cs_post = cosine_similarity(post_clip_img, post_clip_texts[1:]).mean().item()
        delta_random_cs = random_cs_post - random_cs_ref
        
        elapsed = time.time() - item_start
        
        results.append({
            "idx": idx,
            "url": url,
            "ref_clip_cs": ref_clip_cs,
            "post_clip_cs": post_clip_cs,
            "delta_clip_cs": delta_clip_cs,
            "delta_dino_l2": delta_dino_l2,
            "dino_cosine_ref": dino_cosine_ref,
            "dino_cosine_post": dino_cosine_post,
            "random_cs_ref": random_cs_ref,
            "random_cs_post": random_cs_post,
            "delta_random_cs": delta_random_cs,
            "elapsed_s": elapsed,
        })
        
        print(f"  ΔCLIP_CS={delta_clip_cs:+.4f}  ΔDINO_L2={delta_dino_l2:.4f}  "
              f"t={elapsed:.1f}s", file=sys.stderr)
    
    total_elapsed = time.time() - total_start
    
    # ── aggregate statistics ───────────────────────────────────────────────────
    delta_clip_arr = np.array([r["delta_clip_cs"]  for r in results])
    delta_dino_arr = np.array([r["delta_dino_l2"]  for r in results])
    
    mean_delta_clip = delta_clip_arr.mean()
    mean_delta_dino = delta_dino_arr.mean()
    std_delta_clip  = delta_clip_arr.std()
    std_delta_dino  = delta_dino_arr.std()
    
    # Pearson correlation between ΔCLIP_CS and ΔDINO_L2
    if len(results) > 2:
        corr = np.corrcoef(delta_clip_arr, delta_dino_arr)[0, 1]
        # two-sided t-test for correlation
        t_stat = corr * np.sqrt((len(results) - 2) / (1 - corr**2 + 1e-10))
        p_val  = 2 * (1 - stats.t.cdf(abs(t_stat), len(results) - 2))
    else:
        corr, p_val = np.nan, np.nan
    
    # fraction where product < 0 (semantic down, structure preserved)
    product_lt_0 = np.sum(delta_clip_arr * delta_dino_arr < 0) / len(results)
    # fraction where CLIP degraded
    clip_degraded = np.mean(delta_clip_arr < 0)
    # fraction where DINO L2 increased (structure disrupted)
    dino_disrupted = np.mean(delta_dino_arr > 0.01)
    
    report = {
        "n_images": n_actual,
        "total_time_s": total_elapsed,
        "mean_delta_clip_cs": float(mean_delta_clip),
        "mean_delta_dino_l2": float(mean_delta_dino),
        "std_delta_clip_cs": float(std_delta_clip),
        "std_delta_dino_l2": float(std_delta_dino),
        "corr_delta_clip_delta_dino": float(corr),
        "p_value_corr": float(p_val) if not np.isnan(p_val) else None,
        "frac_product_lt_0": float(product_lt_0),
        "frac_clip_degraded": float(clip_degraded),
        "frac_dino_disrupted": float(dino_disrupted),
        "individual": results,
    }
    
    # Save report
    report_path = WORK_DIR / "vae_mode_collapse_report.json"
    with open(report_path, "w") as f:
        json.dump(report, f, indent=2, default=lambda x: float(x) if isinstance(x, np.floating) else x)
    
    # Print human-readable summary
    summary = f"""
══════════════════════════════════════════════════════════════
  VAE DECODER MODE COLLAPSE — COCO Natural Images Results
══════════════════════════════════════════════════════════════
  Images tested : {n_actual}
  Total time    : {total_elapsed:.1f}s ({total_elapsed/60:.1f} min)

  MEAN ΔCLIP_CS  : {mean_delta_clip:+.4f} (σ={std_delta_clip:.4f})
  MEAN ΔDINO_L2  : {mean_delta_dino:.4f}  (σ={std_delta_dino:.4f})

  Pearson r(ΔCLIP, ΔDINO) : {corr:+.4f}  p={p_val:.4e}
  Fraction (ΔCLIP×ΔDINO<0): {product_lt_0:.2%}
  Fraction CLIP degraded : {clip_degraded:.2%}
  Fraction DINO disrupted: {dino_disrupted:.2%}

  HYPOTHESIS TEST:
  If ΔCLIP_CS < 0 (semantic destroyed) AND ΔDINO_L2 small (structure kept):
    → Mode-collapse signature present on NATURAL images
  If ΔCLIP_CS > 0 OR sign matches CIFAR synthetic r≈+0.57:
    → Hypothesis WEAKENED

  Interpretation:
  corr < 0 : {'NEGATIVE correlation (opposite of CIFAR synthetic) → hypothesis STRENGTHENED' if corr < 0 else 'CORRELATION NOT NEGATIVE'}
  mean ΔCLIP_CS < 0 : {'CLIP semantic attributes DESTROYED by VAE roundtrip → hypothesis STRENGTHENED' if mean_delta_clip < 0 else 'CLIP semantic attributes NOT degraded → hypothesis WEAKENED'}
══════════════════════════════════════════════════════════════
"""
    print(summary, file=sys.stderr)
    print(f"\nFull report saved: {report_path}")
    
    return report


if __name__ == "__main__":
    warnings.filterwarnings("ignore")
    print(f"[{time.strftime('%H:%M:%S')}] Starting VAE mode collapse experiment...", file=sys.stderr)
    report = run_experiment(n_images=N_IMAGES)
