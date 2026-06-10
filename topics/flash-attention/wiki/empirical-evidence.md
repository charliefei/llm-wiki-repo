# Empirical Evidence

What wall-clock speedups and quality numbers are reported in the
FlashAttention v1 paper?

## Training speedups (v1 paper)

| Workload | Speedup | Notes |
|----------|---------|-------|
| GPT-2 training (up to 2.7B params) | 3.2x end-to-end | vs. HuggingFace baseline |
| BERT-large training | 1.7x | |
| Long-range arena, text 1k-4k tokens | 2.4x | no quality drop |

[source: raw/00-dao-2022-flashattention-v1.md §4]

## Quality (v1 paper)

Perplexity on GPT-2 matches the baseline within **0.05**. [source:
raw/00-dao-2022-flashattention-v1.md §4]

## Caveats

These numbers are from the v1 paper itself. Independent reproductions and
broader workload coverage are tracked in [[evolution]] once a second raw
source is ingested.

> **Known gap (2026-06-10):** No independent third-party reproduction has
> been ingested into the wiki yet. All speedup numbers above are
> paper-reported.

## Known gaps

> **Hardware not specified in the ingested source.** The v1 paper's
> speedup numbers were measured on a specific GPU generation (Ampere, per
> the [[limitations]] page), but the exact model and count of GPUs are
> not in the notes file that was ingested. The numbers should not be
> cited as "A100" / "H100" specific until the v1 paper itself is
> re-ingested with the experimental-setup section. *Flagged gap;
> `raw/00-dao-2022-flashattention-v1.md` §4 has no hardware line.*

> **Sequence lengths not specified.** The "long-range arena" numbers are
> for 1k-4k tokens but the training numbers (GPT-2 3.2x) don't say what
> context length was used. *Flagged gap.*

## See also

- [[algorithm]] — what is being sped up
- [[io-complexity]] — why it should be faster
- [[evolution]] — v2 and v3 reported numbers
