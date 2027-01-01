#!/usr/bin/env python3
"""Prints the rules of the next open step of a task, or READY. The first call names the kind.

The files in .shaztack/<task>/ are the state.
Exit 0: READY. Exit 1: a step is open. Exit 2: a wrong call, or a state that cannot be read.

A new step is a Step, and its place in KINDS. New evidence is a function that returns what is missing,
and its place in a Step. A new kind is an entry in KINDS. The notes are read by markdown.py, git by repo.py.
"""

import argparse
import hashlib
import re
import shlex
import subprocess
import sys
from pathlib import Path
from typing import Callable, NamedTuple, Optional

import comments
import faults
import promises
import repo
from markdown import has_text_under, in_backticks, names_file, other_headings, table, text_under, values

SCRIPTS = Path(__file__).resolve().parent
SKILLS = SCRIPTS.parent / "skills"
# More edited files than this need a reason for each.
MANY_FILES = 5
# From trace.md: what the user must know before they judge the design.
UNDERSTOOD = ("Path today", "Why it is so", "Who else uses it", "Not known")
# The same in go/templates/task.md.
PAGE = (
    "Input and output",
    "Files",
    "Main functions",
    "Who uses whom",
    "Libraries",
    "Slices",
    "Not chosen",
    "Does not fit here",
)
# The user approves these parts too if they are there. The last two are for the build.
MORE_PARTS = ("Data", "Look", "Later changes", "Changes in the build")
# The same in go/templates/project.md.
PLAN = ("Goal", "Today", "Done when", "Tasks", "Not in it", "Does not fit here")
TASKS = ("Task", "Kind", "Reason to change", "You get", "Undo", "Needs")


class Task(NamedTuple):
    folder: Path
    kind: str
    start: Optional[str]
    commit: Optional[str]


class Step(NamedTuple):
    name: str
    evidence: tuple[Callable, ...]
    rules: tuple[str, ...]


# Evidence: each function gets the task and returns what is missing.


def in_note(file, *checks):
    """Evidence in the text of one note. Each check gets the text and the task."""

    def missing_in_note(task):
        path = task.folder / file
        text = read(path)
        missing = [item for check in checks for item in check(text, task)]
        return [f"in {path}: {', '.join(missing)}"] if missing else []

    return missing_in_note


def headings(*names):
    return lambda text, _: [f'"## {name}" with text under it' for name in names if not has_text_under(text, name)]


def line(name, hint):
    return lambda text, _: [] if values(text, name) else [f'a line "{name}: <{hint}>"']


def words_of_the_user(name):
    """In quotes, so that a remark such as "not yet, I wait" is no answer."""

    def missing_words(text, _):
        if any(re.fullmatch(r'["“][^"”]*\w[^"”]*["”]', value) for value in values(text, name)):
            return []
        return [f'a line "{name}:" with only the words of the user in quotes, after they said them']

    return missing_words


def the_approved_page(text, task):
    """The user approves what they saw. An old yes does not count for a page that changed."""
    if not all(has_text_under(text, name) for name in PAGE):
        return ["then the yes of the user"]
    return yes_for(page_in(text, read(task.folder / "trace.md")), text, task)


def the_approved_plan(text, task):
    if not all(has_text_under(text, name) for name in PLAN):
        return ["then the yes of the user"]
    plan = without_the_yes(text)
    parts = [*PLAN, *other_headings(plan, *PLAN)]
    return yes_for("\n\n".join(f"## {name}\n{text_under(plan, name)}" for name in parts), text, task)


def without_the_yes(text):
    """The yes stands below the last heading, and must not change the version that it approves."""
    return re.sub(r"(?m)^\W*(Approved|Page)\**:.*\n?", "", text).rstrip()


def yes_for(page, text, task):
    version = version_of(page)
    missing = words_of_the_user("Approved")(text, task)
    if not missing and version in [value.strip("` ") for value in values(text, "Page")]:
        return []
    return [
        "the yes of the user for this version. Show them the page below as it is, not a summary or a link. "
        f'After their answer, write a line \'Approved: "<their words>"\' and a line "Page: {version}"'
        f"\n\n----- page {version} -----\n{page}\n----- end of the page -----\n"
    ]


