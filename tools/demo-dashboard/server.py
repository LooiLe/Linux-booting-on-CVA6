"""Local, offline CVA6 presentation dashboard."""
import argparse
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import secrets
from threading import Event, Lock, Thread
from time import monotonic
from urllib.parse import parse_qs, urlsplit

from scheduler_trace import load_trace
from telemetry import Lines, parse

ROOT = Path(__file__).resolve().parent
ELF_SHA = "5b0e0e9298f03d4555fc75f4b0b5f9e10c8b9ac2197ff897a957a771b9ae4825"
TARGET = re.compile(r"/tmp/demo-001p\.[A-Za-z0-9]{6}/demo001", re.ASCII)
ASSETS = {"/": ("index.html", "text/html"), "/style.css": ("style.css", "text/css"),
          "/app.js": ("app.js", "text/javascript"), "/replay.mjs": ("replay.mjs", "text/javascript"),
          "/vendor/d3.min.js": ("vendor/d3.min.js", "text/javascript"),
          "/scheduler": ("scheduler.html", "text/html"),
          "/trace-replay.mjs": ("trace-replay.mjs", "text/javascript"),
          "/scheduler-view.mjs": ("scheduler-view.mjs", "text/javascript"),
          "/scheduler.css": ("scheduler.css", "text/css")}


def read_replay(path):
    rows = []
    if path.stat().st_size > 2_000_000:
        raise ValueError("Replay exceeds 2 MB.")
    for line in path.read_text(encoding="utf-8").splitlines():
        item = json.loads(line)
        if (not isinstance(item, list) or len(item) != 2 or type(item[0]) is not int or
                not 0 <= item[0] <= 3_600_000 or not isinstance(item[1], str) or
                len(item[1]) > 4096 or (rows and item[0] < rows[-1][0])):
            raise ValueError("Replay requires ordered [milliseconds, line] records.")
        rows.append(item)
    if not rows:
        raise ValueError("Replay is empty.")
    return rows


def command(path, profile, marker):
    if not isinstance(path, str) or not TARGET.fullmatch(path):
        raise ValueError("Use a verified /tmp/demo-001p.XXXXXX/demo001 path.")
    options = {"default": "--present", "short": "--present --step --duration 15 --sample 6",
               "narrated": "--present --step"}
    if profile not in options:
        raise ValueError("Unknown presentation profile.")
    return (f"if printf '%s  %s\\n' {ELF_SHA} {path} | sha256sum -c -; "
            f"then printf '\\n%s\\n' 'DEMO_DASHBOARD_BEGIN_{marker}'; {path} {options[profile]}; rc=$?; "
            "else rc=125; fi; "
            f"printf '\\nDEMO_DASHBOARD_EXIT_{marker}=%s\\n' \"$rc\"\r").encode("ascii")


