import re
import runpy
from pathlib import Path

import pytest

README = Path(__file__).parent.parent / "README.md"
EXAMPLES = re.findall(r"^```python\n(.*?)^```", README.read_text(), flags=re.DOTALL | re.MULTILINE)


def test_has_examples():
    assert EXAMPLES


@pytest.mark.parametrize("code", EXAMPLES)
def test_readme_example(code, tmp_path):
    """
    Every Python example in the README is a whole program that has to run.
    """
    path = tmp_path / "example.py"
    path.write_text(code)
    runpy.run_path(str(path), run_name="__main__")
