import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
GATE = ROOT / "scripts/gate.py"

class GateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.asset = self.root / "fixture.glb"
        self.asset.write_bytes(b"fixture")
        self.contract = self.root / "contract.json"
        self.report = self.root / "report.json"
        self.write_contract([{"metric":"size","min":1,"max":2}, {"metric":"contact","max":0.005}])

    def write_contract(self, gates):
        self.contract.write_text(json.dumps({"schema_version":1, "gates":gates}))

    def run_gate(self, metrics, stale_artifact=False, stale_contract=False):
        self.report.write_text(json.dumps({"schema_version":1,
            "contract_sha256": "0"*64 if stale_contract else hashlib.sha256(self.contract.read_bytes()).hexdigest(),
            "artifact_sha256":"0"*64 if stale_artifact else hashlib.sha256(self.asset.read_bytes()).hexdigest(),
            "metrics":metrics}))
        return subprocess.run([sys.executable, str(GATE), str(self.contract), str(self.report),
                               "--artifact", str(self.asset)], capture_output=True, text=True)

    def test_exact_inclusive_pass(self):
        out = self.run_gate({"size":1,"contact":0.005})
        self.assertEqual(out.returncode,0,out.stderr)
        self.assertTrue(json.loads(out.stdout)["visual_review_required"])

    def test_drift_fails(self):
        out = self.run_gate({"size":1.5,"contact":0.006})
        self.assertEqual(out.returncode,2)
        self.assertEqual(json.loads(out.stdout)["results"][1]["status"],"fail")

    def test_missing_not_pass(self):
        out = self.run_gate({"size":1.5})
        self.assertEqual(out.returncode,2)
        self.assertEqual(json.loads(out.stdout)["results"][1]["status"],"missing_or_nonfinite")

    def test_bool_not_number(self):
        self.assertEqual(self.run_gate({"size":True,"contact":0}).returncode,2)

    def test_nan_rejected(self):
        self.assertEqual(self.run_gate({"size":float("nan"),"contact":0}).returncode,2)

    def test_stale_artifact(self):
        self.assertEqual(self.run_gate({"size":1.5,"contact":0},stale_artifact=True).returncode,1)

    def test_stale_contract(self):
        self.assertEqual(self.run_gate({"size":1.5,"contact":0},stale_contract=True).returncode,1)

    def test_inverted_limits(self):
        self.write_contract([{"metric":"size","min":2,"max":1}])
        self.assertEqual(self.run_gate({"size":1.5}).returncode,1)

    def test_duplicate_gate(self):
        self.write_contract([{"metric":"size","min":1},{"metric":"size","max":2}])
        self.assertEqual(self.run_gate({"size":1.5}).returncode,1)

    def test_empty_gates(self):
        self.write_contract([])
        self.assertEqual(self.run_gate({}).returncode,1)

if __name__ == "__main__":
    unittest.main()
