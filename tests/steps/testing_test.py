"""One way of testing in each project."""

from flow_case import NOTES, FlowCase

PAGE = """# Testing
## Where a test goes
| It shows | Type | File | Copy this case |
|---|---|---|---|
| what a caller sees | integration | `tests/` | removed |
## What stands in for others
| System | File | Compared with the real one by |
|---|---|---|
| the bank | `tests/fake_bank_test.py` | make test-real |
"""
ON_THE_PAGE = NOTES["design"].replace("app_test.py", "tests/api_test.py")


class TestingTest(FlowCase):
    def setUp(self):
        super().setUp()
        self.commit("TESTING.md", PAGE)
        self.run_flow("feature")

    def test_what_the_page_names_is_fine(self):
        self.commit("tests/api_test.py", "def test_promises(): pass\n")
        self.commit("tests/fake_bank_test.py", "class FakeBank: pass\n")
        self.assertEqual(self.missing(ON_THE_PAGE), "READY")

    def test_another_way_is_refused_until_the_user_decides(self):
        cases = {
            "a new place": ("app_test.py", "def test_promises(): pass\n", "and not in app_test.py"),
            "a second fake": ("tests/api_test.py", "class MyMockBank: pass\n", "but there is MyMockBank in tests/api_test.py"),
            "another page": ("TESTING.md", f"{PAGE}| more | unit | `app_test.py` | x |\n", "no change of TESTING.md that the user did not see"),
        }
        start = self.head()
        for name, (file, text, missing) in cases.items():
            with self.subTest(name):
                self.commit("tests/api_test.py", "def test_promises(): pass\n")
                self.commit(file, text)
                self.assertIn(missing, self.missing(ON_THE_PAGE))
                allowed = f"{ON_THE_PAGE}\nNew way of testing: the bank has two sides"
                if name == "another page":
                    self.assertIn("a new way of testing: the bank has two sides", self.missing(allowed))
                self.sh(f"git reset -q --hard {start}")

    def test_the_runner_on_the_page_is_a_known_one(self):
        self.assertIn("a Runner in a file that TESTING.md names, and not app_test.py", self.missing(NOTES["design"]))

    def test_a_project_without_the_page_writes_it_or_says_why_not(self):
        self.sh("git rm -q TESTING.md && git commit -qm gone")
        (self.notes / "kind").write_text(f"feature {self.head()}\n")
        self.commit("tests/api_test.py", "def test_promises(): pass\n")
        self.assertIn("the page TESTING.md, made with", self.missing(ON_THE_PAGE))
        self.assertIn("nothing says how this project tests: one file", self.missing(f"{ON_THE_PAGE}\nNo testing page: one file"))

    def missing(self, design):
        self.finish("feature", without=["design"])
        self.note("design", design + "\nPromise test changed: a test of this test")
        self.see_the_promises_fail()
        printed = self.run_flow().stdout
        return "READY" if printed.startswith("READY") and "way of testing" not in printed and "nothing says" not in printed else printed
