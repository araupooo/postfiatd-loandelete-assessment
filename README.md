# Postfiatd LoanDelete Safety Assessment

Assessment of loan deletion in postfiatd at pinned commit `0085a1ff885d6a446369cf73a4430f75af22be55`.

## Run

```bash
bash run_all.sh
```

Verifies the committed SHA-256 manifest before regeneration, runs the deterministic harness, and re-verifies. Files: `report.md`, `harness/loandelete.py`, `evidence/harness.log`, `evidence/transcript.txt`, `evidence/SHA256SUMS`.
