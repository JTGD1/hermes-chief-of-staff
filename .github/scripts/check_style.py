#!/usr/bin/env python3
"""Style checks for the guide's prose.

Rationale: this repo argues that a control you have only read is not a control.
The house style rules deserve the same treatment as the links.

ERRORS (exit 1):
  - em dashes in prose. House style is a hyphen with spaces. Title separators
    inside [link text], headings, verbatim quotes and code blocks are exempt.

WARNINGS (reported, exit 0):
  - "not X, it's Y" reversals above 1 per 1,000 words
  - bolded paragraph lead-ins above 35% of paragraphs
  - sentences opening with a bare "This is / That means / It can" in docs/,
    which are the ambiguous-referent problem Google's technical writing guide
    is about. A reader following a command needs the noun, not the pronoun.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LINK = re.compile(r'\[[^\]]*\]')
DEMONSTRATIVE = re.compile(
    r'(?:^|[.!?]\s+)(This|That|These|Those|It)\s+'
    r'(is|are|was|were|will|can|should|means|makes|gives|does|has|have)\b'
)
# The engagement-shaped reversal specifically: "not X, it's Y" / "not X - it is Y".
# Deliberately narrow. A definitional "A broad capability is not a restriction" is
# good prose, and a checker that flags good prose gets switched off, which is the
# failure this repo spends a chapter on.
NEGATION = re.compile(
    r"\b(?:not just|isn't just|is not just|not merely|not about)\b[^.?!]{0,90}?"
    r"(?:,|\s-|—)\s*(?:it|that|this)(?:'s|\s+is|\s+was)\b"
    r"|\b[Nn]ot\b[^.?!]{0,70}?(?:,|\s-|—)\s*(?:it|that|this)(?:'s|\s+is)\s+"
    r"(?:the|a|an)\b[^.?!]{0,40}?\b(?:that|which|instead)\b"
)


def scan_lines(text):
    """Yield (lineno, line, in_fence) for every line."""
    fence = False
    for i, line in enumerate(text.split('\n'), 1):
        if line.strip().startswith('```'):
            fence = not fence
            continue
        yield i, line, fence


def prose_only(text):
    """Body prose: no code, tables, headings, quotes or list markers."""
    text = re.sub(r'```.*?```', '', text, flags=re.S)
    keep = []
    for line in text.split('\n'):
        s = line.strip()
        if s.startswith(('#', '|', '>')) or re.match(r'^([-*]|\d+\.)\s', s):
            continue
        keep.append(line)
    out = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', '\n'.join(keep))
    return re.sub(r'\s+', ' ', re.sub(r'[*_`]', '', out)).strip()


def main():
    errors, warnings = [], []
    files = sorted(
        list(ROOT.glob('*.md'))
        + list(ROOT.glob('docs/*.md'))
        + list(ROOT.glob('prompts/*.md'))
        + list(ROOT.glob('skeletons/*.md'))
    )

    for path in files:
        rel = path.relative_to(ROOT)
        text = path.read_text(encoding='utf-8')

        # ERROR: em dashes in prose
        for lineno, line, in_fence in scan_lines(text):
            s = line.strip()
            if in_fence or s.startswith(('#', '>', '!')):
                continue
            if '—' in LINK.sub('', line):
                errors.append(f'{rel}:{lineno}: em dash in prose - use " - "')

        body = prose_only(text)
        words = len(body.split()) or 1

        neg = len(NEGATION.findall(body))
        if neg / words * 1000 > 1.0:
            warnings.append(
                f'{rel}: {neg} negation reversals '
                f'({neg / words * 1000:.1f}/1k words, target <1.0)'
            )

        if rel.name == 'README.md' and rel.parent == Path('.'):
            paras = [
                p.strip() for p in re.sub(r'```.*?```', '', text, flags=re.S).split('\n\n')
                if p.strip() and not p.strip().startswith(('#', '|', '>', '-'))
            ]
            bold = [p for p in paras if re.match(r'^\*\*[^*]{8,}?\*\*', p)]
            if paras and len(bold) / len(paras) > 0.35:
                warnings.append(
                    f'{rel}: {len(bold)}/{len(paras)} paragraphs open with a '
                    f'bolded lead-in ({len(bold) / len(paras) * 100:.0f}%, target <35%)'
                )

        if str(rel).startswith('docs/'):
            n = len(DEMONSTRATIVE.findall(body))
            if n / words * 1000 > 4.0:
                warnings.append(
                    f'{rel}: {n} sentences open with a bare This/That/It '
                    f'({n / words * 1000:.1f}/1k words, target <4.0) - name the noun'
                )

    for w in warnings:
        print(f'WARN:  {w}')
    for e in errors:
        print(f'ERROR: {e}')

    print(f'\n{len(errors)} style error(s), {len(warnings)} warning(s)')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