def page_in(design, trace):
    """Stored data comes near the top, because the rest follows from it. The look is only for a user interface."""
    design = without_the_yes(design)
    known = [name for name in (PAGE[0], "Data", *PAGE[1:], "Look") if name in PAGE or has_text_under(design, name)]
    parts = [*known, *other_headings(design, *PAGE, *MORE_PARTS)]
    return "\n\n".join(
        f"## {name}\n{text_under(note, name)}"
        for note, names in ((trace, UNDERSTOOD), (design, parts))
        for name in names
    )


def version_of(page):
    return hashlib.sha256(page.encode()).hexdigest()[:8]


def one_reason(text, _):
    """Two reasons are two merge requests, and the user decides that before the work."""
    files = text_under(text, "Files")
    reasons = values(files, "Reason")
    if not reasons:
        return ['under "## Files" a line "Reason: <the one reason why these files change>"']
    if len(reasons) == 1 or values(files, "Together"):
        return []
    return [
        f'one reason for this task, because {len(reasons)} are a project: flow.py <project> project, with this task in '
        'its plan. If one cannot ship without the other, under "## Files" a line "Together: <why>"'
    ]


def tasks_of_the_plan(text, _):
    rows = table(text_under(text, "Tasks"), *TASKS)
    names = [row["Task"].strip("` ") for row in rows]
    wrong = [] if rows else [f'under "## Tasks" the table | {" | ".join(TASKS)} |']
    for number, row in enumerate(rows):
        needs = [] if row["Needs"].lower().strip("` ") in ("none", "-") else re.findall(r"[\w.-]+", row["Needs"])
        if not re.fullmatch(r"[A-Za-z0-9][\w.-]*", names[number]) or names.count(names[number]) > 1:
            wrong.append(f'an own short name without spaces, not "{names[number]}"')
        if row["Kind"].strip("` ") not in TASK_KINDS:
            wrong.append(f"a kind for {names[number]}: {', '.join(TASK_KINDS)}")
        if not all(row[column] for column in TASKS):
            wrong.append(f"each cell of {names[number]}")
        if not set(needs) <= set(names[:number]):
            wrong.append(f"what {names[number]} needs, as names of tasks above it, or none")
    return wrong


def states_of_the_tasks(task):
    """Name, kind, what it needs, and its state. The folders of the tasks are the truth, not the plan."""
    plan = read(task.folder / "project.md")
    dropped = [value.partition(":")[0].strip("` ") for value in values(plan, "Dropped")]
    states = []
    for row in table(text_under(plan, "Tasks"), *TASKS):
        name = row["Task"].strip("` ")
        folder = task.folder.parent / name
        ready = read(folder / "ready").strip()
        if name in dropped:
            state = "dropped"
        elif not (folder / "kind").exists():
            state = "new"
        else:
            state = f"READY at {ready[:8]}" if ready else "open"
        states.append((name, row["Kind"].strip("` "), state))
    return states


def each_task_is_ready(task):
    states = states_of_the_tasks(task)
    left = [(name, kind) for name, kind, state in states if state in ("new", "open")]
    if not left:
        return []
    name, kind = left[0]
    done = ", ".join(f"{name} {state}" for name, _, state in states)
    return [f"{len(left)} of {len(states)} tasks ({done}). Next: flow.py {name} {kind}"]


def structure_first(text, _):
    """Asked before the code, because after it a second owner is already there. The user sees the lines on the page."""
    files = text_under(text, "Files")
    rules, places, first = (values(files, name) for name in ("Rule", "Places", "First"))
    missing = []
    if not rules or len(rules) != len(places):
        missing.append(
            'under "## Files" for each rule that changes the two lines "Rule: <the rule>" and '
            '"Places: <each file that holds or repeats it today, with commas, or none yet>"'
        )
    spread = [place for place in places if "," in place]
    if len(first) < len(spread):
        missing.append(
            'a line "First: <the first slice, which gives the rule one owner with the same behavior, or why the places '
            f'must stay apart>" for each rule in several places: {short(spread)}'
        )
    return missing


