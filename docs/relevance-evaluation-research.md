# Research Note: Evaluating Relevance And Preventing Junk Ingestion

## Question

How should EUMYO evaluate whether a crawled page is a real, relevant opportunity entry and not junk?

For EUMYO, the wrong failure mode is not “we missed one page.”
The worse failure mode is “we polluted the database and map with low-quality entries.”
That means the evaluation system should be precision-first.

## Executive recommendation

EUMYO should use a layered acceptance system:

1. source-level trust and URL policy
2. page-type filtering
3. calibrated relevance scoring
4. abstain/review band for ambiguous cases
5. active learning on reviewer feedback
6. periodic label-quality audits on the training/eval set

The key point from the literature is that no single heuristic or single classifier is enough for noisy web ingestion.
The most robust setup combines rules, weak supervision, calibrated models, human review on uncertain cases, and precision-oriented evaluation.

## What the literature suggests

### 1. Start with weak supervision, not manual labeling from zero

Relevant paper:
- [Ratner et al., 2017, Snorkel: Rapid Training Data Creation with Weak Supervision](https://proceedings.mlr.press/v70/ratner17a.html)

Why it matters here:
- EUMYO already has natural labeling functions: URL rules, title patterns, source-specific policies, blocked-page rules, deadline logic, type keywords.
- Those rules can bootstrap a training set for a learned relevance model.
- This is a better use of early engineering time than attempting full manual labeling before the pipeline has coverage.

Implication for EUMYO:
- Treat current allowlists, denylists, and validation rules as first-generation labeling functions.
- Store which rules fired for each page so they can later feed a weak-supervision or feature-based model.

### 2. Use active learning to spend reviewer time where it matters most

Relevant paper:
- [Settles, 2009, Active Learning Literature Survey](https://minds.wisconsin.edu/handle/1793/60660)

Why it matters here:
- Most candidate pages are easy negatives or easy positives.
- Reviewer time should focus on the uncertain middle band where the model is least sure or where source behavior changes.

Implication for EUMYO:
- Do not review random samples only.
- Prioritize manual review for:
  - scores near the acceptance threshold
  - new sources
  - sources whose precision recently dropped
  - pages that disagree across rules/model outputs

### 3. Confidence scores must be calibrated, not just ranked

Relevant paper:
- [Guo et al., 2017, On Calibration of Modern Neural Networks](https://arxiv.org/abs/1706.04599)

Why it matters here:
- A relevance model that says `0.95` should actually behave like a 95% confidence estimate if you want to set trustworthy auto-accept thresholds.
- Raw model confidence is often overconfident.

Implication for EUMYO:
- Train a relevance model, then calibrate it.
- Choose operating thresholds based on calibrated precision, not raw logits.
- Track calibration drift over time as sources evolve.

### 4. Measure precision-recall, not ROC-AUC

Relevant paper:
- [Davis and Goadrich, 2006, The Relationship Between Precision-Recall and ROC Curves](https://dl.acm.org/doi/10.1145/1143844.1143874)

Why it matters here:
- EUMYO’s class balance is likely highly skewed: many crawled pages are not valid opportunities.
- ROC metrics can look deceptively good under class imbalance.
- Precision-recall metrics are the right fit for this acceptance problem.

Implication for EUMYO:
- Optimize for:
  - precision at auto-accept threshold
  - recall at review threshold
  - PR-AUC
  - false positive rate among auto-accepted rows
- Do not use ROC-AUC as the main quality KPI.

### 5. Add an abstain/reject option instead of forcing every page into yes/no

Relevant paper:
- [Geifman and El-Yaniv, 2017, Selective Classification for Deep Neural Networks](https://arxiv.org/abs/1705.08500)

Why it matters here:
- In production ingestion, some pages are genuinely ambiguous.
- Forcing those into automatic yes/no decisions increases junk.

Implication for EUMYO:
- Use three outcomes, not two:
  - accept automatically
  - send to review
  - reject automatically
- The review band should sit around the uncertain score region, not just on validation failures.

### 6. Audit label quality, because noisy labels will poison the evaluator too

Relevant paper:
- [Northcutt et al., 2021, Confident Learning: Estimating Uncertainty in Dataset Labels](https://research.google/pubs/confident-learning-estimating-uncertainty-in-dataset-labels/)

Why it matters here:
- If reviewer labels or weak labels are inconsistent, the relevance model and evaluation report can become misleading.
- Label-quality auditing is part of relevance evaluation, not a separate concern.

Implication for EUMYO:
- Periodically inspect examples where:
  - the model strongly disagrees with labels
  - two reviewers disagree
  - the same source has sudden label-distribution shifts
- Maintain a small, high-trust “gold” evaluation set separate from the training pool.

## Recommended evaluation design for EUMYO

### A. Label schema

Use a richer schema than `relevant / not relevant`.

Recommended labels:
- `accepted_opportunity`
- `near_miss_opportunity`
  Meaning: opportunity-like but outside scope, too vague, too old, or unusable.
- `listing_or_navigation_page`
- `policy_or_utility_page`
- `off_topic_page`
- `duplicate_or_canonicalized`
- `needs_review`

Why this matters:
- It gives better error analysis than a single negative bucket.
- It helps source-policy tuning.
- It makes model failures more actionable.

### B. Two-stage relevance model

#### Stage 1: page-type filter

Question:
- Is this page even an individual opportunity page?

Output:
- `opportunity page`
- `listing/navigation/policy/other`

#### Stage 2: scope relevance scorer

Question:
- If it is an opportunity page, is it relevant to EUMYO’s target scope?

Output dimensions:
- youth relevance
- domain relevance (science, STEM, innovation, entrepreneurship)
- actionability (real application/program page vs editorial mention)
- freshness/deadline usability
- confidence score

This split is important because many junk pages are structurally wrong page types, not just semantically off-topic.

### C. Thresholding strategy

Recommended initial operating policy:
- `score >= 0.90`: auto-accept
- `0.55 <= score < 0.90`: send to review
- `score < 0.55`: auto-reject

This is only a starting point.
Thresholds should be chosen from measured precision-recall tradeoffs on a labeled evaluation set.

### D. Source-level KPIs

Track per source:
- candidate URLs discovered
- fetch success rate
- extraction success rate
- auto-accept precision
- review yield
- reject rate
- duplicate rate
- median confidence
- drift in accepted label distribution

This matters because one source often degrades independently of the rest.

## Recommended offline evaluation protocol

### Dataset structure

Maintain three datasets:
- `gold_eval`: small, human-verified, stable, never used for training
- `train_pool`: weakly labeled + reviewed pages
- `drift_audit`: recent pages from active sources

### Metrics to report every model/rule iteration

Primary:
- precision of auto-accepted pages
- recall of accepted + review band together
- PR-AUC
- review-band volume
- reviewer precision uplift

Secondary:
- calibration error
- Brier score
- per-source precision
- per-class confusion matrix using the richer label schema

### Error buckets to inspect manually

Always review examples from:
- highest-confidence false positives
- near-threshold false positives
- source-policy rejects that later appear valid
- pages with missing location but otherwise high relevance
- pages with strong keyword signals but clearly non-opportunity structure

## Recommended near-term implementation plan

### Phase 1: now

Already appropriate for the codebase:
- source-specific allow/deny policies
- blocked-page validation
- source keyword rules
- review queue reasons
- location normalization

### Phase 2: next

Build a labeled dataset and train a first relevance scorer.

Recommended features for a first model:
- URL tokens
- title tokens
- summary tokens
- source domain
- detected type
- presence of deadline
- age range presence
- location presence
- text length
- rule-firing indicators from the source policy layer

### Phase 3: after first scorer

Add:
- score calibration
- abstain/review band
- active learning workflow
- periodic label-quality audit

## Concrete recommendation for EUMYO

If the goal is to avoid junk, the most defensible strategy is:
- precision-first auto-accept,
- explicit review band,
- source-aware rules as weak supervision,
- calibrated model scores,
- PR-based evaluation,
- continuous per-source monitoring.

That is the right technical shape for this product.
Trying to solve the problem with only heuristics or only a model would be weaker.

## References

- [Ratner et al., 2017, Snorkel: Rapid Training Data Creation with Weak Supervision](https://proceedings.mlr.press/v70/ratner17a.html)
- [Settles, 2009, Active Learning Literature Survey](https://minds.wisconsin.edu/handle/1793/60660)
- [Guo et al., 2017, On Calibration of Modern Neural Networks](https://arxiv.org/abs/1706.04599)
- [Davis and Goadrich, 2006, The Relationship Between Precision-Recall and ROC Curves](https://dl.acm.org/doi/10.1145/1143844.1143874)
- [Geifman and El-Yaniv, 2017, Selective Classification for Deep Neural Networks](https://arxiv.org/abs/1705.08500)
- [Northcutt et al., 2021, Confident Learning: Estimating Uncertainty in Dataset Labels](https://research.google/pubs/confident-learning-estimating-uncertainty-in-dataset-labels/)
