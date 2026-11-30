# tests/test_ingestion.py
from __future__ import annotations

import sys
import textwrap


def test_summarize_csv(tmp_path):
    from omnipitch.core.ingestion import summarize_csv

    p = tmp_path / "sample.csv"
    p.write_text(
        textwrap.dedent(
            """\
            a,b,c
            1,2,3
            4,5,6
            """
        )
    )
    s = summarize_csv(p)
    assert s.row_count == 2
    assert s.column_names == ("a", "b", "c")
    assert s.path.name == "sample.csv"


def test_core_does_not_import_qt():
    """Guardrail: `core` must never drag PySide6 into the process."""
    import core  # noqa: F401

    assert "PySide6" not in sys.modules