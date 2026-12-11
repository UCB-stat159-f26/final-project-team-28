"""Project paths, resolved relative to the repository root.

Import these instead of hard-coding relative paths, so notebooks work no matter which directory they are run from.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "figures"
