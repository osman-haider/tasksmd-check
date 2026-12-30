#!/usr/bin/env python3
"""Check a TASKS.md file against the conformance rules of taskade/tasks.md 1.0.

Usage: python tasksmd_check.py [TASKS.md ...]     exit code 1 if a rule is broken
"""
import re
import sys

SECTIONS = ["Destination", "Open decisions", "Out of scope", "Requirements", "Done", "Knowledge"]
STATES_LINE = ("States: OPEN | BUILT(!evidence) DEFAULTED(@the default you chose) "
               "DECLARED(@what only the user can supply)")
STAMP = r"\d{4}-\d{2}-\d{2} \d{2}:\d{2} UTC"
ANY_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}")
CLAUSE = re.compile(r": (OPEN|BUILT|DEFAULTED|DECLARED)\b(.*)$")
STEP_COUNT = re.compile(r"\b(finished|completed|did)\s+\d+\s+(of|/)\s*\d+\s+\w*(task|step)", re.I)
SECRET = re.compile(r"(sk-[A-Za-z0-9_-]{20,}|ghp_[A-Za-z0-9]{36}|AKIA[0-9A-Z]{16}"
                    r"|(password|api[_ -]?key|token)\s*[:=]\s*[^\s<>]{8,})", re.I)


def split_sections(lines):
    """Return [(name, heading line number, heading text, [(number, line)])]."""
    found = []
    for number, line in enumerate(lines, 1):
        heading = re.match(r"^(?:#{1,3}\s+|- )(.+?)\s*$", line)
        title = heading.group(1) if heading else ""
        base = re.sub(r"\s*\[\d+/\d+\]$", "", title)
        if base in SECTIONS + ["Archive"]:
            found.append((base, number, title, []))
        elif found:
            found[-1][3].append((number, line))
    return found


def check(text):
    problems = []
    lines = text.splitlines()
    sections = split_sections(lines)

    order = [name for name, *_ in sections if name in SECTIONS]
    if order != sorted(order, key=SECTIONS.index) or len(order) != len(set(order)):
        problems.append((1, "sections are repeated or out of order"))

    for name, number, title, body in sections:
        if name == "Requirements":
            problems += check_requirements(number, title, body)
        elif name == "Done":
            problems += check_done(body)
        elif name == "Knowledge":
            seen = set()
            for n, line in body:
                fact = line.strip().lower()
                if fact.startswith("- ") and fact in seen:
                    problems.append((n, "duplicate Knowledge bullet"))
                seen.add(fact)

    for n, line in enumerate(lines, 1):
        if line.lstrip().startswith("- ") and SECRET.search(line):
            problems.append((n, "looks like a credential value"))
    return sorted(problems)


def check_requirements(number, title, body):
    problems = []
    bullets = [(n, l.strip()) for n, l in body if l.strip()]
    if not bullets or bullets[0][1].lstrip("- ") != STATES_LINE:
        problems.append((number, "Requirements must start with the exact States: line"))
    closed = total = 0
    for n, line in bullets:
        if not line.startswith("- ") or "States:" in line:
            continue
        total += 1
        match = CLAUSE.search(line)
        if not match:
            problems.append((n, "clause has no state"))
            continue
        state, rest = match.groups()
        if state == "OPEN":
            continue
        closed += 1
        if not re.search(rf" - closed {STAMP}$", rest):
            problems.append((n, f"{state} clause has no closed stamp"))
        detail = re.sub(rf"\s*- closed {STAMP}$", "", rest).strip(" -")
        if state == "BUILT" and not detail:
            problems.append((n, "BUILT clause names no evidence"))
    cookie = re.search(r"\[(\d+)/(\d+)\]$", title)
    if not cookie:
        problems.append((number, "Requirements heading has no [n/N] count"))
    elif (int(cookie[1]), int(cookie[2])) != (closed, total):
        problems.append((number, f"count says [{cookie[1]}/{cookie[2]}], bullets say [{closed}/{total}]"))
    return problems


def check_done(body):
    problems = []
    previous = None
    for n, line in body:
        if ANY_DATE.match(line):
            stamp = re.match(rf"^({STAMP}) - \S", line)
            if not stamp:
                problems.append((n, "entry stamp is not 'YYYY-MM-DD HH:mm UTC - title'"))
                continue
            if previous and stamp[1] > previous:
                problems.append((n, "entries must be newest first"))
            previous = stamp[1]
        if STEP_COUNT.search(line):
            problems.append((n, "bare step count"))
    return problems


def main(paths):
    failed = False
    for path in paths or ["TASKS.md"]:
        with open(path, encoding="utf-8-sig") as f:
            problems = check(f.read())
        for number, message in problems:
            print(f"{path}:{number}: {message}")
        print(f"{path}: {'OK' if not problems else str(len(problems)) + ' problem(s)'}")
        failed = failed or bool(problems)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