class Session:
    def __init__(self, port, capture_dir, replays, clock=monotonic):
        self.port_name, self.capture_dir, self.replays, self.clock = port, capture_dir, replays, clock
        self.lock = Lock()
        self.events = deque(maxlen=5000)
        self.epoch = self.cursor = 0
        self.device = None
        self.source = "disconnected"
        self.status = "Disconnected"
        self.phase = "idle"
        self.last_data = None
        self.step_until = 0
        self.started = 0
        self.deadline = 0
        self.marker = None
        self.run_began = False
        self.checks_ok = self.reaped_ok = self.run_failed = False
        self.allow_steps = False

    def reset(self):
        self.events.clear()
        self.epoch += 1
        self.cursor = 0
        self.last_data = None
        self.step_until = 0
        self.started = self.clock()
        self.run_began = False
        self.checks_ok = self.reaped_ok = self.run_failed = False
        self.allow_steps = False

    def emit(self, line, event=None):
        self.cursor += 1
        self.events.append(dict(id=self.cursor, line=line, event=event))
        self.last_data = self.clock()
        if event and event["type"] == "step":
            self.step_until = self.clock() + max(0, event["seconds"] - .75)
        elif event and event["type"] in ("stage", "checks", "reaped", "exit", "error"):
            self.step_until = 0

    def replay(self, name):
        with self.lock:
            if self.device is not None:
                raise ValueError("Disconnect the serial port before replay.")
            if name not in self.replays:
                raise ValueError("Unsupported replay selection.")
            return [dict(id=i, at=at, line=line, event=parse(line))
                    for i, (at, line) in enumerate(self.replays[name], 1)]

    def expire_run(self, now):
        if self.phase == "running" and now >= self.deadline:
            self.status, self.phase = "Run incomplete. Check the target before reconnecting.", "fault"
            self.step_until = 0

    def poll(self, epoch, after):
        with self.lock:
            now = self.clock()
            self.expire_run(now)
            reset = epoch != self.epoch or (self.events and after < self.events[0]["id"] - 1)
            return dict(epoch=self.epoch, cursor=self.cursor, reset=bool(reset),
                        events=[e for e in self.events if reset or e["id"] > after],
                        source=self.source, status=self.status, connected=self.device is not None,
                        live_enabled=bool(self.port_name), profiles=list(self.replays),
                        running=self.phase == "running", startable=self.phase == "idle",
                        step=self.phase == "running" and now < self.step_until,
                        age=None if self.last_data is None else round(now - self.last_data, 1))

    def decode_run_line(self, line):
        """Interpret only responses within the current checksum-gated frame."""
        value = line.strip()
        if value == f"DEMO_DASHBOARD_BEGIN_{self.marker}":
            if self.run_began:
                self.run_failed = True
                return parse("DEMO_DASHBOARD_PROTOCOL_ERROR")
            self.run_began = True
            return None
        match = re.fullmatch(r"DEMO_DASHBOARD_EXIT_" + self.marker + r"=(0|[1-9][0-9]{0,2})", value)
        if match:
            code = int(match[1])
            if code > 255:
                return None
            if not self.run_began and code == 125:
                self.status, self.phase = "Target executable checksum failed.", "fault"
                return dict(type="exit", code=code)
            if not self.run_began or code == 0 and (self.run_failed or not (self.checks_ok and self.reaped_ok)):
                self.status, self.phase = "Run incomplete. Valid completion evidence missing.", "fault"
                return parse("DEMO_DASHBOARD_PROTOCOL_ERROR")
            self.status = f"Target exited with status {code}"
            self.phase = "idle" if code == 0 else "fault"
            return dict(type="exit", code=code)
        if not self.run_began or value == "DEMO_DASHBOARD_CHECKSUM_FAILED":
            return None
        event = parse(line)
        if event is None or event["type"] == "exit":
            return None
        kind = event["type"]
        if kind == "step" and (not self.allow_steps or self.run_failed):
            return None
        if kind == "checks":
            self.checks_ok = event["ok"]
        if kind == "reaped":
            self.reaped_ok = event["ok"]
        if kind == "error" or kind in ("checks", "reaped") and not event["ok"]:
            self.run_failed = True
        return event

    def read_serial(self, device, stopped, base):
        framer = Lines()
        replay = None
        capture_epoch = None
        try:
            with base.with_suffix(".bin").open("xb") as raw:
                while not stopped.is_set():
                    data = device.read(512)
                    if not data:
                        continue
                    raw.write(data)
                    raw.flush()
                    for line in framer.feed(data):
                        with self.lock:
                            if self.device is not device:
                                return
                            self.expire_run(self.clock())
                            if self.phase != "running":
                                continue
                            if capture_epoch != self.epoch:
                                if replay:
                                    replay.close()
                                replay = base.with_name(f"{base.name}-run-{self.epoch}.jsonl").open("x", encoding="utf-8")
                                capture_epoch = self.epoch
                            event = self.decode_run_line(line)
                            if event and event["type"] == "exit":
                                replay_line = f"DEMO_DASHBOARD_EXIT={event['code']}"
                            elif event and event.get("message") == "DEMO_DASHBOARD_PROTOCOL_ERROR":
                                replay_line = event["message"]
                            else:
                                replay_line = line
                            # Do not reintroduce unframed protocol-looking lines on JSONL replay.
                            if event is not None or parse(line) is None:
                                replay.write(json.dumps([int((self.clock()-self.started)*1000), replay_line])+"\n")
                                replay.flush()
                            self.emit(line, event)
        except (OSError, ValueError) as error:
            with self.lock:
                if self.device is device:
                    self.status = f"Serial or capture interrupted: {error}"
                    self.device, self.phase = None, "idle"
                    self.step_until = 0
                    device.close()
        finally:
            if replay:
                replay.close()

    def connect(self):
        if not self.port_name or self.device is not None:
            raise ValueError("Live serial is unavailable or already connected.")
        try:
            import serial
        except ImportError as error:
            raise ValueError("Install the pinned PySerial dependency for live access.") from error
        self.capture_dir.mkdir(parents=True, exist_ok=True)
        base = self.capture_dir / ("uart-" + secrets.token_hex(8))
        device = serial.Serial(port=None, baudrate=115200, bytesize=8,
                               parity="N", stopbits=1, timeout=.2, write_timeout=1,
                               xonxoff=False, rtscts=False, dsrdtr=False, exclusive=True)
        device.dtr = device.rts = False
        device.port = self.port_name
        device.open()
        self.reset()
        self.device, self.source, self.phase = device, "live", "idle"
        self.status = f"{self.port_name} open. Verify the shell before starting."
        self.stopped = Event()
        Thread(target=self.read_serial, args=(device, self.stopped, base), daemon=True).start()

    def close(self):
        if self.device is not None:
            device, self.device = self.device, None
            self.stopped.set()
            device.close()
            self.status = ("Disconnected during the run. Target state unknown."
                           if self.phase == "running" else "Disconnected")
            self.phase = "idle"
            self.step_until = 0

    def write(self, data):
        try:
            if self.device.write(data) != len(data):
                raise OSError("Partial serial write.")
        except OSError:
            self.status, self.phase = "Serial write failed. Check the target shell.", "fault"
            self.step_until = 0
            raise

    def control(self, body):
        if not isinstance(body, dict):
            raise ValueError("Expected an action object.")
        with self.lock:
            action = body.get("action")
            if action == "connect":
                self.connect()
            elif action == "disconnect":
                self.close()
            elif action == "start":
                if self.device is None or self.phase != "idle" or body.get("confirmed") is not True:
                    raise ValueError("Connect and confirm an authorized, idle target shell first.")
                marker = secrets.token_hex(8)
                payload = command(body.get("path"), body.get("profile"), marker)
                self.reset()
                self.allow_steps = body["profile"] in ("short", "narrated")
                self.marker, self.phase, self.status = marker, "running", "Awaiting target telemetry"
                self.deadline = self.clock() + 120
                self.write(payload)
            elif action == "advance":
                now = self.clock()
                self.expire_run(now)
                if self.phase != "running" or now >= self.step_until:
                    raise ValueError("The target is not waiting at a step prompt.")
                self.write(b"\r")
                self.step_until = 0
            else:
                raise ValueError("Unknown action.")


