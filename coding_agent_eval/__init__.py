"""coding-agent-eval-demo: synthetic tasks with deterministic patch verification."""
from .report import HARNESS_NAME, VERSION

__all__ = ["HARNESS_NAME", "VERSION", "main"]
__version__ = VERSION


def main(argv=None):
    from .cli import main as cli_main

    return cli_main(argv)
