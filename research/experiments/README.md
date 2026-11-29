# Reproducible experiments

Experiments use JSON configurations and the existing `iplp` generator,
candidate registry, independent evaluator, verifier, reference solver,
counterexample writer, and `RecordStore`. No second verdict implementation is
provided.

Run the bounded demonstration from the repository root:

```sh
python3 tools/np2p_research.py experiment run \
  research/experiments/smoke.json \
  --output /tmp/np2p-smoke-run
```

The demo compares the exact `brute_force` baseline and the deliberately
incorrect `zero_point` control on two seeded six-variable knapsack instances.
The evaluator should reject the latter and save the counterexample and both
outcomes. This validates the pipeline only; it says nothing about unrestricted
complexity.

## Configuration

Each config has `schema_version: 1`, a name, a description, a list of registered
candidate names, deterministic generator cases, and resource limits:

```json
{
  "schema_version": 1,
  "name": "smoke",
  "description": "Exercise the exact evaluator and counterexample archive.",
  "candidates": ["brute_force", "zero_point"],
  "cases": [
    {"family": "knapsack", "params": {"n": 6, "seed": 7, "trials": 2}}
  ],
  "limits": {
    "max_variables": 8,
    "max_input_bits": 256,
    "max_instances": 4,
    "wall_seconds": 60,
    "max_output_bytes": 1048576
  }
}
```

Randomized generator families require an explicit seed. The runner enforces
the declared variable, input-bit, and instance limits, a wall-clock limit, and
a captured output limit. The trusted exact reference currently covers at most 20 binary
variables; the experiment runner caps instances at that range. Outputs go to
a fresh run directory with `summary.json`, `records.sqlite`, and any
counterexamples. Default run directories are ignored by Git; supply an output
directory under a session branch when the artifacts should be committed with
that session.

The JSON store and files are evidence. They do not establish universal
correctness or a polynomial-time bound.