def handler(session, port, scheduler_trace=None):
    hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def reply(self, status, content, mime="application/json"):
            self.send_response(status)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(content)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Security-Policy",
                             "default-src 'self'; style-src 'self'; script-src 'self'; frame-ancestors 'none'; base-uri 'none'")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(content)

        def json_reply(self, status, body):
            self.reply(status, json.dumps(body).encode())

        def do_GET(self):
            if self.headers.get("Host") not in hosts:
                return self.json_reply(403, {"error": "Loopback host required."})
            u = urlsplit(self.path)
            if u.path == "/api/state":
                params = parse_qs(u.query)
                try:
                    epoch = int(params.get("epoch", ["-1"])[0])
                    after = int(params.get("after", ["0"])[0])
                except ValueError:
                    return self.json_reply(400, {"error": "Invalid cursor."})
                state = session.poll(epoch, after)
                state["schedulerTrace"] = scheduler_trace is not None
                return self.json_reply(200, state)
            if u.path == "/api/scheduler-trace":
                if scheduler_trace is None:
                    return self.json_reply(404, {"error": "No approved scheduler replay loaded."})
                if u.query:
                    return self.json_reply(400, {"error": "Scheduler replay takes no parameters."})
                return self.json_reply(200, scheduler_trace)
            if u.path == "/api/replay":
                name = parse_qs(u.query).get("source", [""])[0]
                try:
                    return self.json_reply(200, session.replay(name))
                except ValueError as error:
                    return self.json_reply(400, {"error": str(error)})
            if u.path in ASSETS:
                name, mime = ASSETS[u.path]
                return self.reply(200, (ROOT/"web"/name).read_bytes(), mime+"; charset=utf-8")
            return self.json_reply(404, {"error": "Unknown route."})

        def do_POST(self):
            if (self.path != "/api/control" or self.headers.get("Host") not in hosts or
                    self.headers.get("Origin") != "http://" + self.headers["Host"] or
                    self.headers.get_content_type() != "application/json"):
                return self.json_reply(403, {"error": "Same-origin operator request required."})
            try:
                length = int(self.headers.get("Content-Length", 0))
                if not 0 < length <= 2048:
                    raise ValueError("Invalid body length.")
                self.connection.settimeout(2)
                body = self.rfile.read(length)
                session.control(json.loads(body))
            except (ValueError, OSError, TypeError) as error:
                return self.json_reply(400, {"error": str(error)})
            return self.json_reply(200, {"ok": True})
    return Handler


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--serial-port", help="Enable opt-in live controls for this COM port")
    parser.add_argument("--recording", type=Path, help="Approved local dashboard JSONL recording")
    parser.add_argument("--capture-dir", type=Path,
                        default=Path.home()/".cva6-dashboard"/"captures")
    parser.add_argument("--scheduler-trace", type=Path, help="Approved local DEMO-002D scheduler bundle")
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535:
        parser.error("Use a port from 1024 to 65535.")
    if args.serial_port and not re.fullmatch(r"COM[1-9]\d{0,2}", args.serial_port, re.I):
        parser.error("Specify a Windows COM port, e.g. COM3.")
    replays = {name: read_replay(ROOT/"fixtures"/(name+".jsonl"))
               for name in ("synthetic", "documented")}
    if args.recording:
        replays["recorded"] = read_replay(args.recording)
    scheduler_trace = None
    if args.scheduler_trace:
        try:
            scheduler_trace = load_trace(args.scheduler_trace)
        except (OSError, ValueError) as error:
            parser.error(f"Scheduler replay rejected: {error}")
    session = Session(args.serial_port, args.capture_dir, replays)
    with ThreadingHTTPServer(("127.0.0.1", args.port), handler(session, args.port, scheduler_trace)) as http:
        print(f"CVA6 dashboard at http://127.0.0.1:{args.port}", flush=True)
        try:
            http.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            with session.lock:
                session.close()


if __name__ == "__main__":
    main()
