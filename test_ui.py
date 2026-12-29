import unittest, time, json, tempfile
from pathlib import Path
from unittest.mock import patch
import tkinter as tk
from app import Dashboard

class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.root=tk.Tk();self.root.withdraw()
        self.lab=Dashboard(self.root);self.root.update()
    def tearDown(self):
        self.lab.close()
    def wait_run(self,timeout=15):
        deadline=time.monotonic()+timeout
        while self.lab.running and time.monotonic()<deadline:
            self.root.update();time.sleep(.03)
        self.assertFalse(self.lab.running,"UI timed out")
    def test_baseline_hardened_preview_and_export(self):
        self.lab.start.invoke();self.assertTrue(self.lab.running)
        self.wait_run();self.assertEqual(self.lab.metrics["Passed"].get(),"7");self.assertEqual(self.lab.metrics["Failed"].get(),"13")
        self.assertEqual(len(self.lab.table.get_children()),20);self.assertTrue(self.lab.completed)
        self.lab.table.selection_set(self.lab.table.get_children()[0]);self.lab.inspect()
        self.assertIn("Expected:",self.lab.evidence.get());self.assertIn("Observed:",self.lab.evidence.get())
        self.lab.profile.set("Hardened fixture");self.lab.start.invoke();self.wait_run()
        self.assertEqual(self.lab.metrics["Passed"].get(),"20");self.assertEqual(self.lab.metrics["Failed"].get(),"0")
        with tempfile.TemporaryDirectory() as d:
            p=str(Path(d)/"report.json")
            with patch("app.filedialog.asksaveasfilename",return_value=p):
                self.lab.export.invoke()
            report=json.loads(Path(p).read_text())
            self.assertEqual(report["counts"],{"PASS":20,"FAIL":0,"ERROR":0});self.assertTrue(report["complete"]);self.assertEqual(len(report["results"]),20)
            with patch("app.filedialog.asksaveasfilename",return_value=p),patch("app.messagebox.showerror") as error:
                self.lab.export.invoke()
                error.assert_called_once()
            self.assertEqual(json.loads(Path(p).read_text()),report)
    def test_cancel_and_restart(self):
        self.lab.start.invoke();self.root.update();self.lab.stop.invoke();self.wait_run()
        self.assertFalse(self.lab.completed);self.assertLess(len(self.lab.results),20)
        self.assertEqual(str(self.lab.start.cget("state")),"normal")
    def test_layout_at_compact_size(self):
        self.root.deiconify();self.root.geometry("900x650");self.root.update_idletasks();self.root.update()
        # Visible primary controls and result area stay within the window.
        for widget in (self.lab.choice,self.lab.start,self.lab.stop,self.lab.export,self.lab.table):
            self.assertTrue(widget.winfo_ismapped())
            self.assertGreater(widget.winfo_width(),10)
            self.assertLessEqual(widget.winfo_rootx()+widget.winfo_width(),self.root.winfo_rootx()+self.root.winfo_width()+2)
            self.assertLessEqual(widget.winfo_rooty()+widget.winfo_height(),self.root.winfo_rooty()+self.root.winfo_height()+2)
        self.root.withdraw()

if __name__=="__main__":unittest.main()
