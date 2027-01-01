"""The state of a task: the files in its folder."""

from notes.markdown import in_backticks, values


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


def read(path):
    """A file that is not there is empty. A file that cannot be read is an error."""
    return path.read_text(encoding="utf-8") if path.exists() else ""


def write(path, text):
    """In one move, so that a crash leaves no half file."""
    new = path.with_name(f"{path.name}.new")
    new.write_text(text, encoding="utf-8")
    new.replace(path)
