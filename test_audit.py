import tempfile
import unittest
from pathlib import Path
from json_audit import audit_file


class TestJsonAudit(unittest.TestCase):
    def _write_temp(self, content: str) -> Path:
        tmp = tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8")
        tmp.write(content)
        tmp.close()
        return Path(tmp.name)

    def test_valid_json(self):
        path = self._write_temp('{"name": "app", "version": 1}')
        valid, msgs = audit_file(path)
        self.assertTrue(valid)
        self.assertEqual(msgs, [])

    def test_duplicate_key_fails(self):
        path = self._write_temp('{"id": 1, "id": 2}')
        valid, msgs = audit_file(path)
        self.assertFalse(valid)
        self.assertIn("Duplicate key found", msgs[0])

    def test_strict_empty_warns(self):
        path = self._write_temp('{"name": "app", "notes": ""}')
        valid, msgs = audit_file(path, check_empty=True)
        self.assertTrue(valid)
        self.assertEqual(len(msgs), 1)
        self.assertIn("$.notes", msgs[0])


if __name__ == "__main__":
    unittest.main()