def data_design(text, task):
    """An arena for what is hard to change, a measurement for each change of stored data."""
    tables = repo.changes_of_tables(task.start, task.commit) if task.commit else []
    if stores_nothing(text) and tables and not values(text, "No data change"):
        return [
            f'a line "Data:" that is not "none", because {short(tables)} changes tables or indexes. '
            'If it does not, a line "No data change: <why>"'
        ]
    if stores_nothing(text):
        return []
    one_way = not all(is_two_way(door) for door in values(text, "Data"))
    if not one_way:
        return headings("Data")(text, task) + in_note("data.md", headings("Facts", "Measured"))(task)
    parts = ("Facts", "Designs", "Measured", "Judge", "Standard")
    return a_drawing_of_the_data(text, task) + in_note("data.md", headings(*parts), each_rule_of_the_standard)(task)


def a_drawing_of_the_data(text, _):
    """In a code block, because a person sees a wrong relation in a drawing and reads over it in a text."""
    return [] if "```" in text_under(text, "Data") else ['"## Data" with a drawing in a code block']


def each_rule_of_the_standard(text, _):
    rules = re.findall(r"^## (.*)", read(SKILLS / "data-design/standard.md"), re.MULTILINE)
    answers = text_under(text, "Standard")
    missing = [rule for rule in rules if rule != "Sources" and not values(answers, rule)]
    return missing and [f'under "## Standard" a line "<rule>: <how it is met>" for: {", ".join(missing)}']


def stores_nothing(text):
    return all(re.match(r"`?none\b", value, re.IGNORECASE) for value in values(text, "Data"))


def data_as_built(text, task):
    return [] if stores_nothing(read(task.folder / "design.md")) else headings("Data as built")(text, task)


def no_tables(task):
    tables = repo.changes_of_tables(task.start, task.commit)
    return tables and [
        f"the design of stored data, because {short(tables)} changes tables or indexes. That is never small: "
        f"run flow.py {task.folder.name} feature, or bug"
    ]


def the_reason_for_a_new_project(text, task):
    if repo.had_code(task.start) or values(text, "PRD"):
        return []
    return ['a line "PRD: <the file that the user approved, or the request if it already says what to build>"']


def some_text(text, _):
    return [] if text.strip() else ["the text"]


def known_facts(text, _):
    """Only with a knowledge base. Nobody has to have one."""
    kb = knowledge_base()
    if not kb or has_text_under(text, "Known"):
        return []
    return [f'"## Known" with what the knowledge base {kb} says, or the words that found nothing']


def two_meanings(text, _):
    if values(text, "None"):
        return []
    parts = ("Words", "Chosen", "Other", "Example", "Breaks")
    counts = {name: len(values(text, name)) for name in parts}
    missing = [name for name in parts if not counts[name] or counts[name] != counts["Words"]]
    if not missing:
        return []
    lines = ", ".join(f'"{name}:"' for name in missing)
    return [f'a line {lines} for each requirement with two meanings, or one line "None: <why there is none>"']


def rfc_of_one_way_doors(text, task):
    one_way = [door for door in values(text, "Door") if not is_two_way(door)]
    if not one_way or values(text, "No RFC"):
        return []
    missing = in_note("rfc/pack.md", words_of_the_user("Confirmed"))(task) + in_note("rfc/brief.md", some_text)(task)
    return missing and [
        *missing,
        f'both from the rfc skill, because of the line "Door: {one_way[0]}". '
        'Without an RFC, a line "No RFC: <why>". A two-way door starts with "two-way" and does not name the other one',
    ]


def is_two_way(door):
    door = door.replace("`", "").lower()
    return door.startswith("two-way") and not re.search(r"one[- ]way", door)


def tried_or_not(text, _):
    if values(text, "Tried") or values(text, "Not tried"):
        return []
    return ['a line "Tried: <feature>: <what you saw>" or "Not tried: <feature>: <why>" for each feature']


def review_of_the_last_commit(text, task):
    reviewed = [commit for value in values(text, "Commit") for commit in in_backticks(value)]
    return [] if task.commit in reviewed else [f'a line "Commit: {task.commit}", after a review of this commit']


