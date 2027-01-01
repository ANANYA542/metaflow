from types import SimpleNamespace

import pytest

from metaflow.cli_components import dump_cmd
from metaflow.exception import CommandException


@pytest.mark.parametrize("to_file", [False, True])
def test_dump_missing_task(monkeypatch, tmp_path, to_file):
    monkeypatch.setattr(
        dump_cmd,
        "TaskDataStoreSet",
        lambda *args, **kwargs: SimpleNamespace(get_with_pathspec=lambda _: None),
    )
    out = tmp_path / "out.pkl"
    with pytest.raises(CommandException, match="No task found for \\*1/start/99\\*"):
        dump_cmd.dump.callback.__wrapped__(
            SimpleNamespace(flow_datastore=None, is_quiet=True),
            "1/start/99",
            include="",
            file=str(out) if to_file else None,
        )
    assert not out.exists()
