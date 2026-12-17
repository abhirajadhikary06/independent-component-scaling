# Research Questions

1. Can component-isolated execution provide independent scaling of individual
   components within a shared application codebase and shared release?

2. How does independent component scaling compare with traditional monolithic
   whole-application scaling in terms of latency, throughput and resource
   allocation under reporting-heavy load?

3. How does the component-isolated modular monolith compare with a microservices
   architecture on the same dimensions?

4. What overhead (latency, memory, operational complexity) does process-level
   component isolation introduce relative to a single-process monolith?

5. How does shared-database contention influence the observed scaling behaviour
   across the three architectures?

6. Under sudden reporting traffic bursts, does independent worker scaling reduce
   recovery time to target latency objectives compared with whole-app scaling?
