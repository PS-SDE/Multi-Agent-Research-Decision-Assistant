"""Simple validator for deterministic workflow test cases.

The script loads ``test_cases.yaml`` and runs the workflow for each prompt.
It asserts that the final state contains the keys listed under ``expected_keys``.
"""

import yaml
from pathlib import Path

from workflow import run_workflow


def load_cases() -> list[dict]:
    """Load test cases from ``evaluation/test_cases.yaml``."""
    cases_path = Path(__file__).with_name("test_cases.yaml")
    with open(cases_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def validate_cases() -> None:
    cases = load_cases()
    for case in cases:
        prompt = case["prompt"]
        expected = set(case["expected_keys"])
        final_state = run_workflow(prompt)
        missing = expected - final_state.keys()
        if missing:
            raise AssertionError(f"Missing keys {missing} for case {case['name']}")
    print(f"All {len(cases)} deterministic cases passed.")


if __name__ == "__main__":
    validate_cases()
