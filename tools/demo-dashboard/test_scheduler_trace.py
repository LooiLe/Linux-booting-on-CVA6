"""Scheduler import tests use generated records, with opt-in protected evidence."""
import csv
from hashlib import sha256
from io import StringIO
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scheduler_trace import APPROVED, BOOT_ID, CSV_FIELDS, PROVENANCE, load_trace

IDENTITY = "client_pid=8 service_pid=9 worker_tids=10,11 online_cpus=1 policy=0"
BEGIN = "sh-8 [000] ...1. 100.000000: tracing_mark_write: DEMO002_BEGIN"
END = "sh-8 [000] ...1. 100.000009: tracing_mark_write: DEMO002_END exit=0"


def switch(time, previous, follows):
    return (f"task [000] d..2. 100.{time:06}: sched_switch: prev_comm=t{previous} "
            f"prev_pid={previous} prev_prio=120 prev_state=S ==> "
            f"next_comm=t{follows} next_pid={follows} next_prio=120")


def fixture(tie=False):
    second = 2 if tie else 4
    timeline = [switch(2, 2, 10), switch(second, 10, 11), switch(6, 11, 0), switch(7, 0, 2)]
    table = StringIO()
    out = csv.writer(table)
    out.writerow(CSV_FIELDS)
    out.writerow([100000002, 100000000 + second, second - 2, 10, "t10", "Worker A", "S",
                  "display-resolution tie" if tie else "complete"])
    out.writerow([100000000 + second, 100000006, 6 - second, 11, "t11", "Worker B", "S", "complete"])
    out.writerow([100000006, 100000007, 1, 0, "t0", "Idle", "S", "complete"])
    return {
        "demo.log": "\n".join([IDENTITY, "live_worker_progress=PASS",
            "retained_jobs=0 | requesting service shutdown", "presentation_checks=PASS",
            "service_reaped=PASS", "state=done primes=25 tid=10", "state=done primes=168 tid=11",
            "state=cancelled tid=10", "state=expired tid=11"]),
        "run-manifest.txt": "\n".join([
            "Linux buildroot 7.1.10-quasar-trace fixture", "synthetic date", BOOT_ID,
            "earlycon console=ttyS0,115200n8", "clock=local [mono]", "online_cpu=0",
            "overwrite=0", "buffer_kib_per_cpu=1024", "demo_exit=0", "capture_precheck=pass",
            IDENTITY, *(key+"="+value for key, value in PROVENANCE.items())]),
        "trace-stats.txt": "entries: 6\noverrun: 0\ncommit overrun: 0\ndropped events: 0\n",
        "sched-switch-format.txt": 'name: sched_switch\nfield:pid_t prev_pid;\n'
            'field:long prev_state;\nfield:pid_t next_pid;\n'
            'print fmt: "prev_comm=%s prev_pid=%d prev_prio=%d prev_state=%s%s ==> next_comm=%s next_pid=%d next_prio=%d"\n',
        "sched-switch.txt": "\n".join(["# entries-in-buffer/entries-written: 6/6   #P:1", BEGIN, *timeline, END]),
        "cpu0-intervals.csv": table.getvalue(),
    }


def write_bundle(root, data):
    digests = {}
    data = dict(data)
    data["SHA256SUMS"] = "".join(f"{sha256(text.encode('ascii')).hexdigest()}  {name}\n"
                              for name, text in data.items() if name != "cpu0-intervals.csv")
    for name, text in data.items():
        payload = text.encode("ascii")
        (root / name).write_bytes(payload)
        digests[name] = (len(payload), sha256(payload).hexdigest())
    return digests


