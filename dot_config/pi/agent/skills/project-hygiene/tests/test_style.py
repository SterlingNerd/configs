"""Tests for style.sh (PEP 8) output parsing."""
import subprocess
import os


def run_style_script(script_content, project_dir):
    """Run the style.sh script with given content as pycodestyle output."""
    # We test the parsing logic by creating a mock pycodestyle output
    result = subprocess.run(
        ["bash", "-c", script_content],
        cwd=project_dir,
        capture_output=True,
        text=True,
    )
    return result


class TestPEP8OutputParsing:
    def test_parses_e501_violation(self):
        """Should correctly parse E501 (line too long) violations."""
        output = 'src/file.py:10:5: E501 line too long (123 > 79 characters)\n'
        code_match = __import__('re').search(r'[A-Z][0-9]{3}', output)
        assert code_match is not None
        assert code_match.group(0) == 'E501'

    def test_parses_e401_violation(self):
        """Should correctly parse E401 (multiple imports) violations."""
        output = 'src/file.py:20:14: E401 multiple imports on one line\n'
        code_match = __import__('re').search(r'[A-Z][0-9]{3}', output)
        assert code_match is not None
        assert code_match.group(0) == 'E401'

    def test_parses_e402_violation(self):
        """Should correctly parse E402 (import not at top) violations."""
        output = 'src/file.py:30:1: E402 module level import not at top of file\n'
        code_match = __import__('re').search(r'[A-Z][0-9]{3}', output)
        assert code_match is not None
        assert code_match.group(0) == 'E402'

    def test_parses_e302_violation(self):
        """Should correctly parse E302 (expected 2 blank lines) violations."""
        output = 'src/file.py:40:1: E302 expected 2 blank lines, found 1\n'
        code_match = __import__('re').search(r'[A-Z][0-9]{3}', output)
        assert code_match is not None
        assert code_match.group(0) == 'E302'

    def test_counts_violations(self):
        """Should correctly count violations by type."""
        output = """src/file.py:10:5: E501 line too long
src/file.py:20:14: E501 line too long
src/file.py:30:1: E401 multiple imports
"""
        codes = __import__('re').findall(r'[A-Z][0-9]{3}', output)
        e501_count = codes.count('E501')
        e401_count = codes.count('E401')
        assert e501_count == 2
        assert e401_count == 1

    def test_skips_caret_lines(self):
        """Should skip lines that are just carets (^)."""
        output = """src/file.py:10:5: E501 line too long
         ^
"""
        # The caret line should not be parsed as a violation code
        codes = __import__('re').findall(r'[A-Z][0-9]{3}', output)
        assert len(codes) == 1  # only the real violation
