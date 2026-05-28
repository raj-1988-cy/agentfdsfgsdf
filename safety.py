import os
import shlex

BLOCKED_BINARIES = {
    "rm", "shutdown", "reboot", "mkfs", "dd",
    "chmod", "chown", "kill", "pkill", "fdisk",
    "parted", "format", "wipefs", "shred",
}

SHELL_METACHARACTERS = set(";&|`$()")


def is_safe(cmd: str) -> tuple[bool, str]:
    """
    Returns (safe: bool, reason: str).

    Checks:
      1. No shell metacharacters (prevents injection/chaining)
      2. First token is not a blocked binary
    """
    for ch in SHELL_METACHARACTERS:
        if ch in cmd:
            return False, f"Shell metacharacter '{ch}' detected — possible injection"

    try:
        tokens = shlex.split(cmd)
    except ValueError as e:
        return False, f"Command parse error: {e}"

    if not tokens:
        return False, "Empty command"

    binary = os.path.basename(tokens[0])
    if binary in BLOCKED_BINARIES:
        return False, f"Blocked binary: '{binary}'"

    return True, "ok"