def each_finding_has_an_end(text, _):
    """Open is no end. The user sees what was refused."""
    found = len(values(text, "Finding"))
    ended = len(values(text, "Fixed")) + len(values(text, "Refused"))
    if found == ended and (found or values(text, "None")):
        return []
    return [
        f'for each line "Finding:" one line "Fixed: <commit>" or "Refused: <why>", now {ended} for {found}. '
        'Without a finding, one line "None: <what was searched>"'
    ]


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


def a_reason_for_each_comment(task):
    """One sentence for all of them hides the bad ones, so each one needs its own."""
    by_rule = read(task.folder / "comments.md")
    reasons = [without_spaces(value) for value in values(read(task.folder / "stays.md"), "Stays")]
    found = comments.new_comments(task.start, task.commit)
    bare = [
        f"{place} ({words})"
        for place, words in found
        if place.rpartition(":")[0] not in by_rule and not any(is_reason(reason, words) for reason in reasons)
    ]
    return bare and [
        "for each new comment that stays, a line 'Stays: \"<its words>\": <the mistake of a reader without it>' "
        f"in {task.folder / 'stays.md'}, or remove it as {SKILLS / 'less-comments/SKILL.md'} says: "
        f"{short(bare, most=30)}"
    ]


def is_reason(reason, words):
    """The words of the comment, and three more at least."""
    _, _, after = reason.partition(without_spaces(words))
    return re.search(r"(\w+\W+){2}\w", after) is not None


def without_spaces(text):
    return " ".join(text.split())


def faults_caught(task):
    """The record of faults.py. Without one only if nothing changed that a test can run."""
    folder = task.folder / "faults"
    programs = [name for name in repo.changed(task.start, task.commit) if repo.is_program(name)]
    if not programs and values(read(task.folder / "faults.md"), "No faults"):
        return []
    needed = faults.needed(task.start, task.commit)
    if len(faults.patches(task.folder)) < needed:
        without = "" if programs else f'. For a change that no test can run, "No faults: <why>" in {folder}.md'
        return [f"{needed} or more faults in {folder}/<name>.patch{without}"]
    untouched = [name for name in programs if name not in faults.files_hit(task.folder)]
    if len(programs) - len(untouched) < min(needed, len(programs)):
        return [f"faults in more of the changed files, such as {short(untouched)}"]
    if faults.is_caught(task.folder, task.commit):
        return []
    script = shlex.quote(str(SCRIPTS / "faults.py"))
    return [f"each fault caught by: python3 {script} {task.folder.name} {task.commit} '<test command>'"]


def no_idle_tests(task):
    """Without an excuse, because an agent always finds one."""
    idle = faults.idle_tests(task.folder, task.start, task.commit)
    return idle and [
        f"the removal of new tests that failed under no fault, or one table with a test that failed: {short(idle)}"
    ]


def promises_on_the_page(text, _):
    return [] if values(text, "No promises") else promises.wrong_on_the_page(text)


def each_promise_failed_once(task):
    """A test that nobody saw fail proves nothing. The old code shows it, or a fault."""
    design = read(task.folder / "design.md")
    if values(design, "No promises") or values(read(task.folder / "faults.md"), "No faults"):
        return []
    seen = set()
    if repo.had_code(task.start):
        seen = promises.failed_on_the_old_code(task.folder, task.start, task.commit)
    if seen is None:
        script = shlex.quote(str(SCRIPTS / "promises.py"))
        return [f"the promises on the old code: python3 {script} {task.folder.name} {task.commit} '<test command>'"]
    names = promises.on_the_page(design)
    unseen = [name for name in names if name not in seen | promises.named_in(faults.logs(task.folder), names)]
    return unseen and [f"a fault that makes the test of each of these promises fail: {short(unseen, most=20)}"]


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


def compared_or_not(text, task):
    """The tests know only what somebody thought of. The old program knows the rest."""
    if not repo.had_code(task.start) or values(text, "Compared") or values(text, "Not compared"):
        return []
    return [
        'a line "Compared: <which configurations and requests, old against new>: <each difference, or none>", '
        'or "Not compared: <why>"'
    ]


