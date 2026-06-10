# Limitations

What does FlashAttention v1 **not** do, and what is on the todo list?

## Hardware floor

v1 requires an Ampere-or-later GPU (SM 8.0+) for tensor-core utilization.
On older hardware the kernel either does not compile or runs without the
fp16 tensor-core fast path, losing most of the speedup. [source:
raw/00-dao-2022-flashattention-v1.md §5]

## Tuning burden

Block sizes `Br` and `Bc` must be tuned per head dimension `d` and per
device. There is no single block-size setting that is optimal across the
(d=64, d=128) x (A100, H100) matrix. [source:
raw/00-dao-2022-flashattention-v1.md §5]

## Dropout

The fused v1 kernel does not support dropout directly. The standard
workaround is to "re-randomize" the softmax denominator — scale `P` by an
explicit factor at the end of training so that the gradient expectation
matches dropout. This works but is an unobvious hack. [source:
raw/00-dao-2022-flashattention-v1.md §5]

## Asymptotic wall

FlashAttention reduces the **constant factor** on HBM traffic, not the
`O(N^2)` scaling. Doubling sequence length still quadruples the IO. For
context windows past ~1M tokens the wall becomes the binding constraint
and other techniques (sparse attention, linear attention, ring attention)
are layered on top. [source: raw/00-dao-2022-flashattention-v1.md §3.2]

> **Known gap (2026-06-10):** The synthesis above (1M-token wall, the
> list of layered techniques) is this wiki's extrapolation; no
> independent third-party source has been ingested yet to back it.

## See also

- [[io-complexity]] — the constant-factor framing
- [[evolution]] — v2/v3 may have addressed some of these
