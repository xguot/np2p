"""Counterexample discovery and preservation.

A counterexample is any instance on which a candidate does not match
the exact reference. Preserve the instance, both outcomes, and the
verdict as JSON files under the counterexample directory, and register
the row in the record store when one is provided.
"""

import json
import time
from pathlib import Path

from .model import IPInstance
from .records import DATA_DIR


def counterexample_dir():
    return Path(DATA_DIR) / "counterexamples"


def preserve(evaluation, candidate_result, reference_result, instance,
             store=None, directory=None):
    """Archive a counterexample and return the metadata file path."""
    directory = Path(directory) if directory else counterexample_dir()
    directory.mkdir(parents=True, exist_ok=True)
    instance_path = directory / f"{instance.sha256()}.json"
    instance.save(instance_path)
    meta = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "candidate": evaluation.candidate,
        "verdict": evaluation.verdict,
        "instance_sha": instance.sha256(),
        "instance_family": instance.family,
        "instance_name": instance.name,
        "candidate_result": {
            "status": candidate_result.status,
            "x": list(candidate_result.x)
            if candidate_result.x is not None else None,
            "objective": None if candidate_result.objective is None
            else str(candidate_result.objective),
            "note": candidate_result.note,
        },
        "reference_result": {
            "status": reference_result.status,
            "x": list(reference_result.x)
            if reference_result.x is not None else None,
            "objective": None if reference_result.objective is None
            else str(reference_result.objective),
        },
    }
    meta_path = directory / (
        f"{instance.sha256()}-{evaluation.candidate}.meta.json")
    meta_path.write_text(json.dumps(meta, indent=2, default=str),
                         encoding="utf-8")
    if store is not None:
        store.add_counterexample(evaluation, meta_path)
    return str(meta_path)


def load_counterexamples(directory=None):
    """Yield (meta, IPInstance) pairs for all preserved counterexamples."""
    directory = Path(directory) if directory else counterexample_dir()
    if not directory.is_dir():
        return
    for meta_path in sorted(directory.glob("*.meta.json")):
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        instance_path = directory / f"{meta['instance_sha']}.json"
        if not instance_path.exists():
            continue
        yield meta, IPInstance.load(instance_path)
