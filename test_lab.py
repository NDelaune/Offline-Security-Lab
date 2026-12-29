import unittest
import threading
import inspect
from pathlib import Path
from checks import CHECKS, ROLES, evaluate
from runner import run_lab
from training_target import profile

class LabTests(unittest.TestCase):
    def test_role_contracts(self):
        self.assertEqual(len(ROLES),5);self.assertEqual(len(CHECKS),20)
        self.assertEqual(len({c.title for c in CHECKS}),20)
        self.assertTrue(all(sum(c.role==role for c in CHECKS)==4 for role in ROLES))
    def test_hardened_all_pass(self):
        self.assertTrue(all(evaluate(c,"Hardened fixture")[1] for c in CHECKS))
    def test_baseline_expected_failures(self):
        failures={c.title for c in CHECKS if not evaluate(c,"Learning baseline")[1]}
        self.assertEqual(failures,{"Unknown session denied","Revoked session denied","Empty session denied","Other store hidden","Viewer cannot edit","Negative quantity rejected","Text quantity rejected","Invalid item ID rejected","Event recorded","Event order preserved","Read-only audit snapshots","Changed snapshot rejected","Failed restore preserves state"})
    def test_stream_results(self):
        events=[];run_lab("Hardened fixture",events.append,pacing=0)
        self.assertEqual(events[-1],("finished",False))
        results=[e[1] for e in events if e[0]=="result"]
        self.assertEqual(len(results),20);self.assertTrue(all(r.status=="PASS" for r in results))
        self.assertEqual(len({r.check for r in results}),20)
    def test_cancel_before_start(self):
        stop=threading.Event();stop.set();events=[];run_lab("Hardened fixture",events.append,stop,pacing=0)
        self.assertEqual(events,[("finished",True)])
    def test_unknown_fixture_denied(self):
        with self.assertRaises(ValueError):profile("external")
    def test_source_has_no_external_target_execution(self):
        import ast
        disallowed={"socket","urllib","requests","subprocess","http","ftplib","paramiko","os","ctypes"}
        for name in ("runner.py","checks.py","training_target.py","app.py"):
            tree=ast.parse((Path(__file__).parent/name).read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node,ast.Import): self.assertFalse(any(n.name.split(".")[0] in disallowed for n in node.names))
                if isinstance(node,ast.ImportFrom):self.assertNotIn((node.module or "").split(".")[0],disallowed)
                if isinstance(node,ast.Call) and isinstance(node.func,ast.Name):self.assertNotIn(node.func.id,{"exec","eval","compile","__import__"})
if __name__=="__main__":unittest.main()
