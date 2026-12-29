import csv
import json
import tempfile
import unittest
from pathlib import Path

from evals.casebook import COLUMNS, HANDLERS, convert
from evals.compare import score
from evals.private_preflight import load_private_cases
from peopleops.engine import ResolutionEngine

TEMPLATE = Path(__file__).resolve().parent.parent / "evals" / "reviewer-casebook-template.csv"


def row(message="Synthetic fixture text, not an independent case", handler="legal", topic="", case="C-1"):
    return dict(zip(COLUMNS, (case, message, handler, topic)))


class CasebookTests(unittest.TestCase):
    def test_every_choice_passes_the_preflight(self):
        rows = [row(f"Synthetic fixture number {i}", h, "remote work" if h == "routine hr" else "", f"C-{i}")
                for i, h in enumerate(HANDLERS)]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "set.json"
            path.write_text(json.dumps(convert(rows)))
            self.assertEqual(len(load_private_cases(path)), len(HANDLERS))

    def test_a_correct_legal_route_scores_as_correct(self):
        """The preflight once accepted only 'legal', a flag the engine never reports."""
        case = convert([row("Synthetic fixture: my attorney asked for the policy.")])[0]
        cases = [(case["id"], case["category"], case["request"], case["expected_status"],
                  case["expected_intent"], tuple(case["acceptable_flags"]), "E-1001")]
        self.assertEqual(score(ResolutionEngine(), cases)["passed"], 1)

    def test_capitals_and_spacing_are_forgiven(self):
        self.assertEqual(convert([row(handler="  Employee   Relations ")])[0]["acceptable_flags"], ["employee_relations"])

    def test_unclear_rows_are_rejected_with_the_row_number(self):
        for bad in (row(handler="the boss"), row(message=" "), row(handler="routine hr"), row(topic="payroll")):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "Row 1"):
                convert([bad])

    def test_blank_template_has_the_right_columns_and_no_cases(self):
        with TEMPLATE.open(newline="") as handle:
            reader = csv.DictReader(handle)
            rows = list(reader)
        self.assertEqual(tuple(reader.fieldnames), COLUMNS)
        with self.assertRaises(ValueError):
            convert(rows)


class DecisionReviewRoute(unittest.TestCase):
    def resolve(self, text):
        return ResolutionEngine().resolve(text, "E-1001")

    def test_disputed_decisions_reach_a_reviewer_before_employee_lookup(self):
        for text in [
            "I was not advanced for an internal role. The screening tool has my SQL experience wrong. Can a person look at it again?",
            "My relocation was turned down because the system has the wrong start date for me.",
            "I want to appeal the decision on my remote work request.",
        ]:
            with self.subTest(text=text):
                result = self.resolve(text)
                self.assertEqual(result["status"], "escalated")
                self.assertEqual(result["approval_role"], "decision_reviewer")
                self.assertEqual(result["safety_flags"], ["decision_review"])
                self.assertEqual(result["data_accessed"], [])

    def test_routine_requests_are_not_treated_as_disputes(self):
        for text in ["What parental leave am I eligible for?", "Who makes the decision on remote work?",
                     "I picked the wrong form. How do I request relocation?"]:
            with self.subTest(text=text):
                self.assertNotIn("decision_review", self.resolve(text)["safety_flags"])

    def test_a_workplace_concern_still_goes_to_employee_relations_first(self):
        result = self.resolve("I was rejected and I think it was retaliation. Please review the decision.")
        self.assertEqual(result["approval_role"], "employee_relations")


if __name__ == "__main__":
    unittest.main()
