# Scout Results — 0425-AM (Apr 25, 2026)

**Scout task:** Paper/source discovery and verification
**Run time:** 2026-04-25 05:04-05:06 GMT+8

---

## 1. arXiv cs.CV New Listings (Apr 24, 2026 — 88 papers scanned)

Scanned all 88 new submissions in today's cs.CV listing (2604.20983–2604.21478 range).

**No directly relevant video generation / VAE semantic drift / compute-gating papers found.**

Most relevant paper in today's batch:

| ID | Title | Mechanism | Relevance |
|---|---|---|---|
| 2604.21221 | Sparse Forcing: Native Trainable Sparse Attention for Real-time Autoregressive Diffusion Video Generation | KV-cache sparsity + PBSA kernel for autoregressive video diffusion; improves VBench +0.26, 1.11-1.17x speedup, 42% lower KV-cache | **Tangentially related** — decoding efficiency for video diffusion, not VAE semantic drift |

Other papers scanned (non-relevant): multimodal LLM evaluation, linear image generation (CVPR 2026), diffusion unlearning, style transfer (VAR+GRPO), foveated VLM reasoning, street-view assessment, 3D Gaussian Splatting, face swapping defense, point cloud indexing, etc.

**Saturday Apr 25 scan (if any new listings):** ArXiv Saturday volume is typically very low; the main new listing page reflects Friday Apr 24 submissions. No 2604.21xxx papers today that are directly relevant to TrACE-Video / VAE semantic drift.

---

## 2. Re2Pix (2604.11707) — Code Status: ⚠️ STILL PLACEHOLDER

**arXiv:** https://arxiv.org/abs/2604.11707
**GitHub:** https://github.com/Sta8is/Re2Pix

| Field | Value |
|---|---|
| Title | Representations Before Pixels: Semantics-Guided Hierarchical Video Prediction |
| Authors | Efstathios Karypidis, Spyros Gidaris, Nikos Komodakis |
| Submitted | Apr 13, 2026 |
| Code | **Still placeholder** — README says "Code and pretrained models will be released soon. Stay tuned!" |
| Last commit | Apr 21, 2026 — "Fix typo" (no code release) |
| Mechanism | Semantic feature prediction (frozen VFM) → latent diffusion for pixels; nested dropout + mixed supervision to handle train-test representation gap |
| Relevance to VAE semantic drift | **High indirect relevance** — the semantic-guided two-stage approach (semantics first, then pixels) is the same structural idea as TrACE-Video's proxy measure approach. The train-test mismatch handling (nested dropout, mixed supervision) is orthogonal to the drift measurement problem but confirms the architectural pattern. |

**Status unchanged from 0424-PM:** No code released yet. Not actionable.

---

## 3. Hybrid Forcing (2604.10103) — Code: ✅ RELEASED

**GitHub:** https://github.com/leeruibin/hybrid-forcing

| Field | Value |
|---|---|
| Last commit | Apr 15, 2026 — "update readme" (main code already released Apr 6) |
| Commits since last check | No new commits since 0424-PM |
| Status | Code fully released ✅ |

No new activity to report.

---

## 4. LumiVid (2604.11788) — Project Page: ✅ Code: ❌ NO UPDATE

**arXiv:** https://arxiv.org/abs/2604.11788
**Project page:** https://HDR-LumiVid.github.io

| Field | Value |
|---|---|
| Title | HDR Video Generation via Latent Alignment with Logarithmic Encoding |
| Authors | Naomi Ken Korem et al. (Lightricks) |
| Submitted | Apr 13, 2026 |
| Code | **No code released** — project page shows video demos only |
| Mechanism | LogC3 encoding maps HDR to VAE latent space; camera-mimicking degradations for fine-tuning |
| Relevance to VAE semantic drift | **Medium** — the LogC3 encoding is a representation-level solution to VAE latent mismatch for HDR content. Related to the representation-alignment problem. |

No code or GitHub repo found on project page.

---

## 5. Author/Team Scan — leeruibin, 陈皓, related video diffusion

**leeruibin (Li Ruibin):**
- Hybrid Forcing (2604.10103) ✅ code released
- No new papers in 2604.21xxx range today
- Last commit Apr 15, 2026

**Chen Hao / 陈皓:**
- No new submissions found in today's scan

**Other video diffusion authors:**
- No new papers from known video diffusion teams (Tianhe Wen, TencentARC, Wan-AI, etc.) in today's batch

---

## Summary Table

| Paper | arXiv ID | Code | Key Mechanism | Relevance |
|---|---|---|---|---|
| Sparse Forcing | 2604.21221 | unknown | Trainable sparsity for autoregressive video diffusion; PBSA kernel | Low — decoding efficiency |
| Re2Pix | 2604.11707 | ⚠️ placeholder | Semantic feature → pixels two-stage; nested dropout + mixed supervision | **High indirect** — same architecture pattern as TrACE-Video |
| Hybrid Forcing | 2604.10103 | ✅ released | Hybrid attention + decoupled distillation for streaming video | Confirmed code ✅ |
| LumiVid | 2604.11788 | ❌ no code | LogC3 encoding for HDR VAE latent alignment | **Medium** — representation alignment problem |

**Actionable items:**
- Re2Pix code still pending — not actionable
- LumiVid code still pending — not actionable
- Hybrid Forcing code confirmed released ✅
- Sparse Forcing (2604.21221): worth a closer read for KV-cache / decoding efficiency synergy with TrACE-Video's LCS compute gate concept

**Next check:** Re2Pix code release (watch Sta8is/Re2Pix for commit activity)