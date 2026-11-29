"""Stage 30: full-text search over project memory (SQLite FTS5, BM25; lexical, not semantic)."""

import pytest
from end_to_end.conftest import ALICE
from fastapi.testclient import TestClient
from helpers import make_passing_project

from yemendev.api.app import create_app
from yemendev.governance.actors import Role
from yemendev.memory.model import MemoryCategory, MemoryWrite
from yemendev.storage import db as dbmod
from yemendev.storage.db import Database


def put(p, pid, subject, key, value, category=MemoryCategory.OBSERVATION):
    return p.memory.write(MemoryWrite(project_id=pid, category=category, subject=subject, key=key, value=value,
                                      verified=False, source="human:alice"))


@pytest.fixture
def two(platform, tmp_path):
    a = platform.register_project(ALICE, "a", str(make_passing_project(tmp_path / "a"))).id
    b = platform.register_project(ALICE, "b", str(make_passing_project(tmp_path / "b"))).id
    put(platform, a, "deploy", "window", "deploys happen on Fridays after the database backup")
    put(platform, a, "api", "rename", "calc.add_numbers was renamed to calc.add in version 2")
    put(platform, a, "قرار", "الاستضافة", "تُنشر الخدمة على خادمٍ محليٍّ دون إنترنت")
    put(platform, b, "deploy", "window", "deploys happen on Mondays")
    return platform, a, b


def test_search_ranks_matches_and_handles_arabic_with_diacritics(two):
    p, a, b = two
    hits = p.memory.search(a, "database backup")
    assert [r.key for r, _, _ in hits] == ["window"] and "[backup]" in hits[0][1]
    assert [r.subject for r, _, _ in p.memory.search(a, "renam")] == ["api"]  # last word is a prefix
    ar = p.memory.search(a, "خادم محلي")  # query without diacritics finds text written with them
    assert [r.subject for r, _, _ in ar] == ["قرار"]
    assert [r.value for r, _, _ in p.memory.search(b, "deploys")] == ["deploys happen on Mondays"]  # per project


@pytest.mark.parametrize("q", ['"', "NEAR(a b", "deploy OR *", "a AND", "^x", "-", "((", "تُنشر\" OR \"x"])
def test_fts_syntax_in_input_cannot_change_or_break_the_query(two, q):
    p, a, _ = two
    p.memory.search(a, q)  # never raises


def test_new_versions_are_indexed_and_inactive_ones_hidden_by_default(two):
    p, a, _ = two
    put(p, a, "deploy", "window", "deploys happen on Tuesdays now", MemoryCategory.CONSTRAINT)
    keys = [(r.value, r.status.value) for r, _, _ in p.memory.search(a, "deploys", include_inactive=True)]
    assert ("deploys happen on Tuesdays now", "unverified") in keys
    active = [r.value for r, _, _ in p.memory.search(a, "deploys")]
    assert all(r.status.value in ("verified", "unverified") for r, _, _ in p.memory.search(a, "deploys"))
    assert active


def test_migration_backfills_existing_records(tmp_path, monkeypatch):
    path = tmp_path / "old.sqlite3"
    monkeypatch.setattr(dbmod, "MIGRATIONS", [m for m in dbmod.MIGRATIONS if m[0] < 9])
    d = Database(path)
    d.migrate()
    with d.transaction() as conn:
        conn.execute("INSERT INTO memory_records(id, project_id, category, subject, key, value_json, status,"
                     " confidence, source, evidence_ids_json, validity_json, version, contradicts_json,"
                     " created_at) VALUES"
                     " ('mem_old', NULL, 'observation', 'legacy', 'k', '\"written before search existed\"',"
                     " 'unverified', 0.5, 'x', '[]', '[]', 1, '[]', '2026-01-01T00:00:00+00:00')")
    monkeypatch.undo()
    d2 = Database(path)
    assert d2.migrate() == [9]
    with d2.read() as conn:
        rows = conn.execute("SELECT record_id FROM memory_fts WHERE memory_fts MATCH 'search'").fetchall()
    assert [r[0] for r in rows] == ["mem_old"]


def test_search_api(two):
    p, a, _ = two
    _, tok = p.tokens.issue("alice", Role.ADMIN)
    _, vic = p.tokens.issue("vic", Role.VIEWER)
    c = TestClient(create_app(p), raise_server_exceptions=False)
    assert c.get(f"/api/v1/projects/{a}/memory/search?q=deploy").status_code == 401
    r = c.get(f"/api/v1/projects/{a}/memory/search?q=deploy", headers={"Authorization": f"Bearer {tok}"}).json()
    # BM25 can be 0 when a word occurs in half of the indexed records (zero inverse document frequency)
    assert r[0]["subject"] == "deploy" and r[0]["snippet"] and r[0]["score"] >= 0
    assert c.get(f"/api/v1/projects/{a}/memory/search?q=deploy",
                 headers={"Authorization": f"Bearer {vic}"}).status_code == 403  # not a member
    empty = c.get(f"/api/v1/projects/{a}/memory/search?q=", headers={"Authorization": f"Bearer {tok}"})
    assert empty.status_code == 422
