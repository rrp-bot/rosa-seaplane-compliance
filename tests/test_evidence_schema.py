import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tool import evidence_schema  # noqa: E402


class EvidenceSchema(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "evidence.json"

    def vet(self, check, evidence):
        self.path.write_text(json.dumps(evidence))
        schema = ROOT / "checks" / check / "schema.cue"
        return evidence_schema.vet(schema, self.path)

    def fixture(self, check):
        return json.loads((ROOT / "checks" / check / "fixtures/pass.json").read_text())

    def test_target_type_is_optional_common_metadata_but_typed_when_present(self):
        evidence = self.fixture("apps-healthy")
        evidence.pop("target_type")
        self.assertEqual(self.vet("apps-healthy", evidence).returncode, 0)

        evidence["target_type"] = 42
        self.assertNotEqual(self.vet("apps-healthy", evidence).returncode, 0)

    def test_mandated_metadata_is_required(self):
        for field in ("check", "target", "collected_at"):
            with self.subTest(field=field):
                evidence = self.fixture("merge-gate-enforced")
                evidence.pop(field)
                self.assertNotEqual(self.vet("merge-gate-enforced", evidence).returncode, 0)

    def test_check_identity_is_constrained_by_its_specific_schema(self):
        evidence = self.fixture("merge-gate-enforced")
        evidence["check"] = "merges-approved"
        self.assertNotEqual(self.vet("merge-gate-enforced", evidence).returncode, 0)

    def test_event_metadata_and_shared_window_are_required(self):
        for field in ("covers_date", "window"):
            with self.subTest(field=field):
                evidence = self.fixture("merges-approved")
                evidence.pop(field)
                self.assertNotEqual(self.vet("merges-approved", evidence).returncode, 0)

    def test_common_collection_fields_are_required_when_collection_is_present(self):
        evidence = self.fixture("apps-healthy")
        evidence["collection"].pop("generated_at")
        self.assertNotEqual(self.vet("apps-healthy", evidence).returncode, 0)

    def test_check_specific_evidence_fields_are_required(self):
        evidence = self.fixture("apps-healthy")
        evidence.pop("applications")
        self.assertNotEqual(self.vet("apps-healthy", evidence).returncode, 0)


if __name__ == "__main__":
    unittest.main()
