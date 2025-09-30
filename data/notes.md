# Dataset Methodology

- Mix well-known and lesser-known SaaS products.
- Provide **accepted domains** (multiple allowed) to handle acquisitions, regional TLDs, and government variants.
- Boolean `ai_true` reflects whether the vendor **markets or ships** AI features (assistants, AI-powered search, ML-based automation).
- Ground truth is approximate as of **September 2025** and may evolve; update as needed.

Matching rule:
- We compare the **registered domain** (via `tldextract`) of the model’s predicted URL against the accepted list.
