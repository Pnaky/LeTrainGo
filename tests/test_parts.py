"""The parts in which GitHub runs the tests."""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent


def test_every_file_with_tests_runs_in_one_part():
    """A file that is in no part would never run and nobody would notice."""
    workflow = (ROOT / '.github/workflows/test-and-publish.yml').read_text(encoding='utf-8')
    listed = ' '.join(re.findall(r'^ +files: (.+)$', workflow, re.M)).split()
    assert sorted(listed) == sorted(path.name for path in (ROOT / 'tests').glob('test_*.py'))
