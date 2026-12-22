import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).with_name("generated_source_audit.py")

class AuditTests(unittest.TestCase):
    def invoke(self, csv_text):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "files.csv"
            path.write_bytes(csv_text.encode("utf-8"))
            return subprocess.run([sys.executable, str(CLI), str(path)],
                                  capture_output=True, text=True, check=False)

    def check_paths(self, rows, expected):
        result = self.invoke("path,file_category\n" + rows)
        self.assertEqual(result.returncode, int(bool(expected)), result.stderr)
        self.assertEqual(json.loads(result.stdout),
                         {"candidate_count": len(expected), "candidate_paths": expected})

    def test_reported_prefixes(self):
        self.check_paths("app/generated-validators.mjs,source_code\napp/generated_icons.ts,source_code\n",
                         ["app/generated-validators.mjs", "app/generated_icons.ts"])

    def test_classification_gate(self):
        self.check_paths("generated-x.ts,generated_build\ngenerated-vendor.js,third_party\n", [])

    def test_only_basename(self):
        self.check_paths("generated-stuff/helper.ts,source_code\npre-generated-thing.ts,source_code\ngenerated-.ts,source_code\n", [])

    def test_windows_path_and_case(self):
        self.check_paths("src\\Generated-X.CS,source_code\n", ["src\\Generated-X.CS"])

    def test_csv_quoting_and_bom(self):
        result = self.invoke('\ufeffpath,file_category,loc\n"a/generated-a,b.js",source_code,5\n')
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["candidate_paths"], ["a/generated-a,b.js"])

    def test_duplicate_rows_are_sorted_and_deduplicated(self):
        self.check_paths("b/generated-b.ts,source_code\na/generated-a.ts,source_code\nb/generated-b.ts,source_code\n",
                         ["a/generated-a.ts", "b/generated-b.ts"])

    def test_missing_required_field(self):
        self.assertEqual(self.invoke("path,category\na,source_code\n").returncode, 2)

    def test_malformed_and_ragged_input(self):
        for row in ['"never closed', "a\n", "a,source_code,extra\n"]:
            with self.subTest(row=row):
                result = self.invoke("path,file_category\n" + row)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")

if __name__ == "__main__":
    unittest.main()
