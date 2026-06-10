# Wiki: FlashAttention

> Compiled by an LLM agent from raw sources tracked in [`../inventory/source-manifest.json`](../inventory/source-manifest.json). Bootstrap date: 2026-06-10.

## Pages

| Page | What it answers |
|------|-----------------|
| [[algorithm]] | How does FlashAttention compute exact attention without materialising the N x N matrix? |
| [[io-complexity]] | What is the HBM access cost vs. standard attention? |
| [[empirical-evidence]] | What wall-clock speedups and quality numbers does the v1 paper report? |
| [[evolution]] | How did v2 and v3 change the algorithm and what hardware do they target? |
| [[limitations]] | What does FlashAttention not do, and where does the asymptotic wall bite? |

## TL;DR (90 seconds)

FlashAttention is an IO-aware **exact** attention algorithm. It tiles Q, K, V
into SRAM-sized blocks and uses the online-softmax rescaling trick to
accumulate the output in passes, never materialising the full N x N matrix
in HBM. The asymptotic is still O(N^2) but the constant is ~4-8x smaller
than standard attention, which translates to **3.2x** GPT-2 training and
**2.4x** long-context inference in the v1 paper, with quality matching the
baseline within 0.05 perplexity. v2 (2023) and v3 (2024) keep the same
recurrence and add intra-head parallelism and Hopper-specific WGMMA
pipelining respectively. [source: raw/00-dao-2022-flashattention-v1.md]

## Status

- **9 verified claims** / **0 refuted claims** → 5 wiki pages
- 1 raw source ingested (the v1 paper notes)
- Topic created: 2026-06-10

## See also

- [Topic README](../README.md) — thesis + falsification criteria
- [AGENTS.md](../../AGENTS.md) — portable operating spec
- [README.md](../../README.md) — repo overview
