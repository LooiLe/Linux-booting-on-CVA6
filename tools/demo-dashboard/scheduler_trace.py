"""Validate the approved, local DEMO-002D scheduler bundle before serving it."""
import csv
from hashlib import sha256
from io import StringIO
from pathlib import Path
import re
import stat

# Independently accepted Stage D inventory. Bundle checksums alone do not establish provenance.
APPROVED = {
    "demo.log": (3557, "d012ecbb5782c02b76bc4d9afb5b4f1a5d0a953701a6f1d0ba95588ad307debc"),
    "sched-switch.txt": (85950, "bb7025094d987bdbbb6a310e0ce1e5449ab111ecdbc5d8b92d9b598eafa8ee3f"),
    "trace-stats.txt": (139, "d72230d7f82621fc90a83a2433384e3949324a900d741a9a19cee77e89d715e9"),
    "sched-switch-format.txt": (1487, "e2189cb630b9184fc35983f4bdc50dfd92adee7e11ef1d9b28818bcbff488f6d"),
    "run-manifest.txt": (716, "9d78e81529aa4c5a735fe07d4d7c860967e0c0020f51de1c8f653cafbb870e73"),
    "SHA256SUMS": (413, "de748101ca10c6de2ec48697d3b262b964e8c1f02255569facfc59dec85e5f79"),
    "cpu0-intervals.csv": (29144, "fcc068a01401d2525a8a8936582658b32d783afa57dae8ba450aaf2b4aee2655"),
}
PROVENANCE = {
    "fit_sha256": "97b27b1dc16cd2122084bdf3574deff72998fe0abf0f7a89d2b30b7dfbb2acb2",
    "config_sha256": "0b4880cd96cb9d056fd21ac78a5b926b7334a0c88a4f2b6b4aa71d5249b1ff34",
    "elf_sha256": "5b0e0e9298f03d4555fc75f4b0b5f9e10c8b9ac2197ff897a957a771b9ae4825",
    "command": "/tmp/demo-001p.9iQKc9/demo001 --present --duration 8 --sample 2",
}
BOOT_ID = "de59820e-4214-465a-9156-07482ff11218"
KERNEL = "7.1.10-quasar-trace"
MAX_BYTES = 1_000_000
MAX_EVENTS = 20_000
MAX_TICK = 2**53 - 1
IDENTITY = re.compile(r"^client_pid=[1-9]\d* service_pid=[1-9]\d* worker_tids=([1-9]\d*),([1-9]\d*) online_cpus=1 policy=\d+$", re.M)
EVENT = re.compile(r"\s*.+?\s+\[(\d{3})\]\s+\S+\s+(\d{1,10})\.(\d{6}): (\w+): (.+)")
SWITCH = re.compile(r"prev_comm=(.{1,64}?) prev_pid=(\d{1,10}) prev_prio=\d+ prev_state=([A-Za-z|+]+) ==> next_comm=(.{1,64}?) next_pid=(\d{1,10}) next_prio=\d+")
CSV_FIELDS = ("start_monotonic_us", "end_monotonic_us", "displayed_delta_us", "tid",
              "task", "category", "state_at_switch_out", "interval_status")
