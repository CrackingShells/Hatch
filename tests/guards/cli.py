"""Running the CLI in process, for the guards."""


def run_cli(monkeypatch, main, *argv):
    """Run the CLI entry point `main` on `hatch *argv`; return its exit code."""
    monkeypatch.setattr("sys.argv", ["hatch", *argv])
    try:
        code = main()
    except SystemExit as stop:
        code = stop.code
    return code or 0
