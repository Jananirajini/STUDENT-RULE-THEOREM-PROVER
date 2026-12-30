# Student Rule Theorem Prover

An interactive, open-source web application for exploring rule-based theorem proving using **Forward Chaining** and **Backward Chaining** over propositional Horn-clause rules.

## Overview
Built for learning automated reasoning and symbolic AI, this app takes a set of known facts, IF-THEN production rules, and a target goal. It attempts to prove the theorem using Modus Ponens and displays a clear step-by-step derivation trace—or highlights the missing leaf premises when a proof cannot be completed.

## Features
- **Forward & Backward Chaining:** Compare data-driven and goal-driven inference on the exact same rule base.
- **Step-by-Step Proof Trace:** View every rule fired, matched premises, derived fact, and explanation.
- **Missing Premise Diagnostics:** Automatically surfaces missing facts needed to complete a failed proof.
- **Built-in Scenarios & Custom Editor:** Explore Academic Eligibility, Propositional Logic Practice, and CS Prerequisite checks—or enter your own rules.

## Tech Stack
- Python 3.10+
- Streamlit
- pandas

## Project Structure
```text
student_rule_theorem_prover/
├── app.py                  # Streamlit user interface
├── requirements.txt        # Python dependencies
├── README.md               # Project documentation
├── data/
│   └── sample_rules.json   # Ready-to-run preset rule bases
└── src/
    ├── __init__.py
    └── prover.py           # Forward/backward chaining engine & parser
```

## Setup & Run
```bash
cd student_rule_theorem_prover
python -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```
