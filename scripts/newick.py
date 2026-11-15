"""Minimal Newick parser (topology only)."""

from __future__ import annotations


def parse_newick(text: str) -> list:
    """Parse a Newick string into nested lists; leaves are label strings. Internal labels are dropped."""
    pos = 0

    def node():
        nonlocal pos
        if text[pos] == "(":
            pos += 1
            kids = [node()]
            while text[pos] == ",":
                pos += 1
                kids.append(node())
            pos += 1  # ')'
            while pos < len(text) and text[pos] not in ",);":
                pos += 1
            return kids[0] if len(kids) == 1 else kids
        start = pos
        while text[pos] not in ",);":
            pos += 1
        return text[start:pos]

    return node()
