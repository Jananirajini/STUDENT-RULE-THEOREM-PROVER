"""
Rule-Based Theorem Prover Engine (Forward & Backward Chaining).
Implements propositional Horn-clause inference using Modus Ponens with
step-by-step proof trace generation and cycle protection.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Set, Tuple


@dataclass
class Rule:
    """Represents a Horn-clause production rule: IF all(premises) THEN conclusion."""
    rule_id: str
    premises: List[str]
    conclusion: str
    explanation: str = ""

    def format_rule(self) -> str:
        lhs = " ∧ ".join(self.premises) if self.premises else "TRUE"
        return f"[{self.rule_id}] {lhs} → {self.conclusion}"


@dataclass
class ProofStep:
    """Single inference step captured during theorem proving."""
    step_num: int
    rule_id: str
    rule_text: str
    used_facts: List[str]
    derived_fact: str
    explanation: str


@dataclass
class ProofResult:
    """Final outcome of a forward or backward chaining run."""
    goal: str
    proved: bool
    method: str
    initial_facts: List[str]
    derived_facts: List[str]
    steps: List[ProofStep]
    missing_premises: List[str]


def parse_rules(raw_rules: List[Dict]) -> List[Rule]:
    """Convert JSON/dict rule definitions into Rule objects."""
    parsed: List[Rule] = []
    for idx, item in enumerate(raw_rules, start=1):
        rule_id = str(item.get("id", f"R{idx}")).strip()
        premises = [str(p).strip() for p in item.get("if", []) if str(p).strip()]
        conclusion = str(item.get("then", "")).strip()
        explanation = str(item.get("explanation", "")).strip()
        if conclusion:
            parsed.append(Rule(rule_id=rule_id, premises=premises, conclusion=conclusion, explanation=explanation))
    return parsed


def forward_chain(facts: List[str], rules: List[Rule], goal: str) -> ProofResult:
    """
    Data-driven inference (Forward Chaining).
    Repeatedly applies rules whose premises are all known until the goal is proved
    or no new facts can be derived.
    """
    known: Set[str] = {f.strip() for f in facts if f.strip()}
    goal_clean = goal.strip()
    steps: List[ProofStep] = []
    derived: List[str] = []
    fired_rules: Set[str] = set()

    if goal_clean in known:
        return ProofResult(
            goal=goal_clean,
            proved=True,
            method="Forward Chaining",
            initial_facts=sorted(known),
            derived_facts=[],
            steps=[],
            missing_premises=[],
        )

    changed = True
    while changed:
        changed = False
        for rule in rules:
            if rule.rule_id in fired_rules:
                continue
            if all(p in known for p in rule.premises):
                fired_rules.add(rule.rule_id)
                if rule.conclusion not in known:
                    known.add(rule.conclusion)
                    derived.append(rule.conclusion)
                    steps.append(
                        ProofStep(
                            step_num=len(steps) + 1,
                            rule_id=rule.rule_id,
                            rule_text=rule.format_rule(),
                            used_facts=list(rule.premises),
                            derived_fact=rule.conclusion,
                            explanation=rule.explanation,
                        )
                    )
                    changed = True
                    if rule.conclusion == goal_clean:
                        return ProofResult(
                            goal=goal_clean,
                            proved=True,
                            method="Forward Chaining",
                            initial_facts=sorted({f.strip() for f in facts if f.strip()}),
                            derived_facts=derived,
                            steps=steps,
                            missing_premises=[],
                        )

    return ProofResult(
        goal=goal_clean,
        proved=goal_clean in known,
        method="Forward Chaining",
        initial_facts=sorted({f.strip() for f in facts if f.strip()}),
        derived_facts=derived,
        steps=steps,
        missing_premises=_find_missing_premises(goal_clean, known, rules),
    )


def backward_chain(facts: List[str], rules: List[Rule], goal: str) -> ProofResult:
    """
    Goal-driven inference (Backward Chaining).
    Starts from the target goal and recursively attempts to prove rule premises,
    tracking visited goals to prevent infinite loops.
    """
    known: Set[str] = {f.strip() for f in facts if f.strip()}
    goal_clean = goal.strip()
    steps: List[ProofStep] = []
    derived: List[str] = []
    missing: Set[str] = set()

    def _prove(target: str, visiting: Set[str]) -> bool:
        if target in known:
            return True
        if target in visiting:
            return False

        visiting.add(target)
        candidate_rules = [r for r in rules if r.conclusion == target]
        if not candidate_rules:
            missing.add(target)
            visiting.remove(target)
            return False

        for rule in candidate_rules:
            if all(_prove(p, visiting) for p in rule.premises):
                known.add(target)
                derived.append(target)
                steps.append(
                    ProofStep(
                        step_num=len(steps) + 1,
                        rule_id=rule.rule_id,
                        rule_text=rule.format_rule(),
                        used_facts=list(rule.premises),
                        derived_fact=rule.conclusion,
                        explanation=rule.explanation,
                    )
                )
                visiting.remove(target)
                return True

        visiting.remove(target)
        return False

    proved = _prove(goal_clean, set())
    return ProofResult(
        goal=goal_clean,
        proved=proved,
        method="Backward Chaining",
        initial_facts=sorted({f.strip() for f in facts if f.strip()}),
        derived_facts=derived,
        steps=steps,
        missing_premises=sorted(missing) if not proved else [],
    )


def _find_missing_premises(goal: str, known: Set[str], rules: List[Rule]) -> List[str]:
    """Identify leaf facts that would be needed to unlock the goal."""
    missing: Set[str] = set()
    visited: Set[str] = set()

    def _walk(target: str) -> None:
        if target in known or target in visited:
            return
        visited.add(target)
        matches = [r for r in rules if r.conclusion == target]
        if not matches:
            missing.add(target)
            return
        for rule in matches:
            for p in rule.premises:
                if p not in known:
                    _walk(p)

    _walk(goal)
    return sorted(missing)


def parse_custom_rule_line(line: str, index: int) -> Tuple[Rule | None, str | None]:
    """
    Parse a human-readable rule line such as:
    'A, B -> C'  or  'IF high_gpa AND good_attendance THEN deans_list'
    """
    text = line.strip()
    if not text:
        return None, None

    if "->" in text:
        lhs, rhs = text.split("->", 1)
        premises = [p.strip() for p in lhs.replace("AND", ",").replace("and", ",").split(",") if p.strip()]
        conclusion = rhs.strip()
    elif "THEN" in text.upper():
        upper = text.upper()
        then_idx = upper.index("THEN")
        lhs = text[:then_idx].strip()
        if lhs.upper().startswith("IF "):
            lhs = lhs[3:].strip()
        rhs = text[then_idx + 4:].strip()
        premises = [p.strip() for p in lhs.replace("AND", ",").replace("and", ",").split(",") if p.strip()]
        conclusion = rhs
    else:
        return None, f"Line {index}: Use 'A, B -> C' or 'IF A AND B THEN C'."

    if not premises or not conclusion:
        return None, f"Line {index}: Both premises and conclusion are required."

    return Rule(rule_id=f"R{index}", premises=premises, conclusion=conclusion), None
