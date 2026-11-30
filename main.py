"""Solana one-liner entry.

Writes a single original line of copy pitching Solana to someone who has
never used the network, then verifies the written file byte for byte.

Standard library only.
"""

import os
import stat
import tempfile

# The line: one original sentence, plain words, no coin or price pitch.
# Concrete Solana strengths, in everyday terms: sub-second settlement,
# thousands of transactions a second, fees of a fraction of a cent.
LINE = (
    "On Solana, a payment lands before your coffee cools "
    "\u2014 thousands of them a second, for less than a cent."
)

MAX_LENGTH = 200


def validate(line):
    """Check the line meets the competition's rules."""
    if not line:
        raise ValueError("line must not be empty")
    stripped = line.strip()
    if stripped != line:
        raise ValueError("line must not have leading or trailing whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("line must be a single line")
    if any(ord(ch) < 32 for ch in line):
        raise ValueError("line must not contain control characters")
    if not 1 <= len(line) <= MAX_LENGTH:
        raise ValueError("line must be 1-200 characters")
    if "Solana" not in line:
        raise ValueError("line must name Solana, the network it pitches")
    line.encode("utf-8")  # raises if not valid UTF-8-encodable
    return line


def main():
    line = validate(LINE)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output/entry.txt")
    # MAKEFUN_OUTPUT_DIR may point at a directory or at the file itself.
    if out_dir.endswith(".txt"):
        target = out_dir
        directory = os.path.dirname(target) or "."
    else:
        directory = out_dir
        target = os.path.join(directory, "entry.txt")
    os.makedirs(directory, exist_ok=True)

    data = line.encode("utf-8")
    # Atomic write: temp file in the same directory, then rename.
    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".entry-")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, target)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    os.chmod(target, 0o644)

    # Read back and verify byte-for-byte, no trailing newline, mode 0644.
    with open(target, "rb") as handle:
        written = handle.read()
    if written != data:
        raise RuntimeError("written file does not match the line byte for byte")
    if written.endswith(b"\n"):
        raise RuntimeError("written file must not end with a newline")
    mode = stat.S_IMODE(os.stat(target).st_mode)
    if mode != 0o644:
        raise RuntimeError("written file mode is %o, expected 0644" % mode)

    print("Wrote %d characters to %s" % (len(line), target))
    print(line)


if __name__ == "__main__":
    main()
