#!/usr/bin/env python3
"""smells.py — Code smell detection for Python projects."""
import re, os, sys
from collections import defaultdict

project_root = os.environ.get('PROJECT_ROOT', os.getcwd())
ignore_magic = '--ignore-magic' in sys.argv


def rel(path):
    return os.path.relpath(path, project_root)


def scan_files():
    """Yield (filepath, lines) for all Python files."""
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


def finding_group(label, items, max_show=25):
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


# === Magic Numbers ===

def main():
    section("MAGIC NUMBERS & STRINGS")
    magic_numbers = []
    for path, lines in scan_files():
        for i, line in enumerate(lines):
            stripped = line.strip()
            if stripped.startswith('#') or '"""' in stripped or "'''" in stripped:
                continue
            if re.search(r'(==|!=|>=|<=|>|<|=)\s*(\d{2,})\b', stripped):
                if 'range(' in stripped or 'enumerate(' in stripped:
                    continue
                magic_numbers.append((f"{rel(path)}:{i+1}", stripped))
    
    finding_group("Magic numbers", [(loc, text) for loc, text in magic_numbers])
    
    # === Hardcoded Paths ===
    section("HARDCODED PATHS")
    hardcoded_paths = []
    for path, lines in scan_files():
        for i, line in enumerate(lines):
            stripped = line.strip()
            m = re.search(r'["\'](/[^"\']+|tmp/[^"\']+|\.venv/[^"\']+)["\']', stripped)
            if m and not stripped.startswith('#'):
                hardcoded_paths.append((f"{rel(path)}:{i+1}", f"'{m.group(1)}'"))
    
    finding_group("Hardcoded paths", [(loc, text) for loc, text in hardcoded_paths])
    
    # === Long Parameter Lists ===
    section("LONG PARAMETER LISTS (5+ params)")
    long_params = []
    for path, lines in scan_files():
        for i, line in enumerate(lines):
            m = re.match(r'\s*def\s+(\w+)\s*\(', line)
            if m:
                sig_lines = [line]
                j = i + 1
                while ')' not in sig_lines[-1] and j < len(lines):
                    sig_lines.append(lines[j])
                    j += 1
                full_sig = ' '.join(sig_lines)
                params_m = re.search(r'def\s+\w+\s*\((.*?)\)', full_sig, re.DOTALL)
                if params_m:
                    params_str = params_m.group(1).strip()
                    if params_str and params_str not in ('self', 'cls'):
                        params = [p.strip().split(':')[0].split('=')[0].strip()
                                  for p in params_str.split(',') if p.strip()]
                        params = [p for p in params if p and p not in ('self', 'cls')]
                        if len(params) >= 5:
                            long_params.append((f"{rel(path)}:{i+1}", f"{m.group(1)}(...) — {len(params)} params"))
    
    finding_group("Functions with 5+ parameters", [(loc, text) for loc, text in long_params])
    
    # === TODO/FIXME/HACK ===
    section("TODO / FIXME / HACK / XXX COMMENTS")
    todos = []
    for path, lines in scan_files():
        for i, line in enumerate(lines):
            m = re.search(r'#\s*(TODO|FIXME|HACK|XXX|TEMP|WORKAROUND)\b', line, re.IGNORECASE)
            if m:
                todos.append((f"{rel(path)}:{i+1}", line.strip()))
    
    finding_group("Deferred work markers", [(loc, text) for loc, text in todos])
    
    # === Mutable Default Arguments ===
    section("MUTABLE DEFAULT ARGUMENTS")
    mutable_defaults = []
    for path, lines in scan_files():
        for i, line in enumerate(lines):
            m = re.match(r'\s*def\s+\w+\s*\((.*?)\)\s*(?:->.*)?:', line, re.DOTALL)
            if m:
                sig = m.group(1)
                if re.search(r'=\s*(\[|\{|\w+\.set\()', sig):
                    mutable_defaults.append((f"{rel(path)}:{i+1}", line.strip()))
    
    finding_group("Mutable default arguments", [(loc, text) for loc, text in mutable_defaults])
    
    # === Exception Swallowing ===
    section("EXCEPTION SWALLOWING")
    except_issues = []
    for path, lines in scan_files():
        i = 0
        while i < len(lines):
            stripped = lines[i].strip()
            if stripped == 'except:':
                except_issues.append((f"{rel(path)}:{i+1}", f"[Bare except] {stripped}"))
            m = re.match(r'\s*except\s+Exception\b', lines[i])
            if m:
                indent = len(lines[i]) - len(lines[i].lstrip())
                j = i + 1
                has_action = False
                while j < min(i+5, len(lines)):
                    next_line = lines[j]
                    next_indent = len(next_line) - len(next_line.lstrip())
                    if next_indent <= indent and next_line.strip():
                        break
                    if next_line.strip() and not next_line.strip().startswith('#'):
                        if 'raise' in next_line or 'logger' in next_line or 'print' in next_line:
                            has_action = True
                    j += 1
                if not has_action:
                    except_issues.append((f"{rel(path)}:{i+1}", f"[except Exception (no raise/log/print)] {stripped}"))
            i += 1
    
    finding_group("Exception handling issues", [(loc, text) for loc, text in except_issues])
    
    # === Unused Imports ===
    section("UNUSED IMPORTS")
    unused_imports = []
    for path, lines in scan_files():
        content = ''.join(lines)
        for i, line in enumerate(lines):
            m = re.match(r'^\s*from\s+\S+\s+import\s+(.+)', line)
            if m:
                imports = [x.strip().split(' as ')[0].strip() for x in m.group(1).split(',')]
                for imp in imports:
                    usage_count = content.count(imp) - 1
                    if usage_count == 0:
                        unused_imports.append((f"{rel(path)}:{i+1}", f"from ... import {imp}"))
    
    finding_group("Potentially unused imports", [(loc, text) for loc, text in unused_imports])
    
    # === Circular Imports ===
    section("CIRCULAR IMPORTS")
    imports_graph = defaultdict(set)
    for path, lines in scan_files():
        module = path.replace(project_root + '/', '').replace('/', '.').replace('.py', '')
        content = ''.join(lines)
        for line in content.splitlines():
            m = re.match(r'^\s*from\s+(\S+)\s+import', line)
            if m:
                imports_graph[module].add(m.group(1))
    
    
    def has_cycle(graph, start, path=None):
        if path is None:
            path = []
        if start in path:
            cycle_start = path.index(start)
            return path[cycle_start:] + [start]
        if start in graph:
            for neighbor in graph[start]:
                result = has_cycle(graph, neighbor, path + [start])
                if result:
                    return result
        return None
    
    
    cycles = set()
    for module in imports_graph:
        cycle = has_cycle(imports_graph, module)
        if cycle and len(cycle) > 1:
            cycles.add(' -> '.join(cycle))
    
    finding_group("Circular imports", list(cycles))
    

if __name__ == '__main__':
    main()
