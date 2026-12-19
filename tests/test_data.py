"""Sanity checks on the built database. Run `python src/build.py` first."""
from pathlib import Path

import duckdb
import pytest

DB = Path(__file__).resolve().parent.parent / "data" / "clean" / "discharge.duckdb"
pytestmark = pytest.mark.skipif(not DB.exists(), reason="run src/build.py first")


@pytest.fixture(scope="module")
def con():
    c = duckdb.connect(str(DB), read_only=True)
    yield c
    c.close()


def one(con, sql):
    return con.execute(sql).fetchone()[0]


def test_every_council_joins_to_every_source(con):
    assert one(con, "SELECT COUNT(*) FROM council_summary") == 153
    assert one(con, "SELECT COUNT(*) FROM council_unmatched") == 0


def test_one_row_per_council(con):
    assert one(con, "SELECT COUNT(*) - COUNT(DISTINCT ons_code) FROM council_summary") == 0


def test_twelve_months_per_council(con):
    assert one(con, "SELECT COUNT(*) FROM council_summary WHERE months_with_data <> 12") == 0


def test_values_are_sane(con):
    assert one(con, "SELECT COUNT(*) FROM council_summary WHERE population_2024 <= 0 OR discharges < 0 OR bed_days_lost < 0") == 0
    assert one(con, "SELECT MAX(pct_65_plus) FROM council_summary") < 0.5


def test_thurrock_is_flagged(con):
    assert one(con, "SELECT spend_anomaly FROM council_summary WHERE council_name = 'Thurrock'")
