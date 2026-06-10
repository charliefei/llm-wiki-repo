# Evolution: v1 to v2 to v3

How has the FlashAttention algorithm changed across versions, and what
hardware features do the newer versions exploit?

## Version timeline

- **v1** — Dao et al., NeurIPS 2022. Tiling + online softmax on Ampere.
  arXiv:2205.14135. [source: raw/00-dao-2022-flashattention-v1.md]
- **v2** — Dao, 2023. Better work partitioning and intra-head parallelism;
  **reported up to 2x speedup over v1**. arXiv:2307.08691. [confidence:
  low — only the v1 source mentions this; the v2 paper itself should be
  ingested before promotion]
- **v3** — Shah et al., 2024. Hopper-specific; uses WGMMA and async
  pipelining; **reported ~1.5-2x over v2 on H100**. arXiv:2407.08608.
  [confidence: low — same caveat as v2]

[source: raw/00-dao-2022-flashattention-v1.md §Context]

## What changed algorithmically

- v1: basic tiling + online softmax; one block pair at a time.
- v2: parallelism across query blocks within the same head, eliminating
  the v1 work-partitioning bottleneck. [confidence: low]
- v3: warp-specialization, async tensor-core copy (WGMMA), and producer-
  consumer pipelining of memory and compute, all targeting the Hopper
  SM architecture. [confidence: low]

## Asymptotic is unchanged across v1-v2-v3

None of v1, v2, or v3 change the **O(N^2)** asymptotic. All three versions
keep the same online-softmax recurrence from [[algorithm]]; the
cross-version improvements are in the constant factor and in hardware
utilisation, not in breaking the quadratic wall. [confidence: low for
v2/v3 — only the v1 source is in the wiki; this claim should be re-verified
when the v2 (arXiv:2307.08691) and v3 (arXiv:2407.08608) papers are
ingested]

## Hardware dependency

Each version is tied to a generation of GPU features:

- v1 needs Ampere (SM 8.0) for tensor-core utilization. [source:
  raw/00-dao-2022-flashattention-v1.md §5]
- v3 explicitly targets Hopper (SM 9.0) and may regress on Ampere. The
  v2-to-v3 claim is **H100-only** until proven otherwise.

## See also

- [[algorithm]] — the core recurrence that all three versions share
- [[limitations]] — hardware requirements
- [[empirical-evidence]] — v1 numbers; v2/v3 numbers to be re-checked
