"""
Parse the new SQL schema + RPC files with regex and assert structural shape.

No DB connection needed — purely file-based assertions.
"""

import re
from pathlib import Path

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"

# New table names
NEW_TABLES = ("crossref_papers", "semanticscholar_papers")
SCHEMA_FILES = [SQL_DIR / f"create_{t}_schema.sql" for t in NEW_TABLES]
MATCH_FILES = [SQL_DIR / f"match_{t}.sql" for t in NEW_TABLES]


def test_schema_has_vector384():
    """Each schema file must contain `embedding vector(384)`."""
    for f in SCHEMA_FILES:
        text = f.read_text()
        assert "vector(384)" in text, f"{f.name}: missing 'vector(384)'"
        # Also verify it's specifically on the embedding column
        assert "embedding vector(384)" in text, f"{f.name}: 'embedding vector(384)' not found"


def test_schema_has_doi_unique():
    """Each schema file must have a UNIQUE constraint on doi (case-insensitive)."""
    for f in SCHEMA_FILES:
        text = f.read_text()
        assert re.search(r"unique\s*\(doi\)", text, re.IGNORECASE), \
            f"{f.name}: missing UNIQUE (doi) constraint"


def test_schema_doi_unique_named():
    """The UNIQUE constraint on doi must be named <table>_doi_uniq."""
    for f, tbl in zip(SCHEMA_FILES, NEW_TABLES):
        text = f.read_text()
        expected = f"{tbl}_doi_uniq"
        assert expected in text, f"{f.name}: missing constraint name '{expected}'"


def test_match_has_exact_rpc():
    """Each match file must contain the _exact RPC function."""
    for f, tbl in zip(MATCH_FILES, NEW_TABLES):
        text = f.read_text()
        rpc_name = f"match_{tbl}_exact"
        assert rpc_name in text, f"{f.name}: missing RPC '{rpc_name}'"


def test_match_has_bm25_rpc():
    """Each match file must contain the _bm25 RPC function."""
    for f, tbl in zip(MATCH_FILES, NEW_TABLES):
        text = f.read_text()
        rpc_name = f"match_{tbl}_bm25"
        assert rpc_name in text, f"{f.name}: missing RPC '{rpc_name}'"


def test_schema_table_name():
    """Schema CREATE TABLE must reference the correct table name."""
    for f, tbl in zip(SCHEMA_FILES, NEW_TABLES):
        text = f.read_text()
        expected = f"create table if not exists public.{tbl}"
        assert expected in text.lower(), f"{f.name}: missing table '{tbl}'"


def test_match_refers_to_correct_table():
    """Match RPCs must select FROM the correct table."""
    for f, tbl in zip(MATCH_FILES, NEW_TABLES):
        text = f.read_text()
        # Look for "from public.<table>" in the SQL
        pattern = rf"from\s+public\.{re.escape(tbl)}"
        matches = re.findall(pattern, text, re.IGNORECASE)
        assert len(matches) >= 2, \
            f"{f.name}: expected >=2 references to 'public.{tbl}', found {len(matches)}"


def test_schema_fts_index():
    """Each schema file must have a GIN FTS index on title || abstract."""
    for f in SCHEMA_FILES:
        text = f.read_text()
        assert "using gin" in text.lower(), f"{f.name}: missing GIN index"
        assert "to_tsvector" in text.lower(), f"{f.name}: missing to_tsvector in index"


def test_match_exact_returns_pdf_url():
    """The _exact RPC must return pdf_url in its output columns."""
    for f in MATCH_FILES:
        text = f.read_text()
        # Find the _exact function's RETURNS TABLE block
        exact_match = re.search(
            r"match_\w+_exact[^;]*?returns\s+table\s*\(([^)]+)\)",
            text, re.IGNORECASE | re.DOTALL
        )
        assert exact_match is not None, f"{f.name}: could not find _exact RETURNS TABLE"
        assert "pdf_url" in exact_match.group(1), f"{f.name}: _exact RPC missing pdf_url in returns"


def test_match_bm25_returns_score():
    """The _bm25 RPC must return a score column."""
    for f in MATCH_FILES:
        text = f.read_text()
        assert "ts_rank_cd" in text, f"{f.name}: _bm25 RPC missing ts_rank_cd"
