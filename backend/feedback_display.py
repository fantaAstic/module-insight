"""Conservative display projection of legacy, precomputed research/demo outputs.

The raw seed/CSV and notebook are intentionally unchanged. Never interpret the
stored time-trend sentences as verified measurements. The limited display
projection extracts only the non-temporal topic field; original summaries
are returned separately for explicitly labelled historical display.
"""
import re

DEMO_MODULES = frozenset({
    'Advanced Data Structures', 'Mobile App Development with Flutter',
    'Cloud Computing Fundamentals', 'Database Administration with PostgreSQL',
    'Full-Stack Web Development with React', 'Software Testing and Quality Assurance',
    'Game Development with Unity', 'Computer Networks and Security',
    'Data Structures and Algorithms in Java', 'Ethical Hacking and Penetration Testing',
    'Mobile Robots', 'Quantum Information Theory', 'Advanced Data Analysis with R',
    'Microservices Architecture', 'Advanced Algorithms Design and Analysis',
})

def module_summary(raw, name):
    if name in DEMO_MODULES:
        return None
    # The topic is computed over all module reviews; the sentiment/emotion in
    # this same template are taken only from the most recent month.
    match = re.match(r'Most reviews are .*? and about (.*?) with most students feeling .*?\.',
                     ' '.join((raw or '').split()), flags=re.I)
    return f'Most discussed topic: {match.group(1)}' if match else None

# The Gemini recommendations were generated from prompts containing assumed
# or random time trends. Remove identifiable trend-related passages, not
# the entire stored advice. The remainder is illustrative AI advice, not
# independently checked findings.
TREND = re.compile(
    r'\b(?:time[- ]trend|temporal|trend analysis|(?:positive|negative|upward|downward|stable|increasing|declining) (?:time )?trends?|'
    r'(?:upward|downward) trajector\w*|post[- ]midterm|(?:after|around|following) (?:the )?midterm|midterm (?:effect|shift|momentum|boost)|'
    r'(?:feedback|sentiment|reviews|negativity|engagement)\s+(?:has |have |had |was |were |consistently |remained )*'
    r'(?:increas\w*|decreas\w*|declin\w*|improv\w*|stagn\w*|fluctuat\w*|stable|unchanged)|'
    r'(?:increase|decrease|decline|improvement|shift) in (?:positive |negative )?(?:feedback|sentiment|reviews)|'
    r'(?:feedback|sentiment) (?:increase|decrease|decline|improvement|shift)|'
    r'(?:trend|trajectory) (?:in|of) (?:positive |negative )?(?:feedback|sentiment)|'
    r'consecutive months?|over (?:the existence of|time)|throughout the semester)\b', re.I)
HEADING = re.compile(r'^\s*(?:#{1,6}\s+|(?:\d+|[A-Z]|[IVX]+)[.)]\s+)?\*\*[^*]+\*\*\s*$')
LIST = re.compile(r'^\s*(?:[-*+]\s+|\d+[.)]\s+)')

def educator_advice(raw):
    if not raw:
        return raw
    kept = []
    skip_indent = None
    skip_section = False
    for line in raw.splitlines():
        stripped = line.strip()
        if not stripped:
            if not skip_section:
                kept.append('')
            continue
        indent = len(line) - len(line.lstrip())
        heading = bool(HEADING.fullmatch(line))
        if skip_section:
            if heading and not TREND.search(line):
                skip_section = False
            elif indent == 0 and re.match(r'^\d+[.)]\s+\*\*', line) and not TREND.search(line):
                skip_section = False
            else:
                continue
        if skip_indent is not None:
            if indent > skip_indent or (not LIST.match(line) and not heading):
                continue
            skip_indent = None
        if TREND.search(line):
            if heading and indent == 0:
                skip_section = True
            elif LIST.match(line):
                skip_indent = indent
            continue
        kept.append(line)
    return '\n'.join(kept).strip()
