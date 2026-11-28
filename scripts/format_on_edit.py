import subprocess
import sys

# Format TS, TSX, CSS, and JS files silently if Prettier is installed
subprocess.run(
    ["npx", "--no-install", "prettier", "--write", "--log-level", "silent", "."],
    check=False,
)

# Format and auto-fix Python builder scripts silently
subprocess.run(["ruff", "check", "--fix", "--quiet", "."], check=False)
subprocess.run(["ruff", "format", "--quiet", "."], check=False)

sys.exit(0)
