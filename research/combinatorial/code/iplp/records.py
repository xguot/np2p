"""Persistent records for experiments, runs, conjectures, approaches.

Backed by SQLite with exact instance data archived as JSON. All paths
live under DATA_DIR so an entire research history stays portable.
"""

import json
import sqlite3
import time
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DB_PATH = DATA_DIR / "records.sqlite"

SCHEMA = """
CREATE TABLE IF NOT EXISTS instances (
    sha TEXT PRIMARY KEY,
    n INTEGER NOT NULL,
    m INTEGER NOT NULL,
    nnz INTEGER NOT NULL,
    bits INTEGER NOT NULL,
    family TEXT,
    name TEXT,
    data TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS experiments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    experiment_id INTEGER,
    instance_sha TEXT NOT NULL,
    candidate TEXT NOT NULL,
    verdict TEXT NOT NULL,
    candidate_status TEXT,
    reference_status TEXT,
    candidate_objective TEXT,
    reference_objective TEXT,
    candidate_time_ns INTEGER,
    reference_time_ns INTEGER,
    size_json TEXT,
    formulations_json TEXT,
    note TEXT,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS counterexamples (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    instance_sha TEXT NOT NULL,
    candidate TEXT NOT NULL,
    verdict TEXT NOT NULL,
    meta_path TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS conjectures (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    statement TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'open',
    evidence TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS approaches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    hypothesis TEXT,
    outcome TEXT NOT NULL DEFAULT 'open',
    failure_mode TEXT,
    notes TEXT,
    created_at TEXT NOT NULL
);
"""


def _now():
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def _rows(cursor):
    columns = [d[0] for d in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


class RecordStore:
    """SQLite store for the full research history."""

    def __init__(self, db_path=None):
        self.db_path = Path(db_path) if db_path else DB_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.executescript(SCHEMA)
        self.conn.commit()

    def close(self):
        self.conn.close()

    def upsert_instance(self, instance):
        self.conn.execute(
            "INSERT OR REPLACE INTO instances VALUES (?,?,?,?,?,?,?,?,?)",
            (instance.sha256(), instance.n, instance.m, instance.nnz,
             instance.encoding_length(), instance.family, instance.name,
             instance.to_json(), _now()),
        )
        self.conn.commit()
        return instance.sha256()

    def start_experiment(self, name, description=""):
        cur = self.conn.execute(
            "INSERT INTO experiments (name, description, created_at) "
            "VALUES (?,?,?)",
            (name, description, _now()),
        )
        self.conn.commit()
        return cur.lastrowid

    def add_run(self, experiment_id, instance, candidate, verdict,
                candidate_status=None, reference_status=None,
                candidate_objective=None, reference_objective=None,
                candidate_time_ns=None, reference_time_ns=None,
                size=None, formulations=None, note=""):
        self.upsert_instance(instance)
        cur = self.conn.execute(
            "INSERT INTO runs (experiment_id, instance_sha, candidate, "
            "verdict, candidate_status, reference_status, "
            "candidate_objective, reference_objective, candidate_time_ns, "
            "reference_time_ns, size_json, formulations_json, note, "
            "created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (experiment_id, instance.sha256(), candidate, verdict,
             candidate_status, reference_status,
             None if candidate_objective is None else str(candidate_objective),
             None if reference_objective is None else str(reference_objective),
             candidate_time_ns, reference_time_ns,
             None if size is None else json.dumps(size),
             None if formulations is None else json.dumps(formulations),
             note, _now()),
        )
        self.conn.commit()
        return cur.lastrowid

    def add_counterexample(self, evaluation, meta_path):
        cur = self.conn.execute(
            "INSERT INTO counterexamples (instance_sha, candidate, verdict, "
            "meta_path, created_at) VALUES (?,?,?,?,?)",
            (evaluation.instance_sha, evaluation.candidate,
             evaluation.verdict, str(meta_path), _now()),
        )
        self.conn.commit()
        return cur.lastrowid

    def add_conjecture(self, statement, status="open", evidence=""):
        cur = self.conn.execute(
            "INSERT INTO conjectures (statement, status, evidence, "
            "created_at, updated_at) VALUES (?,?,?,?,?)",
            (statement, status, evidence, _now(), _now()),
        )
        self.conn.commit()
        return cur.lastrowid

    def update_conjecture(self, conjecture_id, status, evidence=""):
        self.conn.execute(
            "UPDATE conjectures SET status = ?, evidence = ?, "
            "updated_at = ? WHERE id = ?",
            (status, evidence, _now(), conjecture_id),
        )
        self.conn.commit()

    def add_approach(self, name, hypothesis="", outcome="open",
                     failure_mode="", notes=""):
        cur = self.conn.execute(
            "INSERT INTO approaches (name, hypothesis, outcome, "
            "failure_mode, notes, created_at) VALUES (?,?,?,?,?,?)",
            (name, hypothesis, outcome, failure_mode, notes, _now()),
        )
        self.conn.commit()
        return cur.lastrowid

    def list_runs(self, candidate=None, experiment_id=None):
        query = "SELECT * FROM runs"
        clauses = []
        params = []
        if candidate is not None:
            clauses.append("candidate = ?")
            params.append(candidate)
        if experiment_id is not None:
            clauses.append("experiment_id = ?")
            params.append(experiment_id)
        if clauses:
            query += " WHERE " + " AND ".join(clauses)
        query += " ORDER BY id"
        return _rows(self.conn.execute(query, params))

    def list_conjectures(self):
        return _rows(self.conn.execute(
            "SELECT * FROM conjectures ORDER BY id"))

    def list_approaches(self):
        return _rows(self.conn.execute(
            "SELECT * FROM approaches ORDER BY id"))

    def list_counterexamples(self):
        return _rows(self.conn.execute(
            "SELECT * FROM counterexamples ORDER BY id"))

    def summarize(self):
        def one(query):
            return self.conn.execute(query).fetchone()[0]

        return {
            "instances": one("SELECT COUNT(*) FROM instances"),
            "experiments": one("SELECT COUNT(*) FROM experiments"),
            "runs": one("SELECT COUNT(*) FROM runs"),
            "counterexamples": one("SELECT COUNT(*) FROM counterexamples"),
            "conjectures": one("SELECT COUNT(*) FROM conjectures"),
            "approaches": one("SELECT COUNT(*) FROM approaches"),
        }
