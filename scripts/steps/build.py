"""Build and prove."""

import re

import promises
from notes.markdown import names_file, text_under, values
from notes.state import needed_checks, not_ours, proofs, read
from source import comments, repo
from steps.task import SKILLS, Step, short
from steps.testing import (
    no_test_switched_off,
    old_tests_changed_for_a_reason,
    one_way_of_testing,
    the_testing_page_is_true,
)

# More edited files than this need a reason for each.
MANY_FILES = 5


def new_commit(task):
    if task.commit in (None, task.start):
        return ["a commit since the start of the task"]
    if task.start and not repo.builds_on(task.commit, task.start):
        return [
            f"a commit that builds on {task.start}, where the task started. Go to the branch of the task. "
            f'After a rebase, write "{task.kind} <new base>" into {task.folder / "kind"}'
        ]
    return []


def everything_committed(task):
    ours = [file for file in repo.uncommitted() if file not in not_ours(task)]
    return ours and [
        f"a commit of {short(ours)}. If the user made a change, "
        f"add its line to {task.folder / 'not-ours'}, as it stands here"
    ]


def a_reason_for_each_edited_file(task):
    """No limit, because a limit makes giant files. Two reasons are two reviews, unless the user hears why not."""
    edited = repo.edited_by_hand(task.start, task.commit)
    if len(edited) <= MANY_FILES:
        return []
    text = read(task.folder / "spread.md")
    reasons, files, forgotten = (values(text, name) for name in ("Reason", "Files", "Forgotten"))
    without = [name for name in edited if not any(names_file(value, name) for value in files)]
    missing = []
    if without or not len(reasons) == len(files) == len(forgotten):
        missing.append(
            'for each reason to change the three lines "Reason: <what changes>", "Files: <its files>" and '
            f'"Forgotten: <what fails if one of them is forgotten>". Without a reason now: {short(without) or "none"}'
        )
    if any(re.match(r"`?nothing\b", value, re.IGNORECASE) for value in forgotten):
        missing.append('one owner for the rule, or a test that fails, where "Forgotten:" says nothing')
    if len(reasons) > 1 and not values(text, "Together"):
        missing.append('a pull request for each reason, or a line "Together: <why one cannot ship without the other>"')
    return missing and [
        f"in {task.folder / 'spread.md'}, because {len(edited)} files of the product are edited: {', '.join(missing)}. "
        f"See {SKILLS / 'go/principles/one-reason-one-place.md'}"
    ]


def proof_of_the_last_commit(task):
    checks, proven = needed_checks(task), proofs(task)
    if not checks:
        return [f"the proof of commit {task.commit}, which prove.sh writes"]
    return [f"the proof of commit {task.commit} with: {check}" for check in checks if check not in proven]


def short_comments(task):
    """The limit is for a script, the reason for a reader."""
    allowed = read(task.folder / "comments.md")
    long = [place for place in comments.too_long(task.start, task.commit) if place.rpartition(":")[0] not in allowed]
    return long and [
        f"comments of one line and at most {comments.LONGEST} characters that say why, or none, at {short(long)}. "
        f"If the repo requires a long one, name the file and the rule in {task.folder / 'comments.md'}"
    ]


def only_tests_of_the_page(task):
    """The page is the budget of tests. One more test costs a yes of the user, not an excuse."""
    page = text_under(read(task.folder / "design.md"), promises.PLACE)
    extra = [name for name in repo.new_tests(task.start, task.commit) if not promises.named_in(page, [name])]
    return extra and [
        f"the removal of tests outside the page: {short(extra, most=20)}. Delete what only helped to build. "
        'If it is a rule that the user needs, propose it as a promise. '
        'The line "Runner:" names the test function that runs the table'
    ]


def promises_outside_the_package(task):
    design = read(task.folder / "design.md")
    inside = promises.inside_the_package(design, task.start, task.commit)
    if not inside or values(design, "Runner inside"):
        return []
    return [
        f'the tests of the promises in "package <name>_test", because private names change: {short(inside)}. '
        'If that is impossible, a line "Runner inside: <why>" in design.md'
    ]


def promises_kept(task):
    """Who builds can make a test green by changing it, so a changed line needs a reason that the user sees."""
    design = read(task.folder / "design.md")
    files = promises.runner_files(design, task.start, task.commit)
    lost = repo.lines_taken_from(files, task.start, task.commit)
    if not lost or values(design, "Promise test changed"):
        return []
    return [
        f"the tests of the promises as the tester wrote them, because lines were changed or removed in {short(lost)}. "
        'If it is right, a line "Promise test changed: <what and why, and who accepted it>" in design.md'
    ]


BUILD = Step(
    "build and prove",
    (
        new_commit,
        everything_committed,
        a_reason_for_each_edited_file,
        one_way_of_testing,
        the_testing_page_is_true,
        old_tests_changed_for_a_reason,
        no_test_switched_off,
        short_comments,
        proof_of_the_last_commit,
    ),
    ("go/playbooks/build.md", "go/templates/slice.md"),
)
