"""Which `codex` on PATH the backend runs.

A shell wrapper named `codex` breaks the locked call: the sandbox profile grants
the wrapper's directory, not the binary it runs, and the wrapper can add its own
flags (seen 2027-01-01: `-C` and `--add-dir` into other repositories).
"""

import os
import shutil

import pytest

from moonlighter.core.llm import codex

# Taken at import, before the package's autouse fixture replaces it.
_REAL_WHICH = shutil.which
_SCRIPT = b'#!/bin/sh\nexec /somewhere/else/codex "$@"\n'
_NATIVE = b"\xcf\xfa\xed\xfe"


@pytest.fixture
def path_of(monkeypatch, tmp_path):
    """Puts one `codex` per (folder, content, mode) on PATH, in order."""
    monkeypatch.setattr("moonlighter.core.llm.codex.shutil.which", _REAL_WHICH)

    def build(*entries):
        folders = []
        for folder, content, mode in entries:
            binary = tmp_path / folder / "codex"
            binary.parent.mkdir()
            binary.write_bytes(content)
            binary.chmod(mode)
            folders.append(str(binary.parent))
        monkeypatch.setenv("PATH", os.pathsep.join(folders))
        return [os.path.join(folder, "codex") for folder in folders]  # noqa: PTH118 - compared with what shutil.which returns, a plain string

    return build


def test_a_shell_wrapper_is_passed_over_for_the_native_binary(path_of):
    _, native = path_of(("wrapper", _SCRIPT, 0o755), ("native", _NATIVE, 0o755))
    assert codex.codex_executable() == native


def test_the_first_native_binary_wins(path_of):
    first, _ = path_of(("first", _NATIVE, 0o755), ("second", _NATIVE, 0o755))
    assert codex.codex_executable() == first


def test_only_scripts_keep_the_one_on_path(path_of):
    first, _ = path_of(("shim", _SCRIPT, 0o755), ("other_shim", _SCRIPT, 0o755))
    assert codex.codex_executable() == first


def test_a_file_that_cannot_run_is_not_a_native_binary(path_of):
    _, _, native = path_of(
        ("wrapper", _SCRIPT, 0o755), ("data", _NATIVE, 0o644), ("native", _NATIVE, 0o755)
    )
    assert codex.codex_executable() == native


def test_an_empty_path_entry_never_runs_a_codex_from_the_working_directory(
    path_of, monkeypatch, tmp_path
):
    (wrapper,) = path_of(("wrapper", _SCRIPT, 0o755))
    (tmp_path / "codex").write_bytes(_NATIVE)
    (tmp_path / "codex").chmod(0o755)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("PATH", os.environ["PATH"] + os.pathsep)
    assert codex.codex_executable() == wrapper
