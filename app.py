"""
Student Rule Theorem Prover — Interactive Streamlit App.
Demonstrates forward chaining (data-driven) and backward chaining (goal-driven)
propositional theorem proving with step-by-step Modus Ponens derivations.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

import pandas as pd
import streamlit as st

from src.prover import (
    Rule,
    backward_chain,
    forward_chain,
    parse_custom_rule_line,
    parse_rules,
)

st.set_page_config(
    page_title="Student Rule Theorem Prover",
    page_icon="🧠",
    layout="wide",
)

DATA_PATH = Path(__file__).parent / "data" / "sample_rules.json"


@st.cache_data
def load_presets() -> Dict:
    """Load sample rule bases from local JSON file."""
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def render_proof_steps(result) -> None:
    """Render status banner, derivation trace table, and missing premises."""
    if result.proved:
        st.success(f"THEOREM PROVED: `{result.goal}` via {result.method}")
    else:
        st.error(f"NOT PROVED: Could not derive `{result.goal}` from the given facts and rules.")

    col1, col2, col3 = st.columns(3)
    col1.metric("Proof Status", "PROVED" if result.proved else "FAILED")
    col2.metric("Steps Executed", len(result.steps))
    col3.metric("New Facts Derived", len(result.derived_facts))

    if result.steps:
        st.subheader("Step-by-Step Derivation Trace")
        rows = [
            {
                "Step": s.step_num,
                "Rule": s.rule_text,
                "Matched Facts": ", ".join(s.used_facts),
                "Derived Fact": s.derived_fact,
                "Explanation": s.explanation or "Applied Modus Ponens",
            }
            for s in result.steps
        ]
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    elif result.proved:
        st.info(f"`{result.goal}` was already present in the initial facts.")

    if not result.proved and result.missing_premises:
        st.warning("Missing leaf facts that would help prove the goal: " + ", ".join(f"`{m}`" for m in result.missing_premises))


def main() -> None:
    st.title("🧠 Student Rule Theorem Prover")
    st.caption("Interactive Horn-clause logic engine supporting Forward & Backward Chaining (100% local, zero API keys).")

    presets = load_presets()

    with st.sidebar:
        st.header("Configuration")
        mode = st.radio("Mode", ["Preset Rule Base", "Custom Rules Editor"])
        method = st.selectbox("Inference Strategy", ["Forward Chaining", "Backward Chaining"])
        st.divider()
        st.markdown(
            "**Tip:** Forward chaining starts from known facts and derives everything possible. "
            "Backward chaining starts from the goal and works backward to check premises."
        )

    if mode == "Preset Rule Base":
        preset_name = st.selectbox("Choose a scenario", list(presets.keys()))
        preset = presets[preset_name]
        st.write(preset["description"])

        rules: List[Rule] = parse_rules(preset["rules"])

        with st.expander("View Knowledge Base Rules", expanded=True):
            rule_df = pd.DataFrame(
                [{"ID": r.rule_id, "Premises (IF)": " ∧ ".join(r.premises), "Conclusion (THEN)": r.conclusion, "Explanation": r.explanation} for r in rules]
            )
            st.dataframe(rule_df, use_container_width=True, hide_index=True)

        all_possible_facts = sorted(set(preset["facts"]) | {p for r in rules for p in r.premises})
        all_conclusions = sorted({r.conclusion for r in rules} | set(preset["facts"]))

        col_left, col_right = st.columns([2, 1])
        with col_left:
            selected_facts = st.multiselect(
                "Known Facts (toggle to test how proof changes)",
                options=all_possible_facts,
                default=preset["facts"],
            )
        with col_right:
            default_idx = all_conclusions.index(preset["default_goal"]) if preset["default_goal"] in all_conclusions else 0
            goal = st.selectbox("Target Goal / Theorem", options=all_conclusions, index=default_idx)

        if st.button("Run Theorem Prover", type="primary"):
            result = forward_chain(selected_facts, rules, goal) if method == "Forward Chaining" else backward_chain(selected_facts, rules, goal)
            render_proof_steps(result)

    else:
        st.subheader("Write Your Own Rules")
        default_rules_text = (
            "A, B -> C
"
            "IF C AND D THEN E
"
            "E -> GOAL"
        )
        col_a, col_b = st.columns(2)
        with col_a:
            facts_text = st.text_input("Known Facts (comma-separated)", value="A, B, D")
        with col_b:
            goal = st.text_input("Target Goal / Theorem", value="GOAL")

        rules_text = st.text_area(
            "Rules (one per line: `A, B -> C` or `IF A AND B THEN C`)",
            value=default_rules_text,
            height=160,
        )

        if st.button("Prove Custom Theorem", type="primary"):
            facts = [f.strip() for f in facts_text.split(",") if f.strip()]
            rules = []
            errors = []
            for idx, line in enumerate(rules_text.splitlines(), start=1):
                rule, err = parse_custom_rule_line(line, idx)
                if err:
                    errors.append(err)
                elif rule:
                    rules.append(rule)

            if errors:
                for err in errors:
                    st.error(err)
            elif not goal.strip():
                st.error("Please enter a target goal.")
            else:
                result = forward_chain(facts, rules, goal) if method == "Forward Chaining" else backward_chain(facts, rules, goal)
                render_proof_steps(result)


if __name__ == "__main__":
    main()
