"""Open the SignalTrial desktop workspace in a local browser."""
import argparse
import webbrowser
from pathlib import Path

from signaltrial import AssessmentError
from .server import Server


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, default=Path.home() / ".signaltrial",
                        help="Private local workspace root outside the repository")
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    try:
        if args.directory.as_posix().startswith("//") or args.directory.is_symlink():
            raise AssessmentError("invalid_workspace")
        with Server(args.directory) as server:
            print("SignalTrial | local workspace. Keep this terminal open. Press Ctrl+C to exit.")
            print("Private launch link (do not share):", server.url, flush=True)
            if not args.no_browser:
                webbrowser.open(server.url)
            server.serve_forever()
    except KeyboardInterrupt:
        pass
    except (OSError, AssessmentError) as exc:
        if isinstance(exc, AssessmentError) and exc.code == "restore_first":
            raise SystemExit("Backup detected. Restore to a new folder with workspace_ui.maintenance first.") from None
        raise SystemExit("Cannot start. Check the private workspace and local port access.") from None


if __name__ == "__main__":
    main()
