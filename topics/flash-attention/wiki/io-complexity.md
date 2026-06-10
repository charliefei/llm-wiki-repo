# IO Complexity

What is the HBM access cost of FlashAttention, and how does it compare to
standard attention?

## HBM access count

With SRAM of size `M` and block sizes `Br = M/(4d)`, `Bc = M/(4d)`, the
number of HBM reads/writes is `O(N^2 d^2 / M)`. This is `O(N^2)` in sequence
length, the same asymptotic as standard attention, but with a smaller
constant. [source: raw/00-dao-2022-flashattention-v1.md §3.2]

## Reduction factor

For typical settings (d=64, 64 heads, fp16) the constant-factor reduction
vs. standard attention is **~4x fewer HBM accesses**. For d=128 the
reduction is **~8x**. [source: raw/00-dao-2022-flashattention-v1.md §3.2]

## Why the factor is not `N`-dependent

The asymptotic is still O(N^2): doubling the sequence length quadruples
the HBM traffic. The improvement is purely in the **constant factor**, not
in the scaling regime. This is the load-bearing point: FlashAttention
reduces IO traffic, it does not break the quadratic wall. [source:
raw/00-dao-2022-flashattention-v1.md §3.2]

## Reconciling IO reduction with wall-clock speedup

The ~4-8x HBM-access reduction is an **upper bound** on the wall-clock
speedup from the kernel itself: real workloads spend time on things
besides attention (FFN, embeddings, optimizer step, Python overhead), so
the end-to-end gain is smaller. The v1 paper reports **3.2x** end-to-end
GPT-2 training — consistent with a sub-linear pass-through of the
kernel-level IO savings, not a 1:1 mapping. [source:
raw/00-dao-2022-flashattention-v1.md §4]

## See also

- [[algorithm]] — the tiling and online softmax behind this count
- [[empirical-evidence]] — does the predicted reduction translate to
  wall-clock speedups?
