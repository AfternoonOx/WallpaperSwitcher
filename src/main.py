import sys
from pathlib import Path

if getattr(sys, 'frozen', False):
    base_path = Path(sys.executable).parent
else:
    base_path = Path(__file__).parent.parent

sys.path.insert(0, str(Path(__file__).parent))

from coordinator import ApplicationCoordinator


def main() -> None:
    start_hidden = '--hidden' in sys.argv
    coordinator = ApplicationCoordinator(base_path, start_hidden=start_hidden)
    coordinator.run()


if __name__ == "__main__":
    main()
