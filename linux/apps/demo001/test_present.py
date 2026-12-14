"""Exercise the presentation interface without target hardware."""
import re
import subprocess
import sys


def run(args, **options):
    return subprocess.run([sys.argv[1], *args], text=True, capture_output=True,
                          timeout=18, **options)


def validate(output):
    assert "presentation_checks=PASS" in output, output
    assert "service_reaped=PASS" in output, output
    assert "live_worker_progress=PASS" in output, output
    assert "state=running" in output and "state=cancelled" in output, output
    assert "state=expired" in output and "retained_jobs=0" in output, output
    assert "state=done primes=25 " in output and "state=done primes=168 " in output
    for value in (5, 10, 25, 100, 500):
        assert re.search(rf"^\s*{value}\s*\|\s*\d+\s*\|\s*\d+\s*\|\s*0\s*\|\s*0\s*\|",
                         output, re.M), output
    rows = re.findall(
        r"^\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*"
        r"(\d+|unavailable)\s*\|\s*(\d+)\s*\|\s*(running|done)$", output, re.M)
    workers = {}
    for elapsed, tid, batches, delta, cpu, _, state in rows:
        last_elapsed, last_batches, last_cpu, progressed = workers.get(tid, (0, 0, 0, False))
        elapsed, batches, delta = int(elapsed), int(batches), int(delta)
        assert elapsed >= last_elapsed and batches - last_batches == delta
        if cpu != "unavailable":
            assert int(cpu) >= last_cpu
            last_cpu = int(cpu)
        workers[tid] = elapsed, batches, last_cpu, progressed or (delta > 0 and state == "running")
    assert len(workers) == 2 and all(w[3] for w in workers.values()), output


for args in (["--present", "--duration", "91"],
             ["--present", "--duration", "8", "--sample", "30"],
             ["--present", "--sample", "1"]):
    assert run(args).returncode == 2

args = ["--present", "--duration", "8", "--sample", "2"]
for options, input_text in (([], ""), (["--step"], "\n\n\n")):
    result = run([*args, *options], input=input_text)
    assert result.returncode == 0, result.stdout + result.stderr
    validate(result.stdout)
print("presentation arguments, live worker consistency, timing, jobs and reaping PASS")
