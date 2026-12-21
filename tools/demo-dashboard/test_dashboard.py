import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from http.server import ThreadingHTTPServer

from telemetry import Lines, parse
from server import Session, command, handler, read_replay, ROOT


class Parser(unittest.TestCase):
    def test_fragmented_crlf_and_trailing_partial(self):
        lines = Lines()
        self.assertEqual(list(lines.feed(b"client_pi")), [])
        self.assertEqual(list(lines.feed(b"d=1\r")), [])
        self.assertEqual(list(lines.feed(b"\npending")), ["client_pid=1"])
        lines.reset()
        self.assertEqual(list(lines.feed(b"next\n")), ["next"])

    def test_long_or_malformed(self):
        self.assertEqual(list(Lines().feed(b"X"*4097+b"\nok\n")), ["ok"])
        for line in ["garbage", "11 | 2 | 3", "11 | 2 | 3 | 4 | 4 | 4 | running",
                     "5 | 6000 | 9999 | 0 | 0 | 0", "DEMO_DASHBOARD_EXIT=evil"]:
            self.assertIsNone(parse(line), line)

    def test_missing_and_legacy(self):
        sample = parse("12 | 123 | 1 | 1 | unavailable | 5 | running")
        self.assertIsNone(sample["cpu"])
        self.assertEqual(sample["batches"], 1)
        self.assertEqual(parse("TID 9 voluntary unavailable  involuntary 1->3 (+2)")["involuntary"],2)
        self.assertIsNone(parse("TID 9 voluntary unavailable  involuntary 1->3 (+2)")["voluntary"])
        self.assertEqual(parse("kernel_wait requested_ms=5 elapsed_us=7000 poll_rc=0 revents=0 eintr=0")["overshoot"],2000)
        self.assertEqual(parse("job=1 state=done count=25 batches=1 tid=7")["primes"],25)

    def test_outcomes(self):
        for stage in ("cancelled","expired","done"):
            self.assertEqual(parse(f"collected job=1 state={stage} primes=0 tid=2")["state"],stage)
        self.assertEqual(parse("DEMO_DASHBOARD_EXIT=1")["code"],1)
        self.assertFalse(parse("service_reaped=FAIL")["ok"])
        self.assertTrue(parse("functional_checks=PASS retained_jobs=0")["ok"])

    def test_documented_and_synthetic(self):
        for name in ("documented","synthetic"):
            records=read_replay(ROOT/"fixtures"/(name+".jsonl"))
            events=[parse(l) for _,l in records]
            workers=[e for e in events if e and e["type"]=="worker"]
            self.assertEqual(len(set(x["tid"] for x in workers)),2)
            self.assertEqual(events[-1]["code"],0)
            if name=="documented":
                self.assertEqual([w["batches"] for w in workers],[438,438])
                self.assertTrue(all(w["delta"] is None for w in workers))


class Control(unittest.TestCase):
    def test_validated_commands(self):
        path="/tmp/demo-001p.Aa0123/demo001"
        self.assertIn(b"--present --step --duration 15 --sample 6",command(path,"short","abcd"))
        for bad in [path+";id","/tmp/other/demo001","$(id)",None]:
            with self.assertRaises(ValueError):
                command(bad,"default","abcd")
        with self.assertRaises(ValueError):
            command(path,"arbitrary","abcd")

    def test_replay_keeps_source_order_without_touching_live_session(self):
        s=Session(None,None,{"synthetic":[[0,"service_reaped=PASS"],[500,"DEMO_DASHBOARD_EXIT=0"]]})
        self.assertEqual([r["at"] for r in s.replay("synthetic")],[0,500])
        self.assertEqual(s.replay("synthetic")[1]["event"]["code"],0)
        self.assertEqual(s.poll(-1,0)["source"],"disconnected")
        s.device=object()
        with self.assertRaises(ValueError):
            s.replay("synthetic")

    def test_serial_connect_disconnect_and_exclusive_ownership(self):
        from unittest.mock import patch
        from types import SimpleNamespace
        from threading import Event
        import time
        from unittest.mock import Mock
        with TemporaryDirectory() as scratch:
            devices=[]
            def fake_serial(*args,**kwargs):
                self.assertTrue(kwargs["exclusive"])
                self.assertEqual(kwargs["baudrate"],115200)
                wake=Event()
                dev=Mock()
                dev.read.side_effect=lambda _: (wake.wait(.02) and b"") or b""
                dev.close.side_effect=wake.set
                dev.write.side_effect=len
                devices.append(dev)
                return dev
            s=Session("COM3",Path(scratch),{})
            with patch.dict("sys.modules",{"serial":SimpleNamespace(Serial=fake_serial)}):
                s.control({"action":"connect"})
                with self.assertRaises(ValueError):
                    s.control({"action":"connect"})
                with self.assertRaises(ValueError):
                    s.control({"action":"start","confirmed":False})
                s.control({"action":"start","confirmed":True,"profile":"short",
                           "path":"/tmp/demo-001p.XYZ123/demo001"})
                with self.assertRaises(ValueError):
                    s.control({"action":"advance"})
                with s.lock:
                    s.emit("Enter to advance, or auto-advance in 3 s.",{"type":"step","seconds":3})
                s.control({"action":"advance"})
                self.assertEqual(devices[0].write.call_args.args,(b"\r",))
                s.control({"action":"disconnect"})
                self.assertIn("Target state unknown",s.poll(0,0)["status"])
                s.control({"action":"connect"})
                self.assertTrue(s.poll(-1,0)["connected"])
                devices[1].read.side_effect=OSError("disconnected")
                deadline=time.monotonic()+1
                while s.poll(0,0)["connected"] and time.monotonic()<deadline:
                    time.sleep(.02)
                self.assertFalse(s.poll(0,0)["connected"])
                time.sleep(.05)

    def test_http_same_origin_and_static(self):
        session=Session(None,None,{"synthetic":[[0,"service_reaped=PASS"]]})
        with ThreadingHTTPServer(("127.0.0.1",0),None) as http:
            port=http.server_port
            http.RequestHandlerClass=handler(session,port)
            thread=Thread(target=http.serve_forever,daemon=True)
            thread.start()
            root=f"http://127.0.0.1:{port}"
            def post(origin):
                return urlopen(Request(root+"/api/control", b'{"action":"advance"}',
                                       {"Content-Type":"application/json","Origin":origin}),timeout=2)
            try:
                self.assertIn(b"CVA6 Linux in action",urlopen(root,timeout=2).read())
                with self.assertRaises(HTTPError) as e:
                    post("https://unrelated.example")
                self.assertEqual(e.exception.code,403)
                with self.assertRaises(HTTPError) as e:
                    post(root)
                self.assertEqual(e.exception.code,400)
                replay=json.load(urlopen(root+"/api/replay?source=synthetic",timeout=2))
                self.assertTrue(replay[0]["event"]["ok"])
                with self.assertRaises(HTTPError) as e:
                    urlopen(root + "/api/scheduler-trace", timeout=2)
                self.assertEqual(e.exception.code, 404)
                self.assertFalse(json.load(urlopen(root + "/api/state", timeout=2))["schedulerTrace"])
            finally:
                http.shutdown()
                thread.join()


if __name__ == "__main__":
    unittest.main()
