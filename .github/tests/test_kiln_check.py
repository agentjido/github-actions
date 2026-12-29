import os
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path


class KilnCheckTest(unittest.TestCase):
    def test_only_the_assigned_main_job_reaches_the_worker(self):
        source = (Path(__file__).resolve().parents[1] / "actions/kiln-check/action.yml").read_text()
        self.assertIn("using: composite", source)
        self.assertIn("working-directory: /home/sprite/kiln-work", source)
        self.assertIn("ROLE: ${{ inputs.role }}", source)
        for forbidden in ("uses:", "checkout", "secrets.", "github.token", "actions/cache"):
            self.assertNotIn(forbidden, source)
        script = textwrap.dedent(source.split("run: |\n", 1)[1])
        self.assertNotIn("${{", script)
        with tempfile.TemporaryDirectory() as home:
            (Path(home) / "kiln-check").write_text('echo "$# $1"; test "$1" = test-28\n')
            for event, ref, role, allowed in [
                ("push", "main", "test-28", True),
                ("workflow_dispatch", "main", "test-28", True),
                ("push", "main", "other", False),
                ("push", "main", "bad; exit 0", False),
                ("push", "main", "ci", False),
                ("push", "topic", "test-28", False),
                ("pull_request_target", "main", "test-28", False),
                ("merge_group", "main", "test-28", False),
            ]:
                env = dict(PATH=os.environ["PATH"], HOME=home, ROLE=role,
                           GITHUB_REF="refs/heads/" + ref, GITHUB_EVENT_NAME=event)
                result = subprocess.run(["bash", "-c", script], env=env, text=True, capture_output=True)
                self.assertEqual(result.returncode == 0, allowed, (event, ref, role))
                if allowed:
                    self.assertEqual(result.stdout, "1 test-28\n")
                elif role != "other":
                    self.assertEqual(result.stdout, "")
