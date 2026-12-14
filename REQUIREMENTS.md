# Requirements index

[Technical blueprint](BLUEPRINT.md) defines the product, technology choices, event fields (§8), storage (§9) and privacy rules (§19–20). [Engineering directive](AGENTS.md) §8 defines implementation order and acceptance gates. [Continuation](CONTINUATION.md) §26–30 defines the working folder layout, priorities, resource targets and risks.

M0 requires reproducible initialization, dependency resolution and passing foundational tests. Collectors must work offline, respect exclusions at the source and preserve event identity through retries. Future metrics must derive from deterministic evidence and expose gaps.
