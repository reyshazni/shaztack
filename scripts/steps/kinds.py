"""The steps of each kind of work, in their order. A new kind is an entry in KINDS."""

from steps.break_on_purpose import (
    TRIED,
    break_it,
    each_promise_failed_once,
    faults_caught,
    no_idle_tests,
    trial_of_a_later_change,
)
from steps.build import (
    BUILD,
    only_tests_of_the_page,
    promises_kept,
    promises_outside_the_package,
)
from steps.clear import clear
from steps.data import no_tables
from steps.know import UNDERSTOOD, know
from steps.plan import PLAN, each_task_is_ready, tasks_of_the_plan, the_approved_plan
from steps.review import REVIEW, a_reason_for_each_comment
from steps.shape import shape
from steps.task import Step, headings, in_note, line, some_text

PLANNED = Step(
    "make the plan",
    (in_note("project.md", headings(*PLAN), tasks_of_the_plan, the_approved_plan),),
    ("go/playbooks/project.md", "go/templates/project.md", "go/playbooks/levels.md"),
)


WORK = Step("finish each task of the plan", (each_task_is_ready,), ("go/playbooks/project.md",))


TEXT = Step(
    "write the text",
    (in_note("pr.md", some_text),),
    ("go/playbooks/opening-a-pr.md", "go/playbooks/pull-request.md"),
)


def with_a_shape(playbook, *trial):
    return (
        know(
            headings(*UNDERSTOOD),
            line("Other repos", 'what uses it there, or "not searched: <why>"'),
            rules=("how/SKILL.md", "why/SKILL.md", "blast-radius/SKILL.md"),
        ),
        clear(headings("Second reader")),
        shape(playbook),
        BUILD._replace(evidence=(*BUILD.evidence, only_tests_of_the_page, promises_outside_the_package, promises_kept)),
        REVIEW,
        break_it(each_promise_failed_once, faults_caught, *trial, TRIED, rules=("go/playbooks/try-it.md",)),
        TEXT,
    )


KINDS = {
    "project": (clear(headings("Second reader")), PLANNED, WORK),
    "feature": with_a_shape("feature.md", trial_of_a_later_change),
    "bug": with_a_shape("bug-fix.md"),
    "refactoring": with_a_shape("refactoring.md", trial_of_a_later_change),
    "small": (
        know(rules=("go/templates/task-small.md",)),
        clear(),
        BUILD._replace(evidence=(no_tables, *BUILD.evidence)),
        break_it(faults_caught, no_idle_tests, a_reason_for_each_comment),
        TEXT,
    ),
}
