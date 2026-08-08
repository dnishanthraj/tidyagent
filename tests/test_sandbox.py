from pathlib import Path

import pytest

from tidyagent.sandbox import run_in_sandbox


def _write_script(tmp_path: Path, code: str) -> Path:
    script = tmp_path / "script.py"
    script.write_text(code)
    return script


def test_successful_run(tmp_path: Path) -> None:

    # Arrange
    script = _write_script(tmp_path, "import shutil, sys\nshutil.copy(sys.argv[1], sys.argv[2])\n")
    input_csv = tmp_path / "input.csv"
    input_csv.write_text("a,b\n1,2\n")
    output_csv = tmp_path / "output.csv"

    # Act
    result = run_in_sandbox(script, input_csv, output_csv)

    # Assert
    assert result.success is True
    assert result.timed_out is False
    assert output_csv.exists()
    assert output_csv.read_text() == input_csv.read_text()


def test_nonzero_exit(tmp_path: Path) -> None:
    # script that sys.exit(1)s, assert success is False and returncode == 1
    script = _write_script(tmp_path, "import sys\nsys.exit(1)")
    input_csv = tmp_path / "input.csv"
    input_csv.write_text("a,b\n1,2\n")
    output_csv = tmp_path / "output.csv"

    result = run_in_sandbox(script, input_csv, output_csv)
    assert result.success is False
    assert result.returncode == 1

def test_missing_output_file(tmp_path: Path) -> None:
    # script exits 0 but never writes output -> success should still be False
    script = _write_script(tmp_path, "import sys\nprint('did nothing')")
    input_csv = tmp_path / "input.csv"
    input_csv.write_text("a,b\n1,2\n")
    output_csv = tmp_path / "output.csv"

    result = run_in_sandbox(script, input_csv, output_csv)
    assert result.success is False
    assert result.returncode == 0
    assert not output_csv.exists()

def test_timeout(tmp_path: Path) -> None:
    # script that sleeps longer than a short timeout_s, assert timed_out is True
    script = _write_script(tmp_path, "import time\ntime.sleep(10)")
    input_csv = tmp_path / "input.csv"
    input_csv.write_text("a,b\n1,2\n")
    output_csv = tmp_path / "output.csv"

    result = run_in_sandbox(script, input_csv, output_csv, timeout_s=5)
    assert result.success is False
    assert result.timed_out is True
    assert not output_csv.exists()

def test_env_is_stripped(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # a var not in _SAFE_ENV_KEYS set here must not reach the sandboxed script

    monkeypatch.setenv("TIDYAGENT_TEST_SECRET", "leaked")
    script = _write_script(
        tmp_path,
        "import os, sys\nsys.exit(0 if 'TIDYAGENT_TEST_SECRET' not in os.environ else 1)",
    )
    input_csv = tmp_path / "input.csv"
    input_csv.write_text("a,b\n1,2\n")
    output_csv = tmp_path / "output.csv"

    result = run_in_sandbox(script, input_csv, output_csv, timeout_s=5)
    assert result.returncode == 0
    assert not output_csv.exists()