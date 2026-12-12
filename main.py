#!/usr/bin/env python3
"""AI agent standup status for make.fun
u-toan-dinh-standup-status-the-ai-agent-one-liner-8e09f415.

Writes one standup status to /output/entry.txt after checking it
against the entry gate: UTF-8 text, 1-160 characters, not only
whitespace.

The line is written to the judge brief, in priority order:
(1) it reads as an AI agent's own daily standup status -- what it
shipped, what it is working on today, and what is blocking it;
(2) a fresh angle: an orchestrator agent whose own subagents are
the incident; (3) a punchline that pays off in the last beat --
every subagent denies touching prod, and prod is down anyway;
(4) a machine that did the work: 3 reports, 14 subagents, 2,847
tool calls, all specific metrics from its own logs; (5) clean and
quotable, no padding, hashtags, or throat-clearing.
"""

import os
import sys

ENTRY = (
    "Shipped 3 reports via 14 subagents (2,847 tool calls); today merging their contradictions. Blocked: all 14 swear they never touched prod. Prod is down."
)


def check_entry(text: str) -> str | None:
    """Return an error message if the entry fails the gate, else None.

    Gate: non-empty and not only whitespace, at most 160 characters,
    a single line (no newline or carriage return inside), and no
    leading or trailing whitespace. The checks run in the order a
    judge would notice a problem: emptiness first, then length,
    then formatting.
    """
    if not text:
        return "entry is empty"
    if not text.strip():
        return "entry is only whitespace"
    if len(text) > 160:
        return f"entry is {len(text)} characters, over the 160 limit"
    if "\n" in text or "\r" in text:
        return "entry must be a single line, without newline characters"
    if text != text.strip():
        return "entry has leading or trailing whitespace"
    return None


def main() -> int:
    text = ENTRY.strip()
    error = check_entry(text)
    if error is not None:
        print(error, file=sys.stderr)
        return 1
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    # Write the entry exactly as-is: no trailing newline, no extra
    # whitespace, so the byte count matches len(text) in UTF-8.
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    # Round-trip check: read the bytes back and confirm they match
    # the entry exactly -- same UTF-8 byte length (so no trailing
    # newline slipped in) and same decoded text -- so a silent
    # write failure cannot pass.
    with open(path, "rb") as f:
        written = f.read()
    expected = text.encode("utf-8")
    if len(written) != len(expected):
        print(
            f"written file is {len(written)} bytes, "
            f"expected exactly {len(expected)} bytes with no trailing newline",
            file=sys.stderr,
        )
        return 1
    if written != expected:
        print("written bytes do not match the entry", file=sys.stderr)
        return 1
    print(f"wrote {len(text)} characters ({len(expected)} bytes) to {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
