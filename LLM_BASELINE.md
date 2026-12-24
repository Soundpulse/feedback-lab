# Python experiments to try in an existing LLM workflow

Use this as an experiment guide, not a request to replace a system or create a notebook. Write additive Python functions against the existing approved model client and local data objects. No fine tuning, adapters, learned retrievers or embeddings. Never move internal data outside the approved environment.

## Start with one call

Use the [actual system prompt](prompts/restaurant_contrast.txt) as a pattern. Replace restaurant labels and contrast examples with local definitions and confusing neighbours. The original [classify.py](classify.py) implements the earlier plain BM25 control, not the later variants below.

1. Freeze review IDs and a held out split. Group issues by review. Index only vetted training examples. Remove query duplicates. Rank by BM25 using the formula in [the Python guide](PYTHON_GUIDE.md). Keep original language text for inference.
2. Start with eight highest ranked examples. Consider up to 32 ranked candidates with positive scores for alternatives. Prefer at most two examples with the same complete sorted set of category and sentiment pairs. Backfill by rank if necessary. Keep strongest first. Send alternating user review and assistant JSON demonstrations.
3. Put review text before metadata in the final user JSON: `{"review":"The waiter was slow","routing_hint":"FOOD"}`. Identify targets from text first. A hint can break a genuine tie but must not add or suppress an opinion. Never pass corrected annotations as hints.
4. Reference settings: Qwen3.8 Flash Next NVFP4, temperature 0, thinking disabled, 192 output tokens, strict schema. Return `{"pairs":["SERVICE#GENERAL:negative"]}` with an enum of legal category and sentiment combinations. Deduplicate within each review. Test truncation before copying the token limit to longer reviews.
5. For a local taxonomy, test compact path ID and sentiment per issue. Show readable labels and validate every ID. Do not exclude alternative owners before judging explicit evidence. Keep issue identity for repeated topics. Use [department checks](DEPARTMENT.md) for overrides. Evidence can be required for confirmation even if it costs accuracy. This adaptation has not been benchmarked on real department data.

## What the Python runs measured

Restaurant ACOS, 583 public reviews, 744 distinct gold pairs. Case sensitive category plus sentiment micro F1, not span accuracy or full path accuracy. The source lacks incoming departments. These runs simulated hints using a gold category prefix, deliberately changing 98 of 489 single owner cases and selecting one gold owner on multi owner cases. This gives the model information unavailable in text alone. Never use this procedure in real validation. Repeated test comparisons are exploratory, not independent confirmation.

* Single call: precision 84.36%, recall 82.66%, F1 83.50%, 449 exact reviews. Use this as the practical reference.
* Optional retry: if empty or any predicted pair is absent from all eight demonstrations, ask independently with the next eight distinct BM25 texts excluding the original eight. Same prompt and hint. Do not show the earlier prediction. The experiment used the second output on every retry. 97 retries, precision 84.85%, recall 82.80%, F1 83.81%, 451 exact. Nine fixed, seven broken. The paired 95% interval for the gain spans minus 0.53 to plus 1.20 points. Do not assume this pays for itself.
* Review signal: 26 retries disagreed, and 19 first answers were wrong. This flags only 19 of 134 first pass errors. Use disagreement to prioritize review, not as proof the second output is right. Without extra calls, rank by low overlap between predictions and BM25 examples. Unsupported does not mean invalid, especially for new paths.
* Separate polarity pass: freeze predicted categories and ask for sentiments without showing initial polarities. 578 calls, five empty cases skipped. Precision 84.92%, recall 82.53%, F1 83.71%, 448 exact. Eleven fixed, fourteen broken. Of the 132 errors before this pass, 99 involved only category membership, 25 only polarity, eight both. Investigate category boundaries first.

Run `python verify_llm.py` offline. [Pair records](pair_runs.jsonl) store gold, first pass, retry or null, and final polarity experiment in that order. This recomputes scores without rerunning inference. No raw review text is included in these records.

## What did not reliably help

* Routing: default owner 81.76%, hidden 81.85%, tie breaker 83.07% with plain eight example retrieval. Tie breaking corrected 89 of 98 wrong inputs but preserved 356 of 391 correct ones versus 365 with default ownership. Measure harmful overrides separately.
* Prompting: repetition 82.27%, checklist 82.30%, contrast examples 83.28%. Automatically mined global and local corrections reached 83.05% and 83.25%. Prefer short distinctions over long generic instructions.
* Retrieval: modest phrase boosts scored 82.51% versus 83.07% plain. Four, eight and up to sixteen capped examples scored 79.03%, 80.53% and 80.18% on development. Reversing eight examples scored 83.25% versus 83.50% on test. Keeping four and targeting counterexamples on retry scored 83.58% versus 83.81% for full replacement.
* Output structure: separate fields and evidence first lost on development. Target and opinion spans won development but scored 82.11% on test versus 83.50% compact. That comparison changed demonstration format and token budget too.
* Synthetic contact details: 150 queries, clean 84.80%, injected 84.01%, typed masks 84.86%. No convincing accuracy gain. Apply privacy controls regardless. Retain relevant roles and approved location context.
* [Earlier findings](FINDINGS.md) cover multilingual retrieval, generated definitions, held out categories and tool calling. Do not compare scores across different splits as if they were one leaderboard.

## Local experiment order

Use a fixed development split and actual incoming metadata. Compare plain BM25 with the same examples plus a tie breaker, then add contrast examples, then diversity, then selective retries. Change one variable at a time. Report per language and per owner, exact paths, pair precision and recall, missed owners, unsupported labels, manual review load, token usage and latency. Reserve an untouched final split. Do not tune against the public test scores.
