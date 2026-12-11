import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from project.weeks.__main__ import publish


class PublicationTest(unittest.TestCase):
    @patch("project.weeks.__main__.import_module")
    def test_invalid_rebuild_preserves_previous_snapshot(self, load):
        report = dict(title="Revenue", summary="Daily sales", columns=["Cents"], rows=[[200]])
        load.return_value.run.return_value = report
        with TemporaryDirectory() as directory:
            output = Path(directory)
            path = publish(1, output)
            snapshot = path.read_bytes()
            self.assertEqual(json.loads(snapshot), {**report, "week": 1})
            load.return_value.run.return_value = {**report, "rows": [[float("nan")]]}
            with self.assertRaises(ValueError):
                publish(1, output)
            self.assertEqual(path.read_bytes(), snapshot)
            self.assertEqual(list(output.iterdir()), [path])
