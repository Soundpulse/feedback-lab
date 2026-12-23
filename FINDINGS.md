# Experiment notes

## Restaurant ACOS

Category Sentiment Pair Extraction (CSPE) counts each distinct pair once within each review. Micro F1 is twice the number of matched pairs divided by predicted plus gold pairs, summed across reviews. It does not measure exact opinion spans or department ownership.

The public TSV files contained 1,530 training, 171 development and 583 test rows. There were 12 observed training categories. Dev micro F1 was 72.46% without demonstrations and 80.44% with eight. The selected prompt scored 81.14% on test: 598 matches, 730 predictions, 744 gold pairs, 430 exact reviews. Single pair F1 was 82.55% versus 78.86% on multiple pairs. Three test texts also appeared in train. Exact copies were excluded from retrieval.

BM25 uses distinct lowercase query tokens, k1 1.2 and b 0.75. The common numerator factor is omitted because it does not change ranking. Retrieve training examples only. Rare shared terms carry more weight. The JSON enum enforces valid labels, not correct interpretations.

[UnifiedABSA Table 2](https://arxiv.org/abs/2211.10986) reports 77.91% for restaurant CSPE and 55.77% for laptop CSPE. The restaurant test size differs. No leaderboard claim.

## Area simulation

Seed 831, 100 test reviews per domain. The mixed bank contained 4,464 examples and 126 observed categories. Separate uses known domain. Flat combines both prompts, categories and retrieval banks. Routed predicts one domain using mixed examples before selecting its local classifier. Correct routes reuse the separate output. All three use the same sampled reviews.

* Known domain: 64.89% pooled, 77.91% restaurant, 51.26% laptop.
* Flat: 65.56% pooled, 72.36% restaurant, 58.47% laptop.
* Routed: 64.07% pooled, 76.31% restaurant, 51.26% laptop. Router correct on 197 of 200.

The pooled result hides opposite effects. Prompt wording and retrieval also changed. Two dissimilar domains cannot establish performance for overlapping departments. For a larger taxonomy compare flat, hard routing, soft routing and bottom up selection. Keep a dictionary of legal paths because children can be shared. Test unseen labels by withholding their examples but retaining label definitions. Report candidate recall, full path accuracy, macro F1, coverage and accuracy among accepted cases. These remain proposals.

## Laptop ACOS experiments

Exploratory unless marked otherwise. Most laptop runs count repeated pairs as separate issues, unlike CSPE above. Different subsets are not directly comparable.

* Early 100 review extraction: 100 valid JSON outputs, 69 correct issue counts, about 30% exact target, opinion and polarity F1. Verbatim wording was too strict for semantic attribution.
* Retrieval pilot on a separate batch: BM25 with eight examples reached 50.0% versus 41.6% with 24. Cosine with five or eight reached 41.5% or 44.2%. Hybrid with 12 reached 41.3%. This does not establish a universal optimum.
* Contrastive examples plus explicit target and opinion fields improved issue counts from 71 to 83 of 100. A supervised dictionary correction fell from 59.1% to 53.5% on another batch. A frequency guide raised 46.7% to 49.7% across 200, inconclusive.
* Qwen3 0.6B supervised pilot: 2,934 training rows, five epochs, best development checkpoint, constrained decoding. Original order 50.33%, reading order 48.56% on 816 test rows. MiniLM plus 237 binary XGBoost classifiers reached 35.26%. This was not an E5 benchmark.
* Matched 500: XGBoost 35.8%, supervised 49.6%, prompted 49.8%. Agreement only scored 71.5% but covered just 42.6%. Adjudication 52.5%, fixed issue slots 53.3%, binary attribute decisions 54.4%. Deduplicating the last output for CSPE gave 56.65%. Repeated tuning on this subset limits interpretation.
* Human supplied targets and opinions raised controlled pair F1 from 51.8% to 57.2%. Per issue accuracy: entity 85.9%, attribute 67.7%, polarity 94.2%. Attribute ambiguity persisted even with correct spans.
* Remaining 111 reviews outside prompt selection: XGBoost 36.1%, supervised 49.8%, direct 46.0%, fixed 48.5%, binary 47.2%. The extra binary stage did not generalize. These rows had appeared in aggregate model evaluation.

Only the restaurant and mixed domain scores have offline replay here. Other runs are archived as findings and prompts. Do not infer a business KPI from predicted polarity.
