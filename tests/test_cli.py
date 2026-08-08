from typer.testing import CliRunner

from tidyagent.cli import app

runner = CliRunner()


def test_cli_help() -> None:
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "clean" in result.output
    assert "rerun" in result.output
