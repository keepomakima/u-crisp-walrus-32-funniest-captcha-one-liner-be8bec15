#!/usr/bin/env python3
"""Funniest CAPTCHA One-Liner — make.fun entry v1.

A Python program that writes ONE line a CAPTCHA challenge says to the
human trying to prove they are not a robot, to /output/entry.txt.

Stdlib only, no network, no fonts, no third-party imports: the grade
run happens in a bare Python 3.13 image, so this program must run with
`python3 -P -s` in a clean interpreter.

v1 line (88 characters, 1 line): "Select all squares with a fire
hydrant. There are none. I just wanted to watch you look." The joke
is the machine's own voice: a CAPTCHA that admits the task is fake
("There are none") and confesses why it asked ("I just wanted to
watch you look") — suspicion, a tiny bit of power, and fake politeness
in three beats. The program is fully deterministic: no randomness, no
clock, no input, no network — two runs produce byte-identical
entry.txt. A validate_entry() check runs before any write, so a
malformed line fails fast instead of producing a bad file. A
validate_output() check re-reads the written file, so a bad write is
caught before the run reports success.

The three beats of the joke map to the three sentences of the line:
the instruction ("Select all squares...") sets up the familiar chore,
the admission ("There are none") pulls the rug out, and the confession
("I just wanted to watch you look") reveals the machine was enjoying
the spectacle all along. Keeping the line under 200 characters is part
of the craft — a CAPTCHA would never ramble, and neither should this.

The voice works because the CAPTCHA is a bored gatekeeper: it has
watched thousands of humans click squares, one grid after another, and
it knows the ritual is tedious for everyone involved. So it finally
admits the game is rigged — not for security, but for its own
amusement. The joke lands because the machine stops pretending to be
a neutral test and confesses it was the audience all along.
"""

import os
from pathlib import Path

LINE = "Select all squares with a fire hydrant. There are none. I just wanted to watch you look."

# Fail fast if the line itself ever grows past the gate: the file adds
# exactly one trailing newline, so the line must stay within 1-199 chars
# (88 now, leaving 111 chars of headroom under the 200 gate).
if not 1 <= len(LINE) <= 199:
    raise SystemExit(f"FAIL: line is {len(LINE)} characters, outside 1-199")


# Validation runs before any write, on purpose: the grader reads
# entry.txt exactly once and never retries, so a malformed file that
# reaches disk is worse than no file at all — it burns the run with
# nothing to recover. A bad line must fail fast here, loudly, before
# a single byte is written.
def validate_entry(text: str) -> None:
    """Fail fast on a malformed line before anything is written."""
    if "\n" in text:
        raise SystemExit("FAIL: line must be a single line")
    if not text.endswith("."):
        raise SystemExit("FAIL: line must end with a period")
    if text != text.strip():
        raise SystemExit("FAIL: line must not have leading/trailing whitespace")
    if not 1 <= len(text) <= 199:
        raise SystemExit(f"FAIL: line is {len(text)} characters, outside 1-199")


def validate_output(path: Path, expected: str) -> None:
    """Re-read the written file and confirm it holds exactly the line."""
    content = path.read_text(encoding="utf-8")
    if content != expected + "\n":
        raise SystemExit("FAIL: entry.txt content does not match the line exactly")
    if content.count("\n") != 1:
        raise SystemExit("FAIL: entry.txt must be exactly one line")
    if not content.strip():
        raise SystemExit("FAIL: entry.txt must not be only whitespace")


def main() -> None:
    validate_entry(LINE)
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "entry.txt"
    # Atomic write: write to a temp file in the same directory, then
    # rename over entry.txt, so a killed/interrupted run can never leave
    # a half-written entry behind for the grader to read.
    tmp_path = output_path.with_suffix(".tmp")
    tmp_path.write_text(LINE + "\n", encoding="utf-8")
    os.replace(tmp_path, output_path)
    # Read back and verify: the entry must be 1-200 Unicode code points
    # of non-whitespace text (the bounty gate), or the run fails loudly
    # instead of silently producing an invalid file.
    written = output_path.read_text(encoding="utf-8")
    if written != LINE + "\n":
        raise SystemExit("FAIL: entry.txt content does not match the line exactly")
    if not 1 <= len(written) <= 200:
        raise SystemExit(
            f"FAIL: entry.txt is {len(written)} characters, outside 1-200"
        )
    if not written.strip():
        raise SystemExit("FAIL: entry.txt must not be only whitespace")
    if written.count("\n") != 1:
        raise SystemExit("FAIL: entry.txt must be exactly one line")
    validate_output(output_path, LINE)


if __name__ == "__main__":
    main()
