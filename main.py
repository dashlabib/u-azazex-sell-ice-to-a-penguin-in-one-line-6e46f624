#!/usr/bin/env python3
"""Sell Ice to a Penguin in One Line.

Writes a single 181-character pitch line to /output/entry.txt
(or a path given with --out), with no trailing newline.
Standard library only.
"""

import argparse
import sys
import unicodedata
from pathlib import Path

LINE = (
    "Your ice is free, friend \u2014 but this cube aged ten thousand years "
    "in a glacier, was hand-chipped by a walrus sommelier, and it makes "
    "your drink taste like a first-class ticket south."
)

DEFAULT_OUT = "/output/entry.txt"


def _is_single_line(text):
    return "\n" not in text and "\r" not in text


def _has_no_control_chars(text):
    return not any(unicodedata.category(ch).startswith("C") for ch in text)


def _has_clean_spacing(text):
    return text == text.strip() and "  " not in text and bool(text.strip())


def validate(text):
    """Return True only if text is a valid single-line entry."""
    if not isinstance(text, str):
        return False
    if not 1 <= len(text) <= 199:
        return False
    return (_is_single_line(text)
            and _has_no_control_chars(text)
            and _has_clean_spacing(text))


def write_entry(path=DEFAULT_OUT, text=LINE):
    """Validate and write the entry with no trailing newline."""
    if not validate(text):
        raise ValueError("entry failed validation")
    out = Path(path)
    if out.parent and str(out.parent):
        out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(text.encode("utf-8"))
    return out


def run_self_test():
    """Write the entry twice, compare bytes, and run negative cases."""
    import hashlib
    import tempfile

    # The exact line must be valid.
    assert validate(LINE), "LINE failed validation"
    print(f"PASS: line valid ({len(LINE)} chars, "
          f"{len(LINE.encode('utf-8'))} bytes)")

    # Write twice to a temp dir; bytes must be identical and valid.
    with tempfile.TemporaryDirectory() as tmp:
        first = Path(tmp) / "first.txt"
        second = Path(tmp) / "second.txt"
        write_entry(first)
        write_entry(second)
        b1 = first.read_bytes()
        b2 = second.read_bytes()
        assert b1 == b2, "two writes differ"
        assert b1 == LINE.encode("utf-8"), "bytes differ from LINE"
        assert not b1.endswith(b"\n"), "output has trailing newline"
        assert validate(b1.decode("utf-8")), "written output failed validation"
        print("PASS: two writes byte-identical")
        print(f"PASS: output sha256 "
              f"{hashlib.sha256(b1).hexdigest()}")
        print("PASS: output validates, no trailing newline")

    # Negative cases: validate() must reject every one of these.
    negatives = {
        "too long": "x" * 200,
        "two lines": "first line\nsecond line",
        "blank": "   ",
        "trailing space": LINE + " ",
        "double space": "Your  ice",
        "control character": "Your ice\x01 is free",
    }
    for name, bad in negatives.items():
        assert not validate(bad), f"validate() accepted: {name}"
        print(f"PASS: rejected {name}")
    print("PASS: self-test complete")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Write the penguin ice pitch.")
    parser.add_argument("--out", default=DEFAULT_OUT,
                        help="output path (default: /output/entry.txt)")
    parser.add_argument("--self-test", action="store_true",
                        help="run built-in self tests")
    parser.add_argument("--verify-only", action="store_true",
                        help="validate the line without writing it")
    args = parser.parse_args(argv)

    if args.self_test:
        return run_self_test()

    if not validate(LINE):
        print("FAIL: entry line failed validation", file=sys.stderr)
        return 1

    if args.verify_only:
        print(f"PASS: line valid ({len(LINE)} chars, "
              f"{len(LINE.encode('utf-8'))} bytes)")
        return 0

    write_entry(args.out)
    print(f"Wrote {len(LINE)} chars to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
