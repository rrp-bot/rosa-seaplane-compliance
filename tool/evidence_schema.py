"""Compose and validate the shared evidence contract with one check's schema."""
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMMON_SCHEMA = ROOT / "schemas/evidence/common.cue"


def compose(schema: Path, destination: Path) -> Path:
    """Write a self-contained CUE schema from the common contract and check payload."""
    destination = Path(destination)
    destination.write_text(COMMON_SCHEMA.read_text() + "\n" + Path(schema).read_text())
    return destination


def vet(schema: Path, evidence: Path, *, check: bool = False, timeout: int = 60):
    """Validate evidence against both the common contract and its check-specific shape."""
    with tempfile.TemporaryDirectory(prefix="rsc-evidence-schema-") as scratch:
        combined = compose(schema, Path(scratch) / "schema.cue")
        return subprocess.run(
            ["cue", "vet", "-c", combined, evidence],
            capture_output=not check,
            text=True,
            timeout=timeout,
            check=check,
            cwd=ROOT,
        )
