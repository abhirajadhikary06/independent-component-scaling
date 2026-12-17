# Component-Isolated implementation

Python package imports cannot use hyphens in module names. The runnable
implementation lives in the sibling directory:

```
implementations/component_isolated/
```

Docker Compose and Dockerfiles reference that package path. This directory
preserves the research repository structure name `component-isolated` for
documentation and navigation.
