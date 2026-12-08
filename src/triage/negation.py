"""Annotate a narrow set of explicit negations in synthetic English notes."""

import re

NEGATION_PREFIX = re.compile(r"\b(denies|denied|no)\s+$", re.IGNORECASE)


def annotate_mentions(text: str, terms: list[str]) -> list[dict[str, str]]:
    mentions = []
    for term in terms:
        pattern = re.compile(rf"(?<!\w){re.escape(term)}(?!\w)", re.IGNORECASE)
        for match in pattern.finditer(text):
            cue = NEGATION_PREFIX.search(text, 0, match.start())
            mentions.append({
                "term": term,
                "negation_status": "explicitly_negated" if cue else "not_classified",
                "negation_cue": cue.group(1).lower() if cue else "",
            })
    return mentions
