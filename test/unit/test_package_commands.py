import io
import os
import shlex
import subprocess
import tarfile

import pytest

from metaflow.metaflow_environment import MetaflowEnvironment


@pytest.fixture
def run_bootstrap(tmp_path, monkeypatch):
    """Run the generated bootstrap commands in tmp_path/workdir and return the result."""
    workdir = tmp_path / "workdir"
    workdir.mkdir()

    package = tmp_path / "package.tgz"
    with tarfile.open(package, "w:gz") as tar:
        info = tarfile.TarInfo("flow.py")
        tar.addfile(info, io.BytesIO(b""))

    # flush_mflogs calls `python`, which is irrelevant here
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    fake_python = bin_dir / "python"
    fake_python.write_text("#!/bin/sh\nexit 0\n")
    fake_python.chmod(0o755)

    monkeypatch.setattr(
        MetaflowEnvironment,
        "_get_download_code_package_cmd",
        lambda self, url, datastore_type: "cp %s job.tar" % package,
    )

    def _run():
        cmds = MetaflowEnvironment(None).get_package_commands("s3://bucket/key", "s3")
        script = " && ".join(cmds + ["ls flow.py", "pwd -P"])
        return subprocess.run(
            shlex.split('bash -c "%s"' % script),
            cwd=workdir,
            env={
                "PATH": os.pathsep.join([str(bin_dir), os.environ["PATH"]]),
                "METAFLOW_SKIP_INSTALL_DEPENDENCIES": "1",
                "MFLOG_STDOUT": str(tmp_path / "mflog_stdout"),
            },
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
            timeout=30,
        )

    return workdir, _run


def _task_dir(result):
    return result.stdout.strip().splitlines()[-1]


def test_package_is_extracted_to_metaflow_dir(run_bootstrap):
    workdir, run = run_bootstrap
    result = run()
    assert result.returncode == 0, result.stderr
    assert _task_dir(result) == os.path.realpath(str(workdir / "metaflow"))


@pytest.mark.parametrize("kind", ["directory", "file"])
def test_existing_metaflow_entry_in_workdir(run_bootstrap, kind):
    # https://github.com/Netflix/metaflow/issues/1672
    workdir, run = run_bootstrap
    existing = workdir / "metaflow"
    if kind == "directory":
        existing.mkdir()
        user_file = existing / "user.txt"
    else:
        user_file = existing
    user_file.write_text("mine")

    result = run()

    assert result.returncode == 0, result.stderr
    assert _task_dir(result) != os.path.realpath(str(existing))
    assert user_file.read_text() == "mine"
    if kind == "directory":
        assert os.listdir(str(existing)) == ["user.txt"]
