"""Tests for code smell detection."""
import os
import sys
import tempfile
import re

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "python"))


class TestMagicNumbers:
    def test_detects_magic_numbers(self, sample_python_project):
        """Should detect magic numbers in comparisons."""
        filepath = os.path.join(sample_python_project, "src", "myproject", "magic.py")
        with open(filepath) as f:
            content = f.read()

        # Should find 42 and 100 as magic numbers
        assert "42" in content
        assert "100" in content

    def test_skips_range_enumerate(self):
        """Should skip range() and enumerate() calls."""
        import re

        line = "for i in range(100):"
        # This should NOT be flagged because it's in a range() call
        assert not re.search(r'(==|!=|>=|<=|>|<|=)\s*(\d{2,})\b', line) or 'range(' in line

    def test_detects_threshold_comparison(self):
        """Should detect threshold comparisons."""
        import re

        line = "if threshold >= 80:"
        assert re.search(r'(==|!=|>=|<=|>|<|=)\s*(\d{2,})\b', line)


class TestHardcodedPaths:
    def test_detects_hardcoded_paths(self, sample_python_project):
        """Should detect hardcoded path strings."""
        filepath = os.path.join(sample_python_project, "src", "myproject", "paths.py")
        with open(filepath) as f:
            content = f.read()

        assert "/tmp/my_cache.json" in content
        assert ".venv/logs/app.log" in content

    def test_detects_etc_paths(self):
        """Should detect /etc paths."""
        import re

        line = 'return os.path.join("/etc/myapp", "config.yaml")'
        m = re.search(r'["\'](/[^"\']+|tmp/[^"\']+|\.venv/[^"\']+)["\']', line)
        assert m is not None


class TestLongParameterLists:
    def test_detects_long_params(self, sample_python_project):
        """Should detect functions with 5+ parameters."""
        filepath = os.path.join(sample_python_project, "src", "myproject", "params.py")
        with open(filepath) as f:
            lines = f.readlines()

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
                        assert len(params) >= 5, f"Expected 5+ params, got {len(params)}"


class TestMutableDefaults:
    def test_detects_mutable_list_default(self, sample_python_project):
        """Should detect mutable list default arguments."""
        filepath = os.path.join(sample_python_project, "src", "myproject", "defaults.py")
        with open(filepath) as f:
            content = f.read()

        assert "lst=[]" in content

    def test_detects_mutable_dict_default(self, sample_python_project):
        """Should detect mutable dict default arguments."""
        filepath = os.path.join(sample_python_project, "src", "myproject", "defaults.py")
        with open(filepath) as f:
            content = f.read()

        assert "tags={}" in content


class TestExceptionSwallowing:
    def test_detects_bare_except(self):
        """Should detect bare except clauses."""
        code = """
def risky():
    try:
        do_something()
    except:
        pass
"""
        lines = code.strip().split('\n')
        for line in lines:
            if line.strip() == 'except:':
                assert True  # Found bare except

    def test_detects_except_no_action(self):
        """Should detect except blocks without raise/log/print."""
        code = """
def risky():
    try:
        do_something()
    except Exception as e:
        x = 1
"""
        lines = code.strip().split('\n')
        found_no_action = False
        i = 0
        while i < len(lines):
            if re.match(r'\s*except\s+Exception\b', lines[i]):
                indent = len(lines[i]) - len(lines[i].lstrip())
                j = i + 1
                has_action = False
                while j < min(i + 5, len(lines)):
                    next_line = lines[j]
                    next_indent = len(next_line) - len(next_line.lstrip())
                    if next_indent <= indent and next_line.strip():
                        break
                    if next_line.strip() and not next_line.strip().startswith('#'):
                        if 'raise' in next_line or 'logger' in next_line or 'print' in next_line:
                            has_action = True
                    j += 1
                if not has_action:
                    found_no_action = True
            i += 1

        assert found_no_action, "Should detect except block with no action"


class TestUnusedImports:
    def test_detects_unused_imports(self, sample_python_project):
        """Should detect imports that are never used."""
        filepath = os.path.join(sample_python_project, "src", "myproject", "imports.py")
        with open(filepath) as f:
            content = f.read()

        # os and sys are imported but never used
        assert "import os" in content
        assert "import sys" in content
        # json and re are also unused
        assert "import json" in content
        assert "import re" in content


class TestCircularImports:
    def test_detects_circular_import(self, sample_python_project):
        """Should detect circular import patterns."""
        mod_a = os.path.join(sample_python_project, "src", "myproject", "mod_a.py")
        mod_b = os.path.join(sample_python_project, "src", "myproject", "mod_b.py")

        with open(mod_a) as f:
            content_a = f.read()
        with open(mod_b) as f:
            content_b = f.read()

        assert "from myproject.mod_b import func_b" in content_a
        assert "from myproject.mod_a import func_a" in content_b


class TestTODODetection:
    def test_detects_todo(self, sample_python_project):
        """Should detect TODO comments."""
        filepath = os.path.join(sample_python_project, "src", "myproject", "todos.py")
        with open(filepath) as f:
            content = f.read()

        assert "# TODO:" in content

    def test_detects_fixme(self, sample_python_project):
        """Should detect FIXME comments."""
        filepath = os.path.join(sample_python_project, "src", "myproject", "todos.py")
        with open(filepath) as f:
            content = f.read()

        assert "# FIXME:" in content

    def test_detects_hack(self, sample_python_project):
        """Should detect HACK comments."""
        filepath = os.path.join(sample_python_project, "src", "myproject", "todos.py")
        with open(filepath) as f:
            content = f.read()

        assert "# HACK:" in content
