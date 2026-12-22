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

    def test_checksum_failure_token_is_a_whole_line(self):
        wrapped = "DEMO_DASHBOARD_CHECKSUM_FAILED; rc=125; fi; printf '\\nDEMO_DASHBOARD_EXIT_1234"
        unwrapped = "# if checksum; then demo; else printf '%s\\n' DEMO_DASHBOARD_CHECKSUM_FAILED; fi"
        self.assertIsNone(parse(wrapped))
        self.assertIsNone(parse(unwrapped))
        self.assertEqual(parse("DEMO_DASHBOARD_CHECKSUM_FAILED")["type"], "error")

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


class RunFraming(unittest.TestCase):
    def setUp(self):
        self.now = 1
        self.s = Session(None, None, {}, clock=lambda: self.now)
        self.s.marker = "current"
        self.s.phase = "running"
        self.s.deadline = 100

    def feed(self, *chunks):
        framer = Lines()
        events = []
        for chunk in chunks:
            for line in framer.feed(chunk):
                if self.s.phase != "running":
                    continue
                event = self.s.decode_run_line(line)
                self.s.emit(line, event)
                if event:
                    events.append(event)
        return events

    def test_wrapped_echo_and_fragmented_default_success(self):
        events = self.feed(
            b"# if printf '...'; then printf '\\n%s\\n' 'DEMO_DASHBOARD_BEGIN_current';\r\r\n",
            b"DEMO_DASHBOARD_CHECKSUM_FAILED; rc=125; fi; printf '\\nDEMO_DASHBOARD_EXIT_\r\n",
            b"current=%s\\n' \"$rc\"\r\n/tmp/demo001: OK\r\nDEMO_DASHBOARD_BEG",
            b"IN_current\r\npresentation_checks=PASS elapsed_ms=66114\r\nservice_reaped=PASS\r\n",
            b"DEMO_DASHBOARD_EXIT_current=0\r", b"\n")
        self.assertEqual([event["type"] for event in events], ["checks", "reaped", "exit"])
        self.assertEqual(events[-1]["code"], 0)
        self.assertEqual(self.s.phase, "idle")

    def test_checksum_rejection_is_terminal_before_begin(self):
        # The nonzero result is tied to the current command even without runtime output.
        events = self.feed(b"DEMO_DASHBOARD_EXIT_old=125\r\nDEMO_DASHBOARD_EXIT_current=125\r\n",
                           b"DEMO_DASHBOARD_BEGIN_current\r\nDEMO_DASHBOARD_EXIT_current=0\r\n")
        self.assertEqual(events, [{"type": "exit", "code": 125}])
        self.assertEqual(self.s.status, "Target executable checksum failed.")
        self.assertEqual(self.s.phase, "fault")

    def test_nonzero_runtime_exit_never_passes(self):
        self.feed(b"DEMO_DASHBOARD_BEGIN_current\npresentation_checks=PASS elapsed_ms=5\nservice_reaped=PASS\n")
        self.assertEqual(self.feed(b"DEMO_DASHBOARD_EXIT_current=125\n"), [{"type": "exit", "code": 125}])
        self.assertEqual(self.s.status, "Target exited with status 125")
        self.assertEqual(self.s.phase, "fault")

    def test_zero_exit_requires_current_runtime_evidence(self):
        for prefix in (b"", b"DEMO_DASHBOARD_BEGIN_current\n",
                       b"DEMO_DASHBOARD_BEGIN_current\npresentation_checks=PASS elapsed_ms=5\n",
                       b"DEMO_DASHBOARD_BEGIN_current\npresentation_checks=FAIL elapsed_ms=5\n"
                       b"presentation_checks=PASS elapsed_ms=6\nservice_reaped=PASS\n",
                       b"DEMO_DASHBOARD_BEGIN_current\nDEMO_DASHBOARD_BEGIN_current\n"
                       b"presentation_checks=PASS elapsed_ms=5\nservice_reaped=PASS\n"):
            with self.subTest(prefix=prefix):
                self.setUp()
                events = self.feed(prefix + b"DEMO_DASHBOARD_EXIT_current=0\n")
                self.assertEqual(events[-1]["type"], "error")
                self.assertEqual(self.s.phase, "fault")

    def test_stale_and_malformed_markers_wait_then_expire(self):
        events = self.feed(
            b"DEMO_DASHBOARD_BEGIN_old\nEnter to advance, or auto-advance in 3 s.\n"
            b"presentation_checks=PASS elapsed_ms=5\nservice_reaped=PASS\nDEMO_DASHBOARD_EXIT_old=0\n"
            b"DEMO_DASHBOARD_BEGIN_current\nDEMO_DASHBOARD_EXIT=0\n"
            b"DEMO_DASHBOARD_EXIT_current=0 junk\nDEMO_DASHBOARD_EXIT_current=999\n")
        self.assertEqual(events, [])
        self.assertEqual(self.s.phase, "running")
        self.now = 101
        status = self.s.poll(-1, 0)
        self.assertFalse(status["running"])
        self.assertFalse(status["startable"])
        self.assertFalse(status["step"])

    def test_stepped_manual_and_auto_advance(self):
        from unittest.mock import Mock
        self.s.allow_steps = True
        self.s.device = Mock()
        self.s.device.write.side_effect = len
        prompt = b"Enter to advance, or auto-advance in 3 s.\n"
        self.feed(prompt)
        with self.assertRaises(ValueError):
            self.s.control({"action": "advance"})
        self.feed(b"DEMO_DASHBOARD_BEGIN_current\n", prompt)
        self.assertTrue(self.s.poll(-1, 0)["step"])
        self.s.control({"action": "advance"})
        self.s.device.write.assert_called_once_with(b"\r")
        with self.assertRaises(ValueError):
            self.s.control({"action": "advance"})
        self.feed(b"2. Live workers\n", prompt)
        self.now = 4
        self.assertFalse(self.s.poll(-1, 0)["step"])
        with self.assertRaises(ValueError):
            self.s.control({"action": "advance"})
        self.feed(b"3. Timeouts\n", prompt)
        self.assertTrue(self.s.poll(-1, 0)["step"])
        self.feed(b"4. Cleanup\npresentation_checks=PASS elapsed_ms=5\nservice_reaped=PASS\n",
                  b"DEMO_DASHBOARD_EXIT_current=0\n")
        self.assertFalse(self.s.poll(-1, 0)["step"])
        self.assertEqual(self.s.phase, "idle")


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
