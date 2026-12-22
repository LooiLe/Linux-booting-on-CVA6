"""Parse the existing DEMO-001P and legacy --demo ASCII output."""
import re


class Lines:
    """Split LF/CRLF serial bytes, discarding oversized or unfinished lines."""
    def __init__(self):
        self.pending = bytearray()
        self.discard = False

    def feed(self, data):
        for byte in data:
            if byte == 10:
                if not self.discard:
                    yield self.pending.rstrip(b"\r").decode("utf-8", errors="replace")
                self.reset()
            elif not self.discard:
                if len(self.pending) < 4096:
                    self.pending.append(byte)
                else:
                    self.pending.clear()
                    self.discard = True

    def reset(self):
        self.pending.clear()
        self.discard = False


NUM = r"([0-9]{1,12})"
STATE = r"(queued|running|done|expired|cancelled)"
OPTIONAL = r"(\d{1,12}|unavailable)"
WORK = re.compile(r"\s*\|\s*".join([NUM] * 3 + [OPTIONAL] * 3 + [STATE]))
POLL = re.compile(r"\s*\|\s*".join([NUM, NUM, r"(-?\d{1,12})", r"(-?\d{1,4})", NUM, NUM]))
COUNTER = r"(?:unavailable|(\d{1,12})->(\d{1,12})\s*\(\+(\d{1,12})\))"


def parse(line):
    line = line.strip()
    if m := re.fullmatch(r"Linux (\S+) \| (\S+) \| CPUs online: (-?\d+)(?: \| .*)?", line):
        release, arch, cpus = m.groups()
        return dict(type="platform", release=release, arch=arch, cpus=int(cpus) if int(cpus) > 0 else None)
    if m := re.fullmatch(r"client_pid=(\d+) service_pid=(\d+) worker_tids=(\d+),(\d+) online_cpus=(-?\d+) policy=(-?\d+)", line):
        c, s, a, b, cpus, policy = map(int, m.groups())
        return dict(type="identity", client=c, service=s, tids=[a, b],
                    cpus=cpus if cpus > 0 else None, policy=policy if policy >= 0 else None)
    if m := re.fullmatch(r"Client (\d+) \| Service (\d+) \| Workers (\d+), (\d+)", line):
        c, s, a, b = map(int, m.groups())
        return dict(type="identity", client=c, service=s, tids=[a, b])
    if m := re.fullmatch(r"Scheduling policy IDs: client (-?\d+), service (-?\d+) \(0 = SCHED_OTHER\)", line):
        return dict(type="policy", client=int(m[1]), service=int(m[2]))
    if m := re.fullmatch(r"([1-4])\. ([^\r\n]{1,120})", line):
        return dict(type="stage", stage=int(m[1]), title=m[2])
    if m := re.fullmatch(r"request\s+(SUBMIT|STATUS|CANCEL|INFO|LIVE|COLLECT)\s+arg1=(\d+) arg2=(\d+)", line):
        return dict(type="request", operation=m[1], arg1=int(m[2]), arg2=int(m[3]))
    if m := re.fullmatch(r"response\s+(SUBMIT|STATUS|CANCEL|INFO|LIVE|COLLECT)\s+rc=(-?\d+) round_trip_us=(\d+)", line):
        return dict(type="response", operation=m[1], rc=int(m[2]), rtt=int(m[3]))
    if m := WORK.fullmatch(line):
        elapsed, tid, batches, delta, cpu, rtt, state = m.groups()
        if delta != "unavailable" and int(delta) > int(batches):
            return None
        return dict(type="worker", elapsed=int(elapsed), tid=int(tid), batches=int(batches),
                    delta=None if delta == "unavailable" else int(delta),
                    cpu=None if cpu == "unavailable" else int(cpu),
                    rtt=None if rtt == "unavailable" else int(rtt), state=state)
    if m := re.fullmatch(r"TID (\d+) voluntary "+COUNTER+r"  involuntary "+COUNTER, line):
        values=[]
        for a,b,d in (m.groups()[1:4],m.groups()[4:7]):
            values.append(int(d) if d is not None and int(b)-int(a)==int(d) else None)
        return dict(type="switches", tid=int(m[1]), voluntary=values[0], involuntary=values[1])
    if m := POLL.fullmatch(line):
        requested, elapsed, overshoot, rc, flags, eintr = map(int, m.groups())
        if requested not in (5, 10, 25, 100, 500) or overshoot != elapsed - 1000 * requested:
            return None
        return dict(type="poll", requested=requested, elapsed=elapsed, overshoot=overshoot,
                    rc=rc, flags=flags, eintr=eintr)
    if m := re.fullmatch(r"kernel_wait requested_ms=(\d+) elapsed_us=(\d+) poll_rc=(-?\d+) revents=(\d+) eintr=(\d+)", line):
        requested, elapsed, rc, flags, eintr = map(int, m.groups())
        return dict(type="poll", requested=requested, elapsed=elapsed,
                    overshoot=elapsed-1000*requested, rc=rc, flags=flags, eintr=eintr)
    if m := re.fullmatch(r"(?:collected )?job=(\d+) state="+STATE+r" (?:primes|count)=(\d+)(?:.*)", line):
        return dict(type="job", job=int(m[1]), state=m[2], primes=int(m[3]))
    if m := re.fullmatch(r"job=(\d+) state="+STATE+r" while another job is retained", line):
        return dict(type="job", job=int(m[1]), state=m[2], primes=None)
    if m := re.fullmatch(r"(?:4\. Cleanup \| )?retained_jobs=(\d+)(?: \| requesting service shutdown)?", line):
        return dict(type="queue", retained=int(m[1]))
    if m := re.fullmatch(r"presentation_checks=(PASS|FAIL) elapsed_ms=(\d+)", line):
        return dict(type="checks", ok=m[1]=="PASS", elapsed=int(m[2]))
    if line == "functional_checks=PASS retained_jobs=0":
        return dict(type="checks", ok=True, elapsed=None)
    if m := re.fullmatch(r"service_reaped=(PASS|FAIL)", line):
        return dict(type="reaped", ok=m[1]=="PASS")
    if m := re.fullmatch(r"DEMO_DASHBOARD_EXIT=(\d{1,3})", line):
        return dict(type="exit", code=int(m[1]))
    if m := re.fullmatch(r"Enter to advance, or auto-advance in (\d+) s\.", line):
        return dict(type="step", seconds=int(m[1]))
    if line in ("DEMO_DASHBOARD_CHECKSUM_FAILED", "DEMO_DASHBOARD_PROTOCOL_ERROR") or line.startswith((
            "IPC failed ", "Live sample exceeded ", "Running status was not captured",
            "live_worker_progress=INCONCLUSIVE")):
        return dict(type="error", message=line)
    return None
