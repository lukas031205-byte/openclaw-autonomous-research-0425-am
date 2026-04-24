# Synapse Retrospective — 0425-AM Window

**Theme:** System reliability, error propagation, and GPU dependency

---

## What Went Well

1. **Error propagation caught early**: The Re2Pix code release error (false claim in 0424-PM window) was caught by direct web verification in this window. This prevented a factual error from reaching arXiv submission.

2. **Multi-layer verification works**: Tavily → web_fetch → direct GitHub verification caught the discrepancy. The error propagated from Scout (0424-PM) → Kernel update (0424-PM) → paper v8 (0424-PM) → would have reached arXiv submission if not caught.

3. **Autonomous experiment ran successfully**: Despite 3 bugs (timm import, DINO image size, VAE output type), the Kernel experiment completed 3/5 images and produced interpretable results.

4. **Saturday consolidation mode appropriate**: No new papers found, arxiv volume very low. Correct to focus on consolidation over new exploration.

---

## What Needs Improvement

1. **Subagent session tracking unreliable**: sessions_list timed out repeatedly, making it hard to track Scout/Kernel progress. Kernel subagent was actually running but sessions_list showed nothing.

2. **Scout subagent speed**: Scout took 2+ minutes for what turned out to be simple arxiv scanning. Tavily exhaustion also limited Scout's effectiveness.

3. **Kernel experiment bugs**: 3 bugs in generated code (import missing, wrong image size, wrong VAE output type). These were all catchable with better prompt engineering or environment verification before code generation.

4. **Experiment timeout**: 300s timeout too short for CLIP ViT-B/16 on CPU (~75s/image). Should have used 600s or reduced model size in prompt.

---

## Systemic Observations

1. **GPU unavailability is now a 5+ day pattern**: All GPU-blocked threads remain blocked. This is affecting TrACE-Video treatment validation, Idea-B COCO toy, CNLSA GPU validation. The research program has shifted to methodology-only framing.

2. **arXiv direct is the only viable path**: As of Apr 25, no CVPR 2026 workshops likely have open deadlines. The paper's methodology framing is appropriate for arXiv.

3. **Memory sedimentation working**: Re2Pix error was caught because I verified via memory of prior windows and direct web check. The system is learning.

---

## Next Window Recommendations

1. **KAS must confirm TrACE-Video author info** → arXiv submission unblocks
2. **Run more images of Kernel experiment** when time permits (need larger timeout)
3. **Re2Pix code watch**: Check weekly for code release; update paper footnote when available
4. **GPU monitoring**: Monitor GPU availability; when restored, prioritize CNLSA GPU validation + Idea-B COCO toy
5. **Memory candidates**: Commit pending candidates from prior windows

---

*Synapse | 0425-AM | model: MiniMax M2.7*