CATEGORY = {"worker-a": "Worker A", "worker-b": "Worker B", "other": "Other", "idle": "Idle"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_bundle(directory, approved):
    directory = Path(directory)
    require(not str(directory).startswith(("\\\\", "//")), "Expected a local trace directory.")
    base = directory.resolve(strict=True)
    require(not str(base).startswith(("\\\\", "//")), "Expected a local trace directory.")
    require(base.is_dir() and not directory.is_symlink(), "Expected a local trace directory.")
    require(set(approved) == set(APPROVED), "Incomplete trusted trace inventory.")
    data = {}
    for name, (size, digest) in approved.items():
        path = base / name
        metadata = path.lstat()
        require(stat.S_ISREG(metadata.st_mode) and path.resolve(strict=True) == path and
                not getattr(metadata, "st_file_attributes", 0) & 0x400,
                f"Expected a regular bundle file: {name}.")
        require(0 < size <= MAX_BYTES and metadata.st_size == size, f"Incorrect size: {name}.")
        with path.open("rb") as stream:
            payload = stream.read(size + 1)
        require(len(payload) == size and sha256(payload).hexdigest() == digest,
                f"Incorrect approved SHA-256: {name}.")
        value = payload.decode("ascii")
        require(all(len(line) <= 4096 for line in value.splitlines()), f"Overlong row: {name}.")
        data[name] = value

    internal = {}
    for line in data["SHA256SUMS"].splitlines():
        entry = re.fullmatch(r"([0-9a-f]{64})  ([\w.-]+)", line)
        require(entry and entry[2] not in internal, "Invalid or duplicate checksum entry.")
        internal[entry[2]] = entry[1]
    names = set(APPROVED) - {"SHA256SUMS", "cpu0-intervals.csv"}
    require(internal == {name: approved[name][1] for name in names},
            "Bundle checksum manifest is incomplete or inconsistent.")
    return data


def pairs(lines, delimiter):
    result = {}
    for line in lines:
        key, sep, value = line.partition(delimiter)
        require(sep and key not in result, "Invalid or duplicate metadata entry.")
        result[key] = value.strip()
    return result


def check_provenance(data):
    demo, manifest = data["demo.log"], data["run-manifest.txt"]
    lines = manifest.splitlines()
    require(len(lines) >= 5 and lines[0].startswith(f"Linux buildroot {KERNEL} ") and
            lines[2] == BOOT_ID and lines[3] == "earlycon console=ttyS0,115200n8",
            "Wrong kernel, boot identity or command line.")
    identities = [list(map(int, match.groups())) for match in IDENTITY.finditer(demo)]
    recorded = [list(map(int, match.groups())) for match in IDENTITY.finditer(manifest)]
    require(len(identities) == 1 and identities == recorded and
            len(set(identities[0])) == 2 and max(identities[0]) < 2**31,
            "Missing or inconsistent same-run worker identities.")
    expected = ("live_worker_progress=PASS", "retained_jobs=0 | requesting service shutdown",
                "presentation_checks=PASS", "service_reaped=PASS",
                "state=done primes=25 ", "state=done primes=168 ", "state=cancelled ", "state=expired ")
    require(all(item in demo for item in expected), "The same-run application did not pass.")
    metadata = pairs([line for line in lines[4:] if not IDENTITY.fullmatch(line)], "=")
    require(all(metadata.get(key) == value for key, value in PROVENANCE.items()) and
            metadata.get("online_cpu") == "0" and metadata.get("overwrite") == "0" and
            "[mono]" in metadata.get("clock", "").split() and
            metadata.get("demo_exit") == "0" and metadata.get("capture_precheck") == "pass",
            "Missing or inconsistent run provenance.")
    buffer = metadata.get("buffer_kib_per_cpu", "")
    require(re.fullmatch(r"\d{1,5}", buffer) and int(buffer) >= 1024, "Invalid trace buffer.")
    event_format = data["sched-switch-format.txt"]
    require(event_format.startswith("name: sched_switch\n") and
            all(f" {field};" in event_format for field in ("prev_pid", "prev_state", "next_pid")) and
            'print fmt: "prev_comm=%s prev_pid=%d prev_prio=%d prev_state=%s%s ==> next_comm=%s next_pid=%d next_prio=%d"' in event_format,
            "Unsupported sched_switch format.")
    return identities[0], int(buffer)


def read_events(trace, workers):
    transitions, markers = [], []
    last_stamp, count = -1, 0
    seen = set()
    for line in trace.splitlines():
        if not line or line.startswith("#"):
            continue
        count += 1
        event = EVENT.fullmatch(line)
        require(event and event[1] == "000" and count <= MAX_EVENTS, "Malformed or non-CPU-0 trace event.")
        stamp = int(event[2]) * 1_000_000 + int(event[3])
        require(last_stamp <= stamp <= MAX_TICK, "Backwards or out-of-range timestamp.")
        last_stamp = stamp
        if event[4] == "tracing_mark_write":
            markers.append((count, stamp, event[5]))
            continue
        switch = SWITCH.fullmatch(event[5]) if event[4] == "sched_switch" else None
        require(switch, "Malformed or unsupported switch payload.")
        prev, prev_pid, state, nxt, next_pid = switch.groups()
        prev_pid, next_pid = int(prev_pid), int(next_pid)
        require(max(prev_pid, next_pid) < 2**31 and all(name.isprintable() for name in (prev, nxt)),
                "Invalid task identity.")
        key = (stamp, prev_pid, next_pid, prev, nxt, state)
        require(key not in seen, "Duplicate switch record.")
        seen.add(key)
        require(not transitions or transitions[-1]["next"]["pid"] == prev_pid, "Broken PID continuity.")
        kind = "worker-a" if next_pid == workers[0] else "worker-b" if next_pid == workers[1] else "idle" if next_pid == 0 else "other"
        transitions.append({"us": stamp, "prev": {"pid": prev_pid, "name": prev, "state": state},
                            "next": {"pid": next_pid, "name": nxt, "kind": kind}})
    require(len(markers) == 2 and len(transitions) >= 2 and
            markers[0][0] == 1 and markers[0][2] == "DEMO002_BEGIN" and
            markers[1][0] == count and markers[1][2] == "DEMO002_END exit=0" and
            markers[0][1] < markers[1][1], "Missing or incorrectly ordered trace markers.")
    require(all(any(event["prev"]["pid"] == tid for event in transitions) and
                any(event["next"]["pid"] == tid for event in transitions) for tid in workers),
            "A worker did not switch in and out.")
    return transitions, [marker[1] for marker in markers], count


def load_trace(directory, approved=APPROVED):
    """Return the normalized model after all file and semantic checks pass."""
    data = read_bundle(directory, approved)
    workers, buffer = check_provenance(data)
    switches, markers, count = read_events(data["sched-switch.txt"], workers)
    stats = pairs(data["trace-stats.txt"].splitlines(), ":")
    losses = {key: stats.get(key) for key in ("overrun", "commit overrun", "dropped events")}
    require(all(value == "0" for value in losses.values()), "Trace loss or missing loss statistics.")
    header = re.findall(r"^# entries-in-buffer/entries-written: (\d+)/(\d+)\s+#P:1$", data["sched-switch.txt"], re.M)
    require(header == [(str(count), str(count))] and stats.get("entries") == str(count),
            "Inconsistent trace entry counts.")

    totals = dict.fromkeys(CATEGORY, 0)
    csv_rows = [list(CSV_FIELDS)]
    ties = 0
    for first, second in zip(switches, switches[1:]):
        start, end = first["us"], second["us"]
        task = first["next"]
        delta = end - start
        totals[task["kind"]] += delta
        ties += delta == 0
        csv_rows.append([str(start), str(end), str(delta), str(task["pid"]), task["name"],
                         CATEGORY[task["kind"]], second["prev"]["state"],
                         "complete" if delta else "display-resolution tie"])
    require(list(csv.reader(StringIO(data["cpu0-intervals.csv"]))) == csv_rows,
            "Reconstructed intervals disagree with the accepted CSV.")
    return {"version": 1, "experiment": "DEMO-002D", "kernel": KERNEL, "clock": "mono",
            "cpu": 0, "workers": workers, "bufferKiB": buffer, "entries": count,
            "markers": markers, "switches": switches, "totals": totals, "ties": ties,
            "partial": [switches[0]["us"] - markers[0], markers[1] - switches[-1]["us"]],
            "loss": {key: int(value) for key, value in losses.items()},
            "traceSha256": approved["sched-switch.txt"][1],
            "provenance": {key: PROVENANCE[key] for key in ("fit_sha256", "config_sha256", "elf_sha256")}}
