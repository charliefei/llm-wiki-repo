---
source_url: inbox/flash-attention-paper-notes.txt
source_type: paper
ingested_at: 2026-06-10
slug: dao-2022-flashattention-v1
arxiv_id: 2205.14135
authors: Tri Dao, Daniel Y. Fu, Stefano Ermon, Atri Rudra, Christopher Re
venue: NeurIPS 2022
---

# FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness

Source notes for the FlashAttention v1 paper (arXiv:2205.14135), with a short
context section on v2 (arXiv:2307.08691) and v3 (arXiv:2407.08608).
The v1 paper is the source of all claims in this raw file; v2/v3 figures are
marked as such and should be re-checked against the respective papers before
promotion to the wiki.

## Abstract

Transformers are slow and memory-hungry on long sequences, because the
time- and memory-complexity of self-attention is quadratic in sequence length.
FlashAttention is an IO-aware exact attention algorithm that uses tiling to
minimize the number of memory reads/writes between GPU high-bandwidth memory
(HBM) and on-chip SRAM.

## 3. Algorithm

### 3.1 Tiling

We split Q, K, V into blocks of size Br, Bc that fit in SRAM.
For each block, we compute partial attention scores, then update running
output O, running max m, and running sum l using the "online softmax"
recurrence:

- `m_new = max(m_old, rowmax(S_block))`
- `P_block = exp(S_block - m_new)`
- `l_new = exp(m_old - m_new) * l_old + rowsum(P_block)`
- `O_new = diag(exp(m_old - m_new)) * O_old + P_block @ V_block`

This is the "rescaling trick" that lets us combine partial results without
storing the full N x N attention matrix.

### 3.2 IO complexity

With SRAM of size M, block sizes `Br = M/(4d)`, `Bc = M/(4d)`, the number of
HBM reads/writes is `O(N^2 d^2 / M)`, which is O(N^2) but with a smaller
constant — ~4x fewer accesses than standard attention for d=64, 64 heads,
fp16. For d=128 the factor is ~8x.

## 4. Experiments

- GPT-2 (up to 2.7B) training: 3.2x faster end-to-end vs. HuggingFace baseline.
- BERT-large: 1.7x faster training.
- Long-range arena (text, 1k-4k tokens): 2.4x speedup with no quality drop.
- Accuracy: perplexity matches baseline within 0.05 on GPT-2.

## 5. Limitations (v1)

- Requires recent GPU (Ampere or later) for tensor-core utilization.
- Block sizes need tuning per d, per device.
- Does not directly support dropout in the fused kernel (handled by
  re-randomization of the softmax denominator).

## Context: v2 and v3

[confidence: low — re-check against the v2 and v3 papers before promoting]

- **FlashAttention-2** (Dao, 2023, arXiv:2307.08691): better work
  partitioning, parallelism within the same sequence head, no recomputation
  savings on backward. Reported up to 2x speedup over v1.
- **FlashAttention-3** (Shah et al., 2024, arXiv:2407.08608): Hopper-specific,
  uses WGMMA, async pipelining; ~1.5-2x over v2 on H100.
