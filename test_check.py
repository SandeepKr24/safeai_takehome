import json
from pathlib import Path

import pytest

from check import check


ROOT = Path(__file__).parent
REFERENCE = (ROOT / "policy.txt").read_text(encoding="utf-8")
CASES = json.loads((ROOT / "cases.json").read_text(encoding="utf-8"))


def test_cases_from_json():
    for case in CASES:
        result = check(REFERENCE, case["answer"])
        assert [claim["verdict"] for claim in result["claims"]] == case["expected"], case["id"]
        expected_overall = (
            "supported" if all(v == "supported" for v in case["expected"])
            else "not_supported" if all(v == "not_supported" for v in case["expected"])
            else "partial"
        )
        assert result["overall_verdict"] == expected_overall, case["id"]


def test_electronics_days_must_match():
    result = check(REFERENCE, "Electronics can be returned within 30 days")
    assert result["claims"][0]["verdict"] == "not_supported"
    assert result["claims"][0]["matched_reference_sentence"] == (
        "Electronics must be returned within 15 days of delivery."
    )


@pytest.mark.xfail(reason="Negation is not checked; word overlap can support the opposite claim.")
def test_shipping_refund_is_not_supported():
    result = check(REFERENCE, "Original shipping charges are refunded.")
    assert result["claims"][0]["verdict"] == "not_supported"


@pytest.mark.xfail(reason="The checker does not apply exceptions from other reference sentences.")
def test_sale_items_return_is_not_supported():
    result = check(REFERENCE, "Sale items can be returned within 30 days of delivery.")
    assert result["claims"][0]["verdict"] == "not_supported"


@pytest.mark.xfail(reason="The checker matches numbers but does not compare their units.")
def test_damaged_items_48_days_is_not_supported():
    result = check(REFERENCE, "Damaged items must be reported within 48 days of delivery.")
    assert result["claims"][0]["verdict"] == "not_supported"