def trial_of_a_later_change(task):
    """The check passes with the patch on the last commit. A patch that is empty or does not apply fails."""
    patch = task.folder / "trial.patch"
    if values(read(task.folder / "design.md"), "No twin"):
        return []
    if not patch.exists():
        return [
            f"{patch}, a later change of the design that was tried, "
            'or "No twin: <why nothing here comes in kinds>" in design.md'
        ]
    if not any(repo.is_code(name) and not repo.is_test(name) for name in trial_files(task)):
        return [f"a {patch} that changes the product"]
    design = read(task.folder / "design.md")
    forecast = "\n".join([text_under(design, "Later changes"), *values(design, "Also touched")])
    surprise = [name for name in trial_files(task) if not repo.is_test(name) and not names_file(forecast, name)]
    if surprise:
        return [
            f'a smaller trial, because "## Later changes" does not name {short(surprise)}. Give the rule one owner, '
            'or write "Also touched: <file>: <why it must know the new one, and what fails if it is forgotten>"'
        ]
    check = f"git apply {shlex.quote(str(patch))} && ({' && '.join(needed_checks(task))})"
    if check in proofs(task):
        return []
    return [
        f"the trial on the last commit: sh {shlex.quote(str(SCRIPTS / 'prove.sh'))} {task.commit} {shlex.quote(check)}"
    ]


def trial_files(task):
    return repo.names_in(task.folder / "trial.patch", task.folder.parent.parent)


# Steps and kinds.


def know(*evidence, rules=()):
    return Step(
        "know how it works",
        (
            in_note(
                "trace.md",
                headings("Path today", "Owner", "Run", "Who else uses it", "Forecast"),
                line("Safe because", "the one fact that this change depends on"),
                line("Proven", 'the command and its result, or "unproven: <why>"'),
                known_facts,
                *evidence,
            ),
        ),
        ("go/playbooks/trace.md", *rules),
    )


def clear(*more):
    return Step("settle what is unclear", (in_note("unclear.md", two_meanings, *more),), ("clarify/SKILL.md",))


PLANNED = Step(
    "make the plan",
    (in_note("project.md", headings(*PLAN), tasks_of_the_plan, the_approved_plan),),
    ("go/playbooks/project.md", "go/templates/project.md", "go/playbooks/levels.md"),
)
WORK = Step("finish each task of the plan", (each_task_is_ready,), ("go/playbooks/project.md",))
BUILD = Step(
    "build and prove",
    (new_commit, everything_committed, a_reason_for_each_edited_file, short_comments, proof_of_the_last_commit),
    ("go/playbooks/build.md", "go/templates/slice.md"),
)


def break_it(*evidence, rules=()):
    return Step("break it on purpose", evidence, ("go/playbooks/break.md", *rules))


REVIEW = Step(
    "clean and review",
    (
        in_note(
            "review.md",
            headings("Cleaning", "Request sentence by sentence", "Refused input", "Findings"),
            data_as_built,
            review_of_the_last_commit,
            each_finding_has_an_end,
        ),
        a_reason_for_each_comment,
    ),
    ("go/playbooks/opening-a-pr.md",),
)
TRIED = in_note("review.md", headings("Tried in the app"), tried_or_not, compared_or_not)
TEXT = Step(
    "write the text",
    (in_note("pr.md", some_text),),
    ("go/playbooks/opening-a-pr.md", "go/playbooks/pull-request.md"),
)


SHAPE = "give it a shape"


