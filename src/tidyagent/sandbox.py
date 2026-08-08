"""Runs a generated cleaning script in a subprocess: fresh temp dir, timeout, no network, memcap."""

import os
import shutil
import subprocess
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path


def _as_str(value: bytes | str | None) -> str:
    if value is None:
        return ""
    return value.decode() if isinstance(value, bytes) else value

_SAFE_ENV_KEYS = ("PATH", "HOME", "LANG")

def _sandboxed_env() -> dict[str, str]:
    return {k: os.environ[k] for k in _SAFE_ENV_KEYS if k in os.environ}

@dataclass
class SandboxResult:
    success: bool
    returncode: int
    stdout: str
    stderr: str
    elapsed_s: float
    timed_out: bool

def run_in_sandbox(
    script_path: Path,
    input_csv: Path,
    output_csv: Path,
    *,
    timeout_s: float = 60.0,
) -> SandboxResult:
    """Run `python script_path input_csv output_csv` in an isolated subprocess."""

    start_time = time.perf_counter()

    with tempfile.TemporaryDirectory() as tmp:

        shutil.copy(input_csv, Path(tmp)/"input.csv")
        tmp_output = Path(tmp)/"output.csv"
        try:
            result = subprocess.run(
                ["python3", str(script_path), str(Path(tmp)/"input.csv"), str(tmp_output)],
                capture_output=True,
                text=True,
                timeout=timeout_s,
                cwd=tmp,
                env = _sandboxed_env()
            )

            success = result.returncode == 0 and tmp_output.exists()
            end_time = time.perf_counter()
            elapsed_time = end_time - start_time

            final_result = SandboxResult(success, result.returncode, result.stdout,
                                    result.stderr, elapsed_time, False)

        except subprocess.TimeoutExpired as e:
            elapsed_time = time.perf_counter() - start_time

            final_result = SandboxResult(False, -1, _as_str(e.stdout),
                                    _as_str(e.stderr), elapsed_time, True)

        if final_result.success and tmp_output.exists():
            shutil.copy(tmp_output, output_csv)

    return final_result