# TrACE-Video arXiv Submission Checklist

**Paper:** workshop-paper-v8.md (fixed Re2Pix footnote, Apr 25 2026)
**Status:** Camera-ready, awaiting KAS confirmation

---

## 🚨 BLOCKING: KAS Must Confirm

Before any submission step:

- [ ] **Venue decision**: arXiv direct (most realistic given date)
- [ ] **Author names**: Full name(s) to appear on arXiv submission
- [ ] **Affiliation**: University/institution affiliation
- [ ] **Contact email**: arXiv submission email

---

## Submission Package Steps

### Step 1: Anonymization Strip (if workshop → arXiv)

If previously prepared for anonymous workshop submission:

```
❌ Remove: "Anonymous (Workshop Submission)"
✅ Add: [Author Name], [Affiliation], [Email]
✅ Remove: any author acknowledgments that identify KAS
✅ Check: no git commit history identifying authors in PDF metadata
```

### Step 2: PDF Generation

```bash
# Option A: pandoc (if available)
pandoc workshop-paper-v8.md -o paper.pdf --pdf-engine=xelatex -V mainfont="Times New Roman"

# Option B: markdown → HTML → print to PDF
# (openclaw doc export pdf) — if available

# Option C: Overleaf / manual upload
# Download .md, upload to Overleaf with appropriate template
```

### Step 3: Metadata Check

- [ ] Title: "VAE-Induced Semantic Drift in Video Generation: Disease, Diagnostic, and Metric"
- [ ] Authors: [KAS name + coauthors]
- [ ] Abstract: matches paper abstract section
- [ ] Comments field: "20 pages, 8 figures, 5 tables" (check actual)
- [ ] Subjects: cs.CV (Computer Vision and Pattern Recognition)
- [ ] DOI will be assigned by arXiv upon acceptance

### Step 4: GitHub Repo Preparation (Optional but recommended)

```bash
# Tag submission-ready version
git tag v8-submission-ready
git push origin v8-submission-ready

# Or create a submission snapshot repo
```

### Step 5: arXiv Submission

1. Go to https://arxiv.org/submit
2. Upload PDF
3. Fill metadata:
   - Title: [as above]
   - Authors: [as above]
   - Abstract: [copy from paper]
   - Comments: "20 pages, 8 figures, 5 tables"
   - Journal-ref: (leave blank for new work)
   - DOI: (leave blank)
   - Subjects: cs.CV
4. Preview PDF
5. Submit

### Step 6: Post-Submission

- [ ] Save arXiv submission ID
- [ ] Update paper with arXiv ID
- [ ] Notify collaborators

---

## Paper Accuracy Verification

| Claim | Status | Verified |
|-------|--------|----------|
| Re2Pix code NOT released | ✅ Fixed | Direct GitHub check Apr 25 |
| LumiVid code NOT available | ✅ Confirmed | Project page only |
| Hybrid Forcing code released | ✅ Confirmed | github.com/leeruibin/hybrid-forcing |
| SVG (ICLR 2026) DINOv3 replaces VAE | ✅ Confirmed | Prior window |
| CNLSA r=0.37 | ✅ | CIFAR-10 VAE perturbation |
| LCS ranking precision 23.6% | ✅ | Monte Carlo 10k runs |
| CLIP specificity FALSIFIED | ✅ | DINOv2 CS=0.8155 |

---

## Critical Error Log

**Apr 25 2026**: Prior window (0424-PM) incorrectly claimed Re2Pix code released on April 21. 
GitHub actuality: "Code and pretrained models will be released soon" — NOT released.
**Fix applied**: Reverted in workshop-paper-v8.md.

---

## Notes

- arXiv typically processes in 1-2 days
- No CVPR 2026 workshops likely accepting (April 25, deadline likely past)
- arXiv direct is most realistic path
- Paper framing: methodology contribution, not empirical — CPU-only validation acceptable
