# Algorithm

What is the FlashAttention algorithm and how does it compute exact attention
without materialising the N x N matrix?

## Tiling

Standard attention materialises the full N x N matrix in HBM, which is the
dominant cost for long sequences. FlashAttention splits Q, K, V into blocks
of size `Br` x `d` and `Bc` x `d` that fit in on-chip SRAM, and never writes
the full N x N matrix back to HBM. [source: raw/00-dao-2022-flashattention-v1.md §3.1]

## Online softmax (the rescaling trick)

For each block, the algorithm maintains a running output `O`, a running row
maximum `m`, and a running row sum `l`, and updates them in the recurrence:

- `m_new = max(m_old, rowmax(S_block))`
- `P_block = exp(S_block - m_new)`
- `l_new = exp(m_old - m_new) * l_old + rowsum(P_block)`
- `O_new = diag(exp(m_old - m_new)) * O_old + P_block @ V_block`

The `diag(exp(m_old - m_new))` factor is the "rescaling trick" — it rescales
the previously accumulated output to account for the new global maximum,
which is what allows the partial blocks to be combined into a single softmax
result. [source: raw/00-dao-2022-flashattention-v1.md §3.1]

## Exactness

Despite never materialising the full N x N matrix, the output is exact (up
to floating-point rounding) — the online-softmax recurrence is
mathematically equivalent to a single-pass softmax over the full matrix.
[source: raw/00-dao-2022-flashattention-v1.md §Abstract]

## See also

- [[io-complexity]] — the IO cost of the tiled algorithm
- [[evolution]] — how v2 and v3 modify the algorithm
- [[limitations]] — what the algorithm does not (yet) do
