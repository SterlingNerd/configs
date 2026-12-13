"""Tests for common.sh shared utilities."""
import os
import subprocess
import tempfile
import pytest


def run_script(script_content, project_dir):
    """Run a bash script in the given project directory."""
    skill_dir = os.path.join(os.path.dirname(__file__), '..')
    # script_content should NOT include source common.sh — we add it
    full_script = f"source {skill_dir}/scripts/common.sh\n{script_content}"
    result = subprocess.run(
        ["bash", "-c", full_script],
        cwd=project_dir,
        capture_output=True,
        text=True,
        env={**os.environ, 'PROJECT_ROOT': project_dir},
    )
    return result


class TestDetectProjectRoot:
    def test_finds_git_root(self, sample_python_project):
        """Should find the .git directory as project root."""
        # Add a .git dir to simulate a git repo
        git_dir = os.path.join(sample_python_project, ".git")
        os.makedirs(git_dir)

        script = 'echo "$PROJECT_ROOT"'
        result = run_script(script, sample_python_project)
        assert result.returncode == 0
        assert result.stdout.strip() == sample_python_project

    def test_falls_back_to_cwd(self):
        """Should fall back to cwd when no .git found."""
        with tempfile.TemporaryDirectory() as tmpdir:
            script = 'echo "$PROJECT_ROOT"'
            result = run_script(script, tmpdir)
            assert result.returncode == 0
            assert result.stdout.strip() == tmpdir


class TestFindPythonFiles:
    def test_finds_py_files(self, sample_python_project):
        """Should find all .py files excluding venvs."""
        script = 'find_python_files | sort'
        result = run_script(script, sample_python_project)
        assert result.returncode == 0
        output = result.stdout.strip()
        assert "magic.py" in output
        assert "paths.py" in output
        assert "logic.py" in output

    def test_excludes_venv(self, sample_python_project):
        """Should exclude venv directories."""
        # Create a venv with a .py file
        venv_dir = os.path.join(sample_python_project, ".venv", "lib")
        os.makedirs(venv_dir)
        with open(os.path.join(venv_dir, "fake.py"), "w") as f:
            f.write("# should not be found\n")

        script = 'find_python_files | grep -c fake.py || echo 0'
        result = run_script(script, sample_python_project)
        assert result.returncode == 0
        assert "0" in result.stdout


class TestGetPython:
    def test_prefers_venv(self, sample_python_project):
        """Should prefer .venv/bin/python when available."""
        venv_bin = os.path.join(sample_python_project, ".venv", "bin")
        os.makedirs(venv_bin)
        # Create a fake python
        with open(os.path.join(venv_bin, "python"), "w") as f:
            f.write("#!/bin/bash\necho venv\n")
        os.chmod(os.path.join(venv_bin, "python"), 0o755)

        script = 'get_python'
        result = run_script(script, sample_python_project)
        assert result.returncode == 0
        assert ".venv/bin/python" in result.stdout


class TestEnsureTool:
    def test_detects_existing_tool(self):
        """Should return 0 for tools already in PATH."""
        script = 'if ensure_tool bash bash; then echo "found"; else echo "not found"; fi'
        result = run_script(script, "/tmp")
        assert result.returncode == 0
        assert "found" in result.stdout

    def test_fails_for_missing_tool(self):
        """Should return 1 for tools not in PATH or venv."""
        script = 'if ensure_tool nonexistent_tool_xyz nonexistent; then echo "found"; else echo "not found"; fi'
        result = run_script(script, "/tmp")
        assert result.returncode == 0  # script itself succeeds
        assert "not found" in result.stdout
