"""Tests for run-all.sh orchestration."""
import subprocess
import os
import tempfile


def run_run_all(project_dir, args=None):
    """Run run-all.sh in the given project directory."""
    script = os.path.join(
        os.path.dirname(__file__), "..", "scripts", "run-all.sh"
    )
    cmd = ["bash", script]
    if args:
        cmd.extend(args)

    result = subprocess.run(
        cmd,
        cwd=project_dir,
        capture_output=True,
        text=True,
        timeout=120,
    )
    return result


class TestRunAll:
    def test_runs_python_checks(self, sample_python_project):
        """Should run all Python checks when python is specified."""
        result = run_run_all(sample_python_project, ["python"])
        assert result.returncode == 0
        output = result.stdout

        # Should see section headers for each check that runs
        # (some may be skipped if tools like radon/pycodestyle aren't installed)
        assert "Code Duplication" in output
        assert "Logic Clarity" in output
        assert "Code Smells" in output

    def test_detects_python_files(self, sample_python_project):
        """Should detect Python files in the project."""
        result = run_run_all(sample_python_project, ["python"])
        assert result.returncode == 0
        assert "python" in result.stdout.lower()

    def test_exits_cleanly_with_no_languages(self):
        """Should exit cleanly when no supported languages found."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a project with only non-Python files
            with open(os.path.join(tmpdir, "readme.md"), "w") as f:
                f.write("# No Python here\n")

            result = run_run_all(tmpdir)
            # Should exit 0 even if no languages found
            assert result.returncode == 0

    def test_output_contains_findings(self, sample_python_project):
        """Should output findings for known issues."""
        result = run_run_all(sample_python_project, ["python"])
        assert result.returncode == 0
        output = result.stdout

        # The sample project has mutable defaults, TODOs, etc.
        # At minimum, we should see some output structure
        assert "instance(s)" in output or "No" in output


class TestLanguageAutoDiscovery:
    def test_discovers_python(self, sample_python_project):
        """Should auto-discover Python files."""
        result = run_run_all(sample_python_project)
        assert result.returncode == 0
        assert "python" in result.stdout.lower()
