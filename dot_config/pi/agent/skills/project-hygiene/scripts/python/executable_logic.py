#!/usr/bin/env python3
"""logic.py — Detect double negatives, confusing logic, and inverted control flow."""
import re, os

project_root = os.environ.get('PROJECT_ROOT', os.getcwd())


def rel(path):
    return os.path.relpath(path, project_root)


def scan_files():
    for root, dirs, files in os.walk(project_root):
        if any(x in root for x in ['venv', '.venv', 'node_modules', '.git', '__pycache__']):
            continue
        for f in files:
            if not f.endswith('.py'):
                continue
            path = os.path.join(root, f)
            with open(path) as fh:
                yield path, fh.readlines()


def section(title):
    print(f"\n{'=' * 70}")
    print(title)
    print('=' * 70)


def finding_group(label, items, max_show=10):
    if not items:
        return
    print(f"\n{label} ({len(items)} instance(s))")
    print('─' * 70)
    for item in items[:max_show]:
        if isinstance(item, tuple):
            loc, text = item
            print(f"  {loc}  {text}")
        else:
            print(f"  {item}")


# === Double Negations ===

def main():
    section("DOUBLE NEGATIONS & CONFUSING LOGIC")
    
    issues = []
    for path, lines in scan_files():
        for i, line in enumerate(lines):
            stripped = line.strip()
            if stripped.startswith('#') or '"""' in stripped or "'''" in stripped:
                continue
    
            if re.search(r'\bnot\s+not\b', stripped):
                issues.append((f"{rel(path)}:{i+1}", "Double negation (not not)", stripped))
            if re.search(r'\bis\s+not\s+False\b', stripped):
                issues.append((f"{rel(path)}:{i+1}", '"is not False" → use "is True"', stripped))
            if re.search(r'\b==\s*(True|False)\b', stripped):
                issues.append((f"{rel(path)}:{i+1}", '"== True/False" → use "is True/False"', stripped))
            if re.search(r'\bnot\s+\w+\s+is\s+None\b', stripped):
                issues.append((f"{rel(path)}:{i+1}", '"not x is None" → use "x is not None"', stripped))
    
            neg_count = len(re.findall(r'\bnot\b', stripped))
            if neg_count >= 2 and len(stripped) > 20:
                issues.append((f"{rel(path)}:{i+1}", "Multiple negations on one line", stripped))
    
    finding_group("Double negation / confusing logic", [(loc, text) for loc, _, text in issues])
    
    # === Subtle Patterns ===
    section("SUBTLE CONFUSING PATTERNS")
    
    subtle = []
    for path, lines in scan_files():
        for i, line in enumerate(lines):
            stripped = line.strip()
            if stripped.startswith('#') or '"""' in stripped or "'''" in stripped:
                continue
    
            and_count = len(re.findall(r'\band\b', stripped))
            or_count = len(re.findall(r'\bor\b', stripped))
            if and_count + or_count >= 3:
                subtle.append((f"{rel(path)}:{i+1}", "Complex boolean (3+ conditions)", stripped))
    
            if re.search(r'\bnot\s+\w+.*\bor\b.*\bnot\s+\w+', stripped):
                subtle.append((f"{rel(path)}:{i+1}", "De Morgan candidate (not A or not B)", stripped))
    
            if re.search(r'\bif\s+not\b.*\belse\b', stripped):
                subtle.append((f"{rel(path)}:{i+1}", "Ternary with negated condition", stripped))
    
    finding_group("Complex booleans / De Morgan / ternary negation", [(loc, text) for loc, _, text in subtle])
    
    # === Inverted Control Flow ===
    section("INVERTED CONTROL FLOW")
    
    inverted = []
    for path, lines in scan_files():
        i = 0
        while i < len(lines):
            stripped = lines[i].strip()
            m = re.match(r'(\s*)if\s+not\s+(\w+)', stripped)
            if m:
                indent = len(m.group(1))
                j = i + 1
                while j < len(lines):
                    next_line = lines[j]
                    next_stripped = next_line.strip()
                    if not next_stripped or next_stripped.startswith('#'):
                        j += 1
                        continue
                    next_indent = len(next_line) - len(next_line.lstrip())
                    if next_indent <= indent:
                        break
                    j += 1
    
                if j < len(lines) and lines[j].strip().startswith('else:'):
                    inverted.append((f"{rel(path)}:{i+1}", f"if not ... → else: {lines[j].strip()}"))
            i += 1
    
    finding_group("Guard clauses with inverted else", inverted)
    

if __name__ == '__main__':
    main()
