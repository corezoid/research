# From Prediction to Commitment: Accountable Execution in Actor Graphs under Uncertainty

[![DOI](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.25248315-blue.svg)](https://doi.org/10.5281/zenodo.25248315)

**Alexander Vityaz** ([ORCID 0009-0006-0489-7881](https://orcid.org/0009-0006-0489-7881)) · Corezoid Inc., Dnipro, Ukraine
**Published:** December 15, 2026 · **Version:** v1 · **License:** [CC BY 4.0](../../LICENSE-CC-BY-4.0) (paper), [Apache 2.0](verification/LICENSE) (verification code)

## Abstract

A forecast can justify preparing an order before the customer confirms it. Who pays if the order is canceled? In an Actor Graph, a mediating actor can authorize provisional work and reserve resources for compensation. Multiple failed assumptions may cancel the same operation. With immediately available funds and jointly attainable caps, the least reserve is the largest total compensation cost across feasible failure scenarios, counting each canceled operation once. We derive an admission rule, a conservative alternative for computationally difficult scenarios and a criterion for pooling reserves across accounts. We characterize the information needed to quote every cancellation cost. For a fixed batch, suppose the contract permits a specified shortfall probability. We assume upper bounds on individual failure probabilities and allow arbitrary dependence. When all failure sets are feasible, we derive a one-pass reserve bound and a rule for grouping operations by their dependencies. If the no-failure scenario is feasible, a fractional cover gives an exact test for any proposed reserve. A counterexample shows why Gaussian embeddings alone cannot supply the required probability bounds. Finite checks include 196,608 resolution traces on 4,096 graphs and 3,960 traces interleaving admission and resolution.

**Keywords:** Actor Graphs; compensation; escrow; causal dependencies; state abstraction

## Files

| File | Description |
|------|-------------|
| [paper.pdf](paper.pdf) | Canonical PDF (identical to the Zenodo deposit) |
| [paper.md](paper.md) | Readable markdown version |
| [verification/](verification/) | Verification archive v5.2 for Section 9: `verify.py`, reference output `results.txt`, checksums |

## Reproduce the checks

Section 9 reports finite checks of the results. To repeat them, use Python 3.10 or later (standard library only):

```bash
cd verification
python3 verify.py
```

Compare the output with [`results.txt`](verification/results.txt). A successful run ends in `PASS`. The same files are available as a ZIP in the [release that the paper links to](https://github.com/corezoid/research/releases/tag/papers/from-prediction-to-commitment/verification-v5.2).

## How to cite

> Vityaz, A. (2026). *From Prediction to Commitment: Accountable Execution in Actor Graphs under Uncertainty*. Zenodo. https://doi.org/10.5281/zenodo.25248315

```bibtex
@misc{vityaz2026commitment,
  author       = {Vityaz, Alexander},
  title        = {From Prediction to Commitment: Accountable Execution in Actor Graphs under Uncertainty},
  year         = {2026},
  month        = dec,
  publisher    = {Zenodo},
  doi          = {10.5281/zenodo.25248315},
  url          = {https://doi.org/10.5281/zenodo.25248315}
}
```

## Related work in this repository

- **Builds on** [Actor Graphs](../2026-actor-graphs/) — reference [15]: the persistent mediator with its own state, accounts and contract, and the split between ActorID, LinkID and TransactionID.
- **Builds on** [On the Necessity of Noise Suppression for Minimal Good Regulators](../2026-noise-suppression-minimal-good-regulators/) — reference [16]: the regulator's task determines which distinctions the mediator must retain.

## Links

- Version of record: https://doi.org/10.5281/zenodo.25248315
- Verification archive v5.2: https://github.com/corezoid/research/releases/tag/papers/from-prediction-to-commitment/verification-v5.2

## Changelog

See [CHANGELOG.md](CHANGELOG.md).