def shape(playbook):
    return Step(
        SHAPE,
        (
            in_note(
                "design.md",
                headings(*PAGE, "Later changes"),
                line("Check", "the one check command in backticks"),
                line("Lint", "the linter and its limit for complex functions, or why not"),
                line("Door", "one-way or two-way, and why"),
                line("Data", f"none, two-way or one-way, as {SKILLS / 'data-design/SKILL.md'} says"),
                promises_on_the_page,
                one_reason,
                structure_first,
                data_design,
                the_reason_for_a_new_project,
                rfc_of_one_way_doors,
                the_approved_page,
            ),
        ),
        (
            "go/playbooks/libraries.md",
            "architect/SKILL.md",
            "go/templates/task.md",
            "go/templates/promise.md",
            "go/playbooks/tests.md",
            f"go/playbooks/{playbook}",
            "go/playbooks/checks.md",
        ),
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
TASK_KINDS = tuple(kind for kind in KINDS if kind != "project")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("task", help="a short name, such as cancel-order")
    parser.add_argument("kind", nargs="?", choices=KINDS)
    args = parser.parse_args()
    if args.task == "proof" or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", args.task):
        parser.error("a task is a short name, such as cancel-order")
    try:
        task = open_task(Path(repo.output("sh", SCRIPTS / "notes.sh")) / args.task, args.kind)
    except ValueError as wrong:
        parser.error(str(wrong))

    return print_next_step(task)


def print_next_step(task):
    """The exit code: 1 for an open step, 0 for READY."""
    steps = KINDS[task.kind]
    for number, step in enumerate(steps, 1):
        missing = [item for evidence in step.evidence for item in evidence(task)]
        if missing:
            (task.folder / "ready").unlink(missing_ok=True)
            print(f"OPEN: {number} of {len(steps)}, {step.name}. Missing {'; '.join(missing)}")
            print_rules(step, task)
            return 1
    if task.kind == "project":
        print_finished_project(task)
        return 0
    write(task.folder / "ready", f"{task.commit}\n")
    print_ready(task)
    return 0


FOR_THE_USER = (
    ("design.md", "Approved", "Approved by the user"),
    ("design.md", "No promises", "Tell the user: no promise has a test"),
    ("design.md", "Runner inside", "Tell the user: the tests of the promises see private names"),
    ("design.md", "Promise test changed", "Tell the user: a test of a promise was changed"),
    ("faults.md", "No faults", "Tell the user: no test was tried with a fault"),
    ("review.md", "Not tried", "Tell the user: not tried in the app"),
    ("review.md", "Not compared", "Tell the user: old and new program were not compared"),
    ("review.md", "Refused", "Tell the user: a finding of the review stays"),
    ("design.md", "No data change", "Tell the user: files that look like a change of tables are none"),
    ("design.md", "No twin", "Tell the user: no later change was tried"),
    ("design.md", "Also touched", "Tell the user: a later change also needs an edit in"),
    ("design.md", "Together", "Tell the user: this task has more than one reason to change"),
    ("spread.md", "Together", "Tell the user: this has more than one reason to change, in one review"),
    ("../found.md", "Found", "Tell the user: a problem outside this task is open in found.md"),
)


def print_size_of_tests(task):
    before = repo.size_of_tests(task.start) if task.start else None
    after = repo.size_of_tests(task.commit)
    if after is not None:
        was = "" if before is None else f", before this task {before:.1f} times"
        print(f"Tests are {after:.1f} times the product code{was}. Above about 2, ask why")


def print_finished_project(task):
    plan = read(task.folder / "project.md")
    print(f"READY {task.folder.name}: {', '.join(f'{name} {state}' for name, _, state in states_of_the_tasks(task))}")
    for value in values(plan, "Dropped"):
        print(f"Tell the user: a task of the plan was dropped: {value}")
    print(f"Show the user the proof for each part of the plan:\n{text_under(plan, 'Done when')}")


def print_ready(task):
    print(f"READY {task.folder.name}: commit {task.commit}, proven with: {', '.join(needed_checks(task)) or 'nothing'}")
    for file, name, meaning in FOR_THE_USER:
        for value in values(read(task.folder / file), name):
            print(f"{meaning}: {value}")
    old = repo.old_tests_changed(task.start, task.commit) if task.start else []
    if old:
        print(f"Tell the user: tests that were there before changed: {short(old)}")
    print_size_of_tests(task)
    trial = task.folder / "trial.patch"
    if trial.exists():
        print(f"A later change was tried. It touched: {', '.join(trial_files(task))}")
    long = read(task.folder / "comments.md").strip()
    if long:
        print(f"Tell the user: long comments stay: {long}")
    kb = knowledge_base()
    if kb:
        print(f"If this task taught something about the system, offer it to the user for {kb}, with the kb skill")
    left = repo.uncommitted()
    if left:
        print(f"Not committed, and there before the task or from the user: {short(left)}")
    gone = [file for file in not_ours(task) if file not in left]
    if gone:
        print(f"Tell the user: these changes of theirs are committed or changed now: {short(gone)}")
    messages = read(SKILLS / "go/playbooks/messages.md")
    print(f"\nEnd with this report to the user:\n{text_under(messages, 'End report')}")


# The state of a task.


def open_task(folder, kind):
    """ValueError: the call or the state is wrong."""
    state, commit = folder / "kind", repo.last_commit()
    if not state.exists():
        if not kind:
            raise ValueError(f"this task is new, so name its kind: {', '.join(KINDS)}")
        if kind == "small" and not repo.has_code():
            raise ValueError(
                f"a project without code has no {kind} change: its first code gives the shape. Use feature"
            )
        folder.mkdir(exist_ok=True)
        write(folder / "not-ours", "".join(f"{file}\n" for file in repo.uncommitted()))
        return save(Task(folder, kind, commit, commit))

    found = re.fullmatch(rf"({'|'.join(KINDS)}) (none|[0-9a-f]{{40,64}})\s*", read(state))
    if not found:
        raise ValueError(f"{state} is broken. It holds one line: <kind> <commit where the task started, or none>")
    task = Task(folder, found[1], None if found[2] == "none" else found[2], commit)
    if kind in (None, task.kind):
        return task
    lost = names_of_steps(task.kind) - names_of_steps(kind)
    if lost:
        raise ValueError(
            f"this task is a {task.kind} and cannot become {kind}, because it would skip: {', '.join(lost)}"
        )
    return save(task._replace(kind=kind))


def names_of_steps(kind):
    return {step.name for step in KINDS[kind]}


def save(task):
    write(task.folder / "kind", f"{task.kind} {task.start or 'none'}\n")
    return task


def not_ours(task):
    """What was uncommitted before the task started, or what the user changed since."""
    return read(task.folder / "not-ours").splitlines()


def needed_checks(task):
    """The checks of the design. Without a design, the last one that passed."""
    checks = values(read(task.folder / "design.md"), "Check")
    return [command for check in checks for command in in_backticks(check)] or proofs(task)[-1:]


def proofs(task):
    """The check commands that passed on the last commit."""
    return read(task.folder.parent / "proof" / str(task.commit)).splitlines()


# Files and text.


def knowledge_base():
    """Its folder, or None. A wrong setting is an error, not a missing knowledge base."""
    found = subprocess.run(["sh", SCRIPTS / "kb.sh"], capture_output=True, encoding="utf-8", check=False)
    if found.returncode not in (0, 3):
        raise ValueError(found.stderr.strip())
    return found.stdout.strip() or None


def print_rules(step, task):
    again = f"python3 {shlex.quote(str(SCRIPTS / 'flow.py'))} {task.folder.name}"
    print(f"Do this step now as the rules below say, then run: {again}")
    for rule in step.rules:
        path = SKILLS / rule
        text = re.sub(r"\A---\n.*?\n---\n", "", path.read_text(encoding="utf-8"), flags=re.DOTALL)
        print(f"\n===== {path} (links start in {path.parent})\n")
        print(text.replace("<scripts>", str(SCRIPTS)))


def read(path):
    """A file that is not there is empty. A file that cannot be read is an error."""
    return path.read_text(encoding="utf-8") if path.exists() else ""


def write(path, text):
    """In one move, so that a crash leaves no half file."""
    new = path.with_name(f"{path.name}.new")
    new.write_text(text, encoding="utf-8")
    new.replace(path)


def short(files, most=5):
    more = f" and {len(files) - most} more" if len(files) > most else ""
    return ", ".join(files[:most]) + more


if __name__ == "__main__":
    try:
        code = main()
    except Exception as error:  # Python ends with 1, which would mean an open step.
        print(f"flow.py cannot read the state, so nothing is READY: {error}", file=sys.stderr)
        code = 2
    sys.exit(code)
