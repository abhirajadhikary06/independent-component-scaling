# Problem Statement

## Whole-Application Scaling in Conventional Monoliths

In a traditional monolithic deployment, the entire application is packaged and
replicated as a single unit. When one logical component (for example, a
CPU-intensive reporting module) becomes the bottleneck under load, operators
must scale the whole application: authentication, payments, notifications and
reporting all receive additional replicas even though only one component needs
more capacity.

This leads to:

1. **Over-provisioning** – resources are allocated to components that are not
   under pressure.
2. **Cost inefficiency** – memory and CPU budgets grow faster than the actual
   demand of the bottleneck component.
3. **Operational coupling** – release cadence, configuration and failure domains
   remain shared, which is often desirable, but resource allocation cannot be
   adjusted independently.

Microservices address independent scaling by separating services into distinct
deployable units, at the cost of operational complexity: multiple codebases or
release pipelines, network boundaries, distributed failure modes and (often)
database-per-service designs.

## Research Gap

There is limited experimental evidence on whether a **multi-process modular
monolith**—one shared codebase and release, shared domain models, but separate
runtime execution units with independently adjustable worker pools—can capture
the resource-allocation advantages of microservices while retaining the
operational characteristics of a shared application.

This project builds a controlled experimental system to measure that trade-off
objectively.
