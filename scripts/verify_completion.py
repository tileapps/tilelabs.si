import os
import shutil
import subprocess
import sys

COUNTER_FILE = "/tmp/claude_loop_count"
MAX_ITERATIONS = 6

# 1. Cap iterations to prevent runaway token burn
count = 0
if os.path.exists(COUNTER_FILE):
    with open(COUNTER_FILE) as f:
        count = int(f.read())
if count >= MAX_ITERATIONS:
    print(f"Max iterations ({MAX_ITERATIONS}) reached. Stopping for review.", file=sys.stderr)
    os.remove(COUNTER_FILE)
    sys.exit(0)

with open(COUNTER_FILE, "w") as f:
    f.write(str(count + 1))

# 2. Run TypeScript and Python checks, skipping any whose tooling is unavailable
checks = []
if os.path.exists("tsconfig.json") and os.path.exists("node_modules/.bin/tsc"):
    checks.append(["npx", "--no-install", "tsc", "--noEmit"])
else:
    print("Skipping tsc: no tsconfig.json or TypeScript not installed.", file=sys.stderr)
if shutil.which("ruff"):
    checks.append(["ruff", "check", "."])
else:
    print("Skipping ruff: not installed.", file=sys.stderr)

for cmd in checks:
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        error_output = (result.stdout + "\n" + result.stderr).strip()[-1800:]
        print(
            f"Verification failed on `{' '.join(cmd)}`:\n{error_output}",
            file=sys.stderr,
        )
        sys.exit(2)

# 3. Clean up and allow Claude to finish
if os.path.exists(COUNTER_FILE):
    os.remove(COUNTER_FILE)
sys.exit(0)
