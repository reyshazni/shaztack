"""The step "break it on purpose"."""

from flow_case import CHECK, NOTES, FlowCase, new_file


class BreakOnPurposeTest(FlowCase):
    def test_what_nobody_tried_is_shown_to_the_user(self):
        self.finish("feature")
        self.note("review", NOTES["review"].replace("Tried: cart: the sum is right", "looked at it"))
        self.assertEqual(self.flow(), "break it on purpose")
        self.note("review", NOTES["review"].replace("Tried: cart", "Tried: cart: fine\nNot tried: refund"))
        self.assertIn("Tell the user: not tried in the app: refund", self.run_flow().stdout)

    def test_faults_are_needed_on_the_last_commit_and_as_they_were_tried(self):
        self.finish("feature")
        fault = self.notes / "faults/2.patch"
        good = fault.read_text()
        fault.write_text(good + "\n")
        self.assertEqual(self.flow(), "break it on purpose")
        fault.write_text(good)
        self.assertEqual(self.flow(), "READY")

    def test_more_product_lines_need_more_faults(self):
        self.run_flow("feature")
        self.commit("tests.py", "x\n" * 900)
        self.commit("product.py", "x\n" * 399)
        self.finish("feature", faults_in=["product.py"])
        self.assertEqual(self.flow(), "READY")
        self.commit("product.py", "x\n" * 400)
        self.finish("feature", faults_in=["product.py"])
        self.assertIn("4 or more faults", self.run_flow().stdout)

    def test_the_faults_spread_over_the_changed_files(self):
        self.run_flow("feature")
        self.commit("one.py", "x\n" * 150)
        self.commit("two.py", "x\n" * 150)
        self.finish("feature", faults_in=["one.py"])
        self.assertIn("more of the changed files, such as two.py", self.run_flow().stdout)
        self.finish("feature", faults_in=["one.py", "two.py"])
        self.assertEqual(self.flow(), "READY")

    def test_a_small_change_keeps_no_idle_test(self):
        self.run_flow("small")
        self.commit("app_test.py", "def test_useful(): pass\ndef test_idle(): pass\n")
        self.finish("small")
        (self.notes / "faults/0.log").write_text("FAILED app_test.py::test_useful")
        self.assertIn("a test that failed: test_idle\n", self.run_flow().stdout)

    def test_each_promise_was_seen_to_fail(self):
        self.finish("feature")
        self.see_the_promises_fail(names="another")
        self.assertIn("the test of each of these promises fail: is-built\n", self.run_flow().stdout)
        (self.notes / "faults/0.log").write_text("FAIL test_promises/is-built-twice")
        self.assertEqual(self.flow(), "break it on purpose", "the name is a part of another one")
        (self.notes / "faults/0.log").write_text("FAIL test_promises/is-built")
        self.assertEqual(self.flow(), "READY")
        (self.notes / "promises/seen").write_text("old\n")
        self.assertIn("the promises on the old code: python3", self.run_flow().stdout)

    def test_no_faults_is_an_answer_only_if_no_test_can_run_the_change(self):
        self.run_flow("small")
        self.commit("main.tf", "x")
        self.finish("small")
        self.sh("rm -r .shaztack/task/faults")
        self.assertEqual(self.flow(), "break it on purpose")
        self.note("faults", "No faults: the plan shows it")
        self.assertIn("Tell the user: no test was tried with a fault: the plan shows it", self.run_flow().stdout)
        self.commit("app.py", "without a test")
        self.assertEqual(self.prove("HEAD", CHECK), (0, "PROVEN"))
        self.assertEqual(self.flow(), "break it on purpose")

    def test_a_trial_passes_the_check_on_the_last_commit(self):
        self.finish("feature")
        self.assertIn("It touched: twin.py", self.run_flow().stdout)
        (self.notes / "trial.patch").unlink()
        self.assertEqual(self.flow(), "break it on purpose")
        (self.notes / "trial.patch").write_text(new_file("notes.md"))
        self.assertIn("that changes the product", self.run_flow().stdout)
        self.note("design", NOTES["design"] + "\nNo twin: it is one text")
        self.assertIn("Tell the user: no later change was tried: it is one text", self.run_flow().stdout)

    def test_a_trial_touches_only_what_the_design_names(self):
        self.finish("feature")
        design = (self.notes / "design.md").read_text()
        (self.notes / "design.md").write_text(design.replace("twin.py", "other.py"))
        self.assertIn('"## Later changes" does not name twin.py', self.run_flow().stdout)
        (self.notes / "design.md").write_text(f"{design.replace('twin.py', 'other.py')}\nAlso touched: twin.py: a test fails")
        self.assertIn("a later change also needs an edit in: twin.py: a test fails", self.run_flow().stdout)

    def test_a_bug_needs_no_later_change(self):
        self.finish("bug")
        (self.notes / "trial.patch").unlink()
        self.assertEqual(self.flow(), "READY")
