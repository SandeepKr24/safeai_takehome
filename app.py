"""Streamlit interface for the deterministic claim checker."""

import json
from pathlib import Path

import streamlit as st

from check import check


ROOT = Path(__file__).parent
POLICY_PATH = ROOT / "policy.txt"
CASES_PATH = ROOT / "cases.json"

st.set_page_config(page_title="Claim Checker", page_icon="✓")
st.title("Claim Checker")

st.session_state.setdefault("reference_text", POLICY_PATH.read_text(encoding="utf-8"))
st.session_state.setdefault("answer_text", "")
st.session_state.setdefault("check_result", None)

with CASES_PATH.open(encoding="utf-8") as cases_file:
    examples = json.load(cases_file)

st.subheader("Examples")
example_columns = st.columns(len(examples))
for column, example in zip(example_columns, examples):
    if column.button(f"Load {example['id']}", key=f"example_{example['id']}"):
        st.session_state["answer_text"] = example["answer"]
        st.session_state["check_result"] = None

st.text_area("Reference text", key="reference_text", height=240)
st.text_area("Answer", key="answer_text", height=160)

if st.button("Check", type="primary"):
    st.session_state["check_result"] = check(
        st.session_state["reference_text"],
        st.session_state["answer_text"],
    )

result = st.session_state["check_result"]
if result is not None:
    verdict = result["overall_verdict"]
    if verdict == "supported":
        st.success(f"Overall verdict: {verdict}")
    elif verdict == "partial":
        st.warning(f"Overall verdict: {verdict}")
    else:
        st.error(f"Overall verdict: {verdict}")

    st.subheader("Claims")
    header = st.columns([2, 1, 1, 4])
    for cell, label in zip(header, ["Claim", "Verdict", "Score", "Matched reference sentence"]):
        cell.markdown(f"**{label}**")

    for claim in result["claims"]:
        row = st.columns([2, 1, 1, 4])
        row[0].write(claim["claim"])
        row[1].write(claim["verdict"])
        row[2].write(f"{claim['score']:.4f}")
        row[3].write(claim["matched_reference_sentence"] or "—")
