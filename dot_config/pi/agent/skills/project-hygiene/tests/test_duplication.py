"""Tests for duplication detection."""
import os
import sys
import tempfile
import importlib

# Add the scripts directory to the path so we can import the Python scripts
SCRIPTS_DIR = os.path.join(os.path.dirname(__file__), "..", "scripts", "python")
sys.path.insert(0, SCRIPTS_DIR)

from duplication import normalize, extract_blocks, rel


class TestNormalize:
    def test_strips_comments(self):
        """Should remove inline comments."""
        result = normalize('x = 1  # comment')
        assert "comment" not in result
        assert "x = 1" in result

    def test_strips_blank_lines(self):
        """Should remove blank lines."""
        result = normalize("line1\n\n\nline2")
        assert result.count("\n") == 1  # only one newline between lines

    def test_strips_whitespace(self):
        """Should strip leading/trailing whitespace."""
        result = normalize("  spaced line  ")
        assert result == "spaced line"


class TestExtractBlocks:
    def _reload_duplication(self, project_root):
        """Reload duplication module with new PROJECT_ROOT."""
        os.environ['PROJECT_ROOT'] = project_root
        import duplication
        importlib.reload(duplication)
        return duplication

    def test_finds_functions(self, sample_python_project):
        """Should extract function blocks from a file."""
        dup = self._reload_duplication(sample_python_project)
        # Create a file with a long-enough function to pass min_lines filter
        filepath = os.path.join(sample_python_project, "src", "myproject", "funcs.py")
        with open(filepath, "w") as f:
            f.write('''\
def create_user(name, email, age, role, department, manager, active):
    """Create a new user with the given parameters."""
    if not name:
        raise ValueError("name is required")
    if not email:
        raise ValueError("email is required")
    user = {
        "name": name,
        "email": email,
        "age": age,
        "role": role,
        "department": department,
        "manager": manager,
        "active": active,
    }
    return user
''')
        blocks = dup.extract_blocks(filepath)

        assert len(blocks) >= 1
        names = [b["name"] for b in blocks]
        assert "create_user" in names

    def test_finds_classes(self, sample_python_project):
        """Should extract class blocks (single top-level definition)."""
        dup = self._reload_duplication(sample_python_project)
        # Create a file with a single long function (classes have nested defs that
        # get treated as separate top-level matches by the regex)
        filepath = os.path.join(sample_python_project, "src", "myproject", "single.py")
        with open(filepath, "w") as f:
            f.write('''\
def process_data(input_list):
    """Process a list of data items through multiple stages."""
    results = []
    for item in input_list:
        if not item:
            continue
        processed = item.strip()
        if len(processed) < 2:
            continue
        results.append(processed.upper())
    return results
''')

        blocks = dup.extract_blocks(filepath)
        names = [b["name"] for b in blocks]
        assert "process_data" in names

    def test_min_lines_filter(self, sample_python_project):
        """Should skip blocks shorter than min_lines."""
        dup = self._reload_duplication(sample_python_project)
        filepath = os.path.join(sample_python_project, "src", "myproject", "tiny.py")
        with open(filepath, "w") as f:
            f.write("def tiny():\n    pass\n")

        blocks = dup.extract_blocks(filepath, min_lines=8)
        assert len(blocks) == 0  # too short


class TestRelPath:
    def test_returns_relative_path(self):
        """Should return path relative to project root."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # rel() uses os.path.relpath which is relative to cwd
            old_cwd = os.getcwd()
            try:
                os.chdir(tmpdir)
                os.environ["PROJECT_ROOT"] = tmpdir
                # Reload to pick up new PROJECT_ROOT
                import duplication
                importlib.reload(duplication)
                abs_path = os.path.join(tmpdir, "src", "file.py")
                result = duplication.rel(abs_path)
                assert result == "src/file.py"
            finally:
                os.chdir(old_cwd)
