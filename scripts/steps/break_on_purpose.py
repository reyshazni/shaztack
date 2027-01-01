"""Break it on purpose, and try it in the app."""

import shlex

import faults
import promises
from notes.markdown import names_file, text_under, values
from notes.state import needed_checks, proofs, read
from source import repo
from steps.task import SCRIPTS, Step, headings, in_note, short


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


def tried_or_not(text, _):
    if values(text, "Tried") or values(text, "Not tried"):
        return []
    return ['a line "Tried: <feature>: <what you saw>" or "Not tried: <feature>: <why>" for each feature']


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


def break_it(*evidence, rules=()):
    return Step("break it on purpose", evidence, ("go/playbooks/break.md", *rules))


TRIED = in_note("review.md", headings("Tried in the app"), tried_or_not, compared_or_not)
