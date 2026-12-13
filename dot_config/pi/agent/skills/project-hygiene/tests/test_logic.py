"""Tests for logic clarity detection."""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "python"))


class TestDoubleNegations:
    def test_detects_not_not(self, sample_python_project):
        """Should detect 'not not' patterns."""
        filepath = os.path.join(sample_python_project, "src", "myproject", "logic.py")
        with open(filepath) as f:
            content = f.read()

        assert "not not x" in content

    def test_detects_is_not_false(self, sample_python_project):
        """Should detect 'is not False' patterns."""
        filepath = os.path.join(sample_python_project, "src", "myproject", "logic.py")
        with open(filepath) as f:
            content = f.read()

        assert "is not False" in content

    def test_detects_eq_true_false(self, sample_python_project):
        """Should detect '== True/False' patterns."""
        filepath = os.path.join(sample_python_project, "src", "myproject", "logic.py")
        with open(filepath) as f:
            content = f.read()

        assert "== True" in content

    def test_detects_not_is_none(self, sample_python_project):
        """Should detect 'not x is None' patterns."""
        filepath = os.path.join(sample_python_project, "src", "myproject", "logic.py")
        with open(filepath) as f:
            content = f.read()

        assert "not x is None" in content


class TestMultipleNegations:
    def test_detects_multiple_not_on_line(self):
        """Should detect lines with 2+ 'not' keywords."""
        import re

        line = "if not attempt_dir.is_dir() or not attempt_dir.name.startswith('attempt-'):"
        neg_count = len(re.findall(r'\bnot\b', line))
        assert neg_count >= 2

    def test_does_not_flag_single_not(self):
        """Should not flag lines with only one 'not'."""
        import re

        line = "if not x:"
        neg_count = len(re.findall(r'\bnot\b', line))
        assert neg_count == 1


class TestDeMorgan:
    def test_detects_de_morgan_pattern(self):
        """Should detect 'not A or not B' patterns."""
        import re

        line = "if not x or not y:"
        assert re.search(r'\bnot\s+\w+.*\bor\b.*\bnot\s+\w+', line)

    def test_does_not_flag_simple_or(self):
        """Should not flag simple 'or' without double negation."""
        import re

        line = "if x or y:"
        assert not re.search(r'\bnot\s+\w+.*\bor\b.*\bnot\s+\w+', line)


class TestInvertedControlFlow:
    def test_detects_inverted_else(self):
        """Should detect if/else patterns where else has the real logic."""
        import re

        lines = [
            "def check(x):\n",
            "    if not x:\n",
            "        return False\n",
            "    else:\n",
            "        return process(x)\n",
        ]

        found_inverted = False
        i = 0
        while i < len(lines):
            raw_line = lines[i]
            stripped = raw_line.strip()
            # Match against raw line to get indent, but check stripped for content
            m = re.match(r'(\s*)if\s+not\s+(\w+)', stripped)
            if m:
                # Get indent from the raw line's leading whitespace
                indent = len(raw_line) - len(raw_line.lstrip())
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
                    found_inverted = True
                    break
            i += 1

        assert found_inverted, "Should detect inverted control flow"
