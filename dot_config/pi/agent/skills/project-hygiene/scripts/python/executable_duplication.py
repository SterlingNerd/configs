#!/usr/bin/env python3
"""duplication.py — Detect duplicated code patterns in Python projects."""
import re, os, sys
from difflib import SequenceMatcher
from collections import defaultdict

project_root = os.environ.get('PROJECT_ROOT', os.getcwd())


def rel(path):
    return os.path.relpath(path, project_root)


def normalize(text):
    lines = []
    for line in text.splitlines():
        line = re.sub(r'#.*$', '', line)
        line = line.strip()
        if line:
            lines.append(line)
    return '\n'.join(lines)


def extract_blocks(filepath, min_lines=8):
    with open(filepath) as f:
        content = f.read()

    pattern = r'^(\s*)(class|def)\s+(\w+)'
    matches = list(re.finditer(pattern, content, re.MULTILINE))

    blocks = []
    for i, m in enumerate(matches):
        start = m.start()
        if i + 1 < len(matches):
            end = matches[i + 1].start()
        else:
            end = len(content)

        block_text = content[start:end]
        if block_text.count('\n') >= min_lines:
            blocks.append({
                'file': rel(filepath),
                'name': m.group(3),
                'line': content[:start].count('\n') + 1,
                'text': normalize(block_text),
                'raw': block_text,
            })

    return blocks


def scan_files():
    """Yield filepaths for all Python files."""
    for root, dirs, files in os.walk(project_root):
        if any(x in root for x in ['venv', '.venv', 'node_modules', '.git', '__pycache__']):
            continue
        for f in files:
            if f.endswith('.py'):
                yield os.path.join(root, f)


def find_duplicates(min_sim=None):
    """Find duplicated code blocks. Returns (all_blocks, duplicates)."""
    if min_sim is None:
        min_sim = float(sys.argv[1]) if len(sys.argv) > 1 else 0.75

    all_blocks = []
    for path in scan_files():
        all_blocks.extend(extract_blocks(path))

    duplicates = []
    for i in range(len(all_blocks)):
        for j in range(i + 1, len(all_blocks)):
            a, b = all_blocks[i], all_blocks[j]
            if a['file'] == b['file']:
                continue

            ratio = SequenceMatcher(None, a['text'], b['text']).ratio()
            min_len = min(len(a['text']), len(b['text']))
            common = ratio * min_len

            if ratio > min_sim and common > 30:
                duplicates.append({
                    'a': a, 'b': b, 'ratio': ratio, 'common_chars': common,
                })

    duplicates.sort(key=lambda x: x['ratio'], reverse=True)
    return all_blocks, duplicates


def main():
    all_blocks, duplicates = find_duplicates()

    print(f"Analyzed {len(all_blocks)} function/class blocks")

    if not duplicates:
        print("\nNo significant duplication found.")
    else:
        seen = set()
        for d in duplicates:
            key = (d['a']['name'], d['b']['name'])
            if key in seen:
                continue
            seen.add(key)

            a, b = d['a'], d['b']
            print(f"\nSimilarity: {d['ratio']:.0%} | {d['common_chars']:.0f} common chars")
            print(f"  {a['file']}:{a['line']}  {a['name']}() → {b['file']}:{b['line']}  {b['name']}()")

    # Also check for repeated patterns
    print("\n" + "─" * 70)
    print("Repeated patterns (structural duplication)")
    print("─" * 70)

    subprocess_counts = defaultdict(int)
    timeout_counts = defaultdict(int)
    for path in scan_files():
        with open(path) as f:
            content = f.read()
            subprocess_counts[rel(path)] += content.count('subprocess.run')
            timeout_counts[rel(path)] += content.count('subprocess.TimeoutExpired')

    if any(v > 3 for v in subprocess_counts.values()):
        print("\nsubprocess.run calls per file:")
        for f, count in sorted(subprocess_counts.items(), key=lambda x: -x[1]):
            if count > 3:
                print(f"  {f} — {count} subprocess.run calls")

    if any(v > 3 for v in timeout_counts.values()):
        print("\nsubprocess.TimeoutExpired handlers per file:")
        for f, count in sorted(timeout_counts.items(), key=lambda x: -x[1]):
            if count > 3:
                print(f"  {f} — {count} timeout handlers (likely boilerplate)")


if __name__ == '__main__':
    main()
