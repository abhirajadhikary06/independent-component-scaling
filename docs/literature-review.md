# Literature Review (Template)

> **Important:** This document is a structured template. Do **not** treat the
> placeholder entries below as verified citations. Replace them with
> peer-reviewed or primary sources after literature search. Unresolved
> references are marked as requiring further research.

## Themes

### Modular Monoliths and Modularisation

- Concept of modular monolith as an intermediate architecture between
  traditional monoliths and microservices.
- **Requires further research:** empirical studies comparing modular monoliths
  with microservices on scaling and operational cost.

### Independent Scaling and Resource Allocation

- Horizontal scaling strategies for multi-tier and multi-component applications.
- **Requires further research:** measurements of over-provisioning cost when
  whole-application scaling is applied to uneven load profiles.

### Microservices Trade-offs

- Independent deployability, failure isolation, and network overhead.
- Shared-database vs database-per-service designs and their impact on
  consistency and scalability.
- **Requires further research:** controlled experiments that hold business
  logic and data model constant while varying only the deployment topology.

### Workload Characterisation

- CPU-bound vs I/O-bound components and implications for scaling policy.
- **Requires further research:** standard benchmarks for multi-component
  business applications analogous to this research system.

## Method for Completing This Review

1. Search ACM DL, IEEE Xplore, USENIX, and Google Scholar for terms:
   "modular monolith", "independent component scaling", "microservices vs
   monolith empirical", "process-level isolation scaling".
2. Prefer primary experimental studies with measurable resource metrics.
3. Record full bibliographic details (authors, title, venue, year, DOI).
4. Do not invent papers or findings.
