"""Fixtures for project-hygiene tests."""
import os
import tempfile
import pytest


@pytest.fixture
def sample_python_project():
    """Create a temporary Python project with known code smells."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create src directory structure
        src_dir = os.path.join(tmpdir, "src", "myproject")
        os.makedirs(src_dir)

        # File with magic numbers
        with open(os.path.join(src_dir, "magic.py"), "w") as f:
            f.write('''\
def calculate(x):
    return x * 42 + 100

if threshold >= 80:
    print("high")
''')

        # File with hardcoded paths
        with open(os.path.join(src_dir, "paths.py"), "w") as f:
            f.write('''\
import os

CACHE_DIR = "/tmp/my_cache.json"
LOG_FILE = ".venv/logs/app.log"

def get_config():
    return os.path.join("/etc/myapp", "config.yaml")
''')

        # File with long parameter list
        with open(os.path.join(src_dir, "params.py"), "w") as f:
            f.write('''\
def create_user(name, email, age, role, department, manager, active):
    return {"name": name, "email": email}
''')

        # File with TODO comments
        with open(os.path.join(src_dir, "todos.py"), "w") as f:
            f.write('''\
# TODO: refactor this function
# FIXME: handle edge case
def broken():
    pass  # HACK: temporary workaround
''')

        # File with mutable default argument
        with open(os.path.join(src_dir, "defaults.py"), "w") as f:
            f.write('''\
def append_item(item, lst=[]):
    lst.append(item)
    return lst

def add_tags(name, tags={}):
    tags[name] = True
    return tags
''')

        # File with double negatives
        with open(os.path.join(src_dir, "logic.py"), "w") as f:
            f.write('''\
def check(x):
    if not not x:
        return True

    if x is not False:
        return True

    if x == True:
        return True

    if not x is None:
        return True

    result = a if not condition else b
''')

        # File with exception swallowing
        with open(os.path.join(src_dir, "excepts.py"), "w") as f:
            f.write('''\
def risky():
    try:
        do_something()
    except Exception:
        pass

def also_risky():
    try:
        do_other()
    except Exception as e:
        x = 1  # no raise, no log, no print
''')

        # File with unused imports
        with open(os.path.join(src_dir, "imports.py"), "w") as f:
            f.write('''\
import os
import sys
import json
import re

def hello():
    return "hello"
''')

        # File with circular import candidate (A imports B)
        with open(os.path.join(src_dir, "mod_a.py"), "w") as f:
            f.write('''\
from myproject.mod_b import func_b

def func_a():
    return func_b()
''')

        with open(os.path.join(src_dir, "mod_b.py"), "w") as f:
            f.write('''\
from myproject.mod_a import func_a

def func_b():
    return func_a()
''')

        yield tmpdir


@pytest.fixture
def sample_pycodestyle_output():
    """Sample pycodestyle output for parsing tests."""
    return """src/myproject/style.py:10:5: E501 line too long (123 > 79 characters)
    print("This is a very long line that exceeds the maximum allowed length")
         ^
src/myproject/style.py:20:14: E401 multiple imports on one line
    import os, sys
             ^
src/myproject/style.py:30:1: E402 module level import not at top of file
from foo import bar
^
src/myproject/style.py:40:1: E302 expected 2 blank lines, found 1
def next_func():
^
"""


@pytest.fixture
def sample_radon_output():
    """Sample radon cc output for parsing tests."""
    return """src/myproject/module.py
    F 10:0 complex_function - E (45)
    C 50:0 moderate_function - C (15)
    B 80:0 simple_function - B (8)
    A 90:0 trivial_function - A (3)
"""
