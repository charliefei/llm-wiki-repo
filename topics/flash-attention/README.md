# Topic: FlashAttention

## Thesis

**What is the FlashAttention algorithm, how does it achieve better GPU efficiency than standard attention, what has changed across v1→v2→v3, and what do the reported speedups actually mean in practice?**

## Scope

**In scope:**
- Algorithm: tiling, online softmax, the "rescaling trick" that lets softmax be computed in passes over blocks
- IO complexity analysis: HBM reads/writes counted, comparison to standard attention
- Hardware exploitation: warp-specialization, async copy, Tensor Cores (Hopper)
- Version evolution: v1 (NeurIPS 2022), v2 (training-aware, longer context), v3 (Hopper-specific, WGMMA)
- Reported speedups on GPT-2 / BERT / Llama-style training and inference
- Independent reproductions and criticisms

**Out of scope:**
- General attention variants (sparse, linear, Performer, etc.) — FlashAttention is the unit of analysis
- Kernel-level CUDA engineering minutiae beyond what the papers themselves describe
- Model-level performance (perplexity, downstream accuracy) except where the papers report it

## Key variables (the things we want to be able to falsify)

| Variable | Falsifiable prediction |
|----------|------------------------|
| `V_io` | FlashAttention reduces HBM traffic by O(N) factor (not just constant) |
| `V_correctness` | FlashAttention's output is bitwise or near-bitwise identical to a standard reference |
| `V_speedup` | Reported wall-clock speedups hold on independent reproductions |
| `V_generality` | The algorithm benefits the same way on A100 vs H100 (v3 specifically targets H100) |
| `V_evolution` | Each version (v1→v2→v3) is a strict improvement, not a regression on a workload |

## Falsification criteria

- If `V_io` doesn't hold (e.g., actual HBM reads are similar to standard attention) → the IO-complexity argument is marketing, not math.
- If `V_correctness` differs by more than a documented tolerance (numerical drift accumulates) → the "exact" claim is false.
- If independent reproductions show speedups of <1.2× on the headline workloads → paper-level claims don't generalise.
- If v3 is faster than v2 on A100 (Hopper-only) but slower on the same workload on A100 → portability claim is false.

## Current state

Empty topic — bootstrapped 2026-06-10.
