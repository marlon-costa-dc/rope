"""Descriptions of pending content changes."""

import pytest

from rope.base.change import ChangeContents
from rope.base.project import Project


@pytest.mark.parametrize("separator", ["\x0c", "\x1c", "\u2028"])
def test_description_splits_lines_only_at_newlines(tmp_path, separator):
    project = Project(str(tmp_path), save_objectdb=False, save_history=False)
    try:
        resource = project.root.create_file("subject.py")
        resource.write("")
        line = f"# note{separator}raise SystemExit\n"
        description = ChangeContents(resource, line).get_description()
        assert description.split("\n")[3:] == [f"+{line[:-1]}", ""]
    finally:
        project.close()