class SchedulerImport(unittest.TestCase):
    def load_fixture(self, data):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            return load_trace(root, write_bundle(root, data))

    def test_valid_reconstruction_and_boundaries(self):
        trace = self.load_fixture(fixture())
        self.assertEqual(trace["partial"], [2, 2])
        self.assertEqual(trace["totals"], {"worker-a": 2, "worker-b": 2, "idle": 1, "other": 0})
        self.assertEqual(trace["switches"][-1]["next"]["kind"], "other")
        self.assertEqual(trace["workers"], [10, 11])

    def test_ties_keep_original_order(self):
        trace = self.load_fixture(fixture(tie=True))
        self.assertEqual(trace["ties"], 1)
        self.assertEqual([r["next"]["pid"] for r in trace["switches"]], [10, 11, 0, 2])
        self.assertEqual(trace["totals"]["worker-a"], 0)

    def test_missing_and_corrupt_files(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            trust = write_bundle(root, fixture())
            path = root / "demo.log"
            payload = path.read_bytes()
            path.write_bytes(b"x" + payload[1:])
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                load_trace(root, trust)
            path.unlink()
            with self.assertRaises(FileNotFoundError):
                load_trace(root, trust)

    def test_semantically_invalid_evidence(self):
        mutations = [
            ("run-manifest.txt", "fit_sha256=", "missing=", "provenance"),
            ("run-manifest.txt", "online_cpu=0", "online_cpu=1", "provenance"),
            ("run-manifest.txt", BOOT_ID, "other-boot", "boot identity"),
            ("demo.log", "worker_tids=10,11", "worker_tids=10,12", "worker identities"),
            ("demo.log", "worker_tids=10,11", "worker_tids=10,10", "worker identities"),
            ("demo.log", "service_reaped=PASS", "service_reaped=FAIL", "did not pass"),
            ("sched-switch-format.txt", "name: sched_switch", "name: sched_process", "Unsupported"),
            ("sched-switch.txt", "[000]", "[001]", "CPU-0"),
            ("sched-switch.txt", "DEMO002_BEGIN", "BEGIN", "markers"),
            ("sched-switch.txt", "100.000004", "100.000001", "Backwards"),
            ("sched-switch.txt", "100.000004", "100.0000043", "Malformed"),
            ("sched-switch.txt", "prev_pid=10", "prev_pid=12", "continuity"),
            ("sched-switch.txt", "6/6", "6/7", "entry counts"),
            ("sched-switch.txt", switch(4, 10, 11), switch(2, 2, 10), "Duplicate"),
            ("trace-stats.txt", "overrun: 0", "overrun: 1", "Trace loss"),
            ("cpu0-intervals.csv", "Worker A", "Idle", "disagree"),
        ]
        for name, before, after, message in mutations:
            with self.subTest(name=name, before=before):
                data = fixture()
                data[name] = data[name].replace(before, after, 1)
                with self.assertRaisesRegex(ValueError, message):
                    self.load_fixture(data)

    def test_incomplete_or_duplicate_target_manifest(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            trust = write_bundle(root, fixture())
            path = root / "SHA256SUMS"
            lines = path.read_bytes().splitlines(keepends=True)
            for content in (b"".join(lines[1:]), b"".join(lines + [lines[0]])):
                path.write_bytes(content)
                trust[path.name] = (len(content), sha256(content).hexdigest())
                with self.assertRaisesRegex(ValueError, "manifest|checksum"):
                    load_trace(root, trust)

    def test_physical_accepted_bundle(self):
        directory = os.environ.get("DEMO002D_TRACE_BUNDLE")
        if not directory:
            self.skipTest("Set DEMO002D_TRACE_BUNDLE to the protected local evidence directory.")
        trace = load_trace(directory, APPROVED)
        self.assertEqual(trace["entries"], 495)
        self.assertEqual(len(trace["switches"]), 493)
        self.assertEqual(trace["workers"], [734, 735])
        self.assertEqual(trace["markers"][1] - trace["markers"][0], 9215126)
        self.assertEqual(trace["partial"], [9135, 6757])
        self.assertEqual(trace["totals"], {"worker-a": 992356, "worker-b": 988009,
                                           "other": 1039025, "idle": 6179844})
        self.assertEqual(sum(trace["totals"].values()), 9199234)
        self.assertEqual([sum(e["next"]["pid"] == tid for e in trace["switches"]) for tid in trace["workers"]], [121, 119])
        self.assertEqual([sum(e["prev"]["pid"] == tid for e in trace["switches"]) for tid in trace["workers"]], [121, 119])
