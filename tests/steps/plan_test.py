"""A project: its plan and its tasks."""

from flow_case import CHECK, NOTES, PLAN, FlowCase


class PlanTest(FlowCase):
    def test_a_project_goes_from_the_plan_to_its_tasks(self):
        folder = self.repo / ".shaztack/big"
        self.assertEqual(self.flow_of("big", "project"), "settle what is unclear")
        (folder / "unclear.md").write_text(NOTES["unclear"])
        self.assertEqual(self.flow_of("big"), "make the plan")
        self.write_plan(folder, PLAN)
        self.assertEqual(self.flow_of("big"), "finish each task of the plan")
        self.assertIn("2 of 2 tasks (task new, second new). Next: flow.py task small", self.printed)
        self.run_flow("small")
        self.small_change()
        self.assertEqual(self.flow(), "READY")
        self.flow_of("big")
        self.assertRegex(self.printed, r"1 of 2 tasks \(task READY at \w{8}, second new\)\. Next: flow\.py second bug")
        self.commit("later.txt", "more")
        self.assertEqual(self.flow(), "build and prove")
        self.flow_of("big")
        self.assertIn("task open", self.printed)
        self.write_plan(folder, PLAN.replace("## Not", "Dropped: second: nobody needs it\n## Not").replace("| task |", "| `task` |"))
        self.prove("HEAD", CHECK)
        self.break_it()
        self.assertEqual(self.flow(), "READY")
        self.assertEqual(self.flow_of("big"), "READY")
        self.assertIn("a task of the plan was dropped: second: nobody needs it", self.printed)

    def test_the_plan_is_complete_and_approved(self):
        folder = self.repo / ".shaztack/big"
        self.run_flow_of("big", "project")
        (folder / "unclear.md").write_text(NOTES["unclear"])
        for change, missing in (
            (("| bug |", "| project |"), "a kind for second"),
            (("| second |", "| the second |"), 'not "the second"'),
            (("| task | small", "| second | small"), "an own short name"),
            (("| none |", "| second |"), "what task needs, as names of tasks above it"),
            (("| it builds |", "| |"), "each cell of task"),
            (("## Not in it\nx", ""), '"## Not in it"'),
        ):
            with self.subTest(missing):
                self.write_plan(folder, PLAN.replace(*change))
                self.assertEqual(self.flow_of("big"), "make the plan")
                self.assertIn(missing, self.printed)
        self.write_plan(folder, PLAN)
        (folder / "project.md").write_text((folder / "project.md").read_text().replace("it builds", "it flies"))
        self.assertEqual(self.flow_of("big"), "make the plan", "the user approved another plan")
        self.assertIn("----- page", self.printed)
