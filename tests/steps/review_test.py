"""The step "clean and review"."""

from flow_case import NOTES, FlowCase


class ReviewTest(FlowCase):
    def test_each_finding_ends(self):
        self.finish("feature")
        ends = {
            "Finding: two owners": "clean and review",
            "Finding: two owners\nOpen: minor": "clean and review",
            "Finding: two owners\nFixed: 1a2b3c": "READY",
            "Finding: two owners\nFixed: 1a2b3c\nFinding: a long name\nRefused: one caller": "READY",
        }
        for findings, step in ends.items():
            with self.subTest(findings):
                self.note("review", NOTES["review"].replace("None: read the diff", findings))
                self.assertEqual(self.flow(), step)
        self.assertRegex(self.run_flow().stdout, "Tell the user: a finding .*: one caller")

    def test_each_new_comment_needs_its_own_reason(self):
        self.run_flow("small")
        self.commit("api.go", "// The Change is the membership.\nx\n// Order matters here.\ny\n")
        self.finish("small", faults_in=["api.go"])
        self.note("stays", 'Stays: "Order matters here.": they swap the calls\nStays: "The Change is the membership.": why')
        printed = self.run_flow().stdout
        self.assertIn("api.go:1 (The Change is the membership.)", printed)
        self.assertNotIn("api.go:3", printed)
        self.finish("feature", faults_in=["api.go"])
        self.assertEqual(self.flow(), "clean and review")
        self.note("stays", (self.notes / "stays.md").read_text().replace(": why", ": they take it for all access"))
        self.assertEqual(self.flow(), "READY")

    def test_a_second_review_counts(self):
        self.finish("feature")
        self.note("review", f"Commit: {'0' * 40}\n" + NOTES["review"].replace("Commit: HEAD", "- **Commit:** `HEAD`"))
        self.assertEqual(self.flow(), "READY")
