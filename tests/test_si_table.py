"""si/jnp_example_2027_submission.csv is generated; it must match what the script builds."""

import summarise_export
from conftest import ROOT


def test_si_example_table_is_reproducible(tmp_path):
    out = summarise_export.build_si_2027_example(tmp_path / "si.csv")
    committed = (ROOT / "si" / "jnp_example_2027_submission.csv").read_text(encoding="utf-8")
    assert out.read_text(encoding="utf-8") == committed
