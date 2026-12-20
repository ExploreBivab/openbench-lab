import unittest
from pathlib import Path
import tempfile
import io
import contextlib
import json
import threading
from http.server import ThreadingHTTPServer
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from openbench.cli import main
from openbench.web import Handler, process, DEMO

ROOT=Path(__file__).resolve().parents[1]
class IntegrationTest(unittest.TestCase):
    def test_cli_comparison(self):
        with tempfile.TemporaryDirectory() as d,contextlib.redirect_stdout(io.StringIO()):
            code=main(["analyze",str(ROOT/"examples/cell_a.csv"),str(ROOT/"examples/cell_b.csv"),"--cutoff-v","2.2","--limits",str(ROOT/"examples/limits.json"),"--out",d])
            self.assertEqual(code,2)
            a=json.loads((Path(d)/"01_cell_a.json").read_text())
            b=json.loads((Path(d)/"02_cell_b.json").read_text())
            self.assertTrue(a["acceptance"]["passed"])
            self.assertFalse(b["acceptance"]["passed"])
            self.assertTrue((Path(d)/"comparison.csv").exists())
            self.assertIn("Discharge comparison",(Path(d)/"comparison.html").read_text())
            self.assertIn("Delivered capacity",(Path(d)/"01_cell_a.html").read_text())
    def test_report_escaping(self):
        data=process({"csv":DEMO,"name":"<script>alert(1)</script>"})
        self.assertNotIn("<script>",data["html"])
        self.assertIn("&lt;script&gt;",data["html"])
    def test_web_invalid_payload(self):
        for data in ([],{},{"csv":DEMO,"cutoff_v":True},{"csv":DEMO,"name":5}):
            with self.assertRaises(ValueError): process(data)
    def test_http(self):
        with ThreadingHTTPServer(("127.0.0.1",0),Handler) as server:
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            try:
                base=f"http://127.0.0.1:{server.server_port}"
                with urlopen(base) as res:
                    self.assertIn(b"OpenBench Lab",res.read())
                req=Request(base+"/analyze",data=json.dumps({"csv":DEMO,"cutoff_v":2.2}).encode(),headers={"Content-Type":"application/json"})
                with urlopen(req) as res:
                    self.assertTrue(json.load(res)["summary"]["cutoff_reached"])
                evil=Request(base+"/analyze",data=b"{}",headers={"Content-Type":"application/json","Origin":"https://example.com"})
                with self.assertRaises(HTTPError) as err: urlopen(evil)
                self.assertEqual(err.exception.code,403)
            finally: server.shutdown();thread.join()

    def test_soc_and_voltage_report(self):
        data=process({"csv":"time_s,voltage_v,current_ma\n0,3.123,10\n3600,2.987,10","reference_mah":20,"initial_soc_pct":100})
        self.assertEqual(data["summary"]["estimated_final_soc_pct"],50)
        self.assertIn("2.987 V",data["html"])
        self.assertIn("Estimated final SOC",data["html"])
