"""Annotate a narrow set of explicit negations in synthetic English notes."""

import re

NEGATION_PREFIX = re.compile(r"\b(denies|denied|no)\s+$", re.IGNORECASE)

POSTPOSED_ABSENCE = re.compile(
    r"[^\S\r\n]+((?:is|was)[^\S\r\n]+absent)"
    r"(?:[^\S\r\n]+on[^\S\r\n]+examination)?"
    r"(?=[^\S\r\n]*(?:[.;]|$))",
    re.IGNORECASE,
)

NO_NON_FINDING_SUFFIX = re.compile(
    r"(?:[^\S\r\n]+(?:measurements?|readings?|documentation|records)\b"
    r"|[-‐‑–—]free[^\S\r\n]+(?:intervals?|periods?)\b)",
    re.IGNORECASE,
)


AND_SEPARATOR = re.compile(r"[^\S\r\n]+and[^\S\r\n]+", re.IGNORECASE)
COORDINATION_END = re.compile(
    r"(?:[^\S\r\n]+(?:today|now))?[^\S\r\n]*(?:[.;]|$)",
    re.IGNORECASE,
)


def annotate_mentions(text: str, terms: list[str]) -> list[dict[str, str]]:
    occurrences = []
    for term in terms:
        pattern = re.compile(rf"(?<!\w){re.escape(term)}(?!\w)", re.IGNORECASE)
        for match in pattern.finditer(text):
            cue = NEGATION_PREFIX.search(text, 0, match.start())
            if (
                cue
                and cue.group(1).lower() == "no"
                and NO_NON_FINDING_SUFFIX.match(text, match.end())
            ):
                cue = None
            if cue is None:
                cue = POSTPOSED_ABSENCE.match(text, match.end())
            cue_text = " ".join(cue.group(1).lower().split()) if cue else ""
            occurrences.append((term, match.start(), match.end(), cue_text))

    direct_negations = sorted(
        (item for item in occurrences if item[3]),
        key=lambda item: (item[2] - item[1], item[1], item[0]),
    )
    mentions = []
    for term, start, end, cue_text in occurrences:
        inherited_from = ""
        if not cue_text:
            for parent_term, parent_start, parent_end, parent_cue in direct_negations:
                contains = parent_start <= start and end <= parent_end
                nested = contains and (parent_start, parent_end) != (start, end)
                coordinated = (
                    parent_cue in {"denies", "denied"}
                    and parent_end < start
                    and AND_SEPARATOR.fullmatch(text, parent_end, start)
                    and COORDINATION_END.match(text, end)
                )
                if nested or coordinated:
                    cue_text = parent_cue
                    inherited_from = parent_term
                    break
        mentions.append({
            "term": term,
            "negation_status": "explicitly_negated" if cue_text else "not_classified",
            "negation_cue": cue_text,
            "negation_inherited_from": inherited_from,
        })
    return mentions
