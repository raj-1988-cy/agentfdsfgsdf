# """
# password_manager.py

# Handles sudo/SSH password resolution at agent startup.

# Priority order:
#   1. SSH_PASS already set in .env           → use it silently
#   2. SSH_PASS not set, SSH_KEY used         → no password needed for SSH,
#                                               but prompt for sudo password separately
#   3. Nothing set                            → prompt for both SSH and sudo passwords

# The password is stored ONLY in this module's runtime variable.
# It is NEVER sent to the AI, never logged, never written to disk.
# """

# import getpass
# from typing import Optional

# # Runtime-only storage — not from config, not from .env after startup
# _sudo_password: Optional[str] = None
# _ssh_password:  Optional[str] = None


# def collect_passwords(
#     ssh_user: str,
#     ssh_host: str,
#     ssh_pass_from_env: Optional[str],
#     ssh_key_from_env:  Optional[str],
# ) -> tuple[Optional[str], Optional[str]]:
#     """
#     Collect SSH and sudo passwords at startup.

#     Returns:
#         (ssh_password, sudo_password)

#     Both can be None if key-based auth is used and sudo is passwordless.
#     """
#     global _ssh_password, _sudo_password

#     print()
#     print("─" * 45)
#     print("  Password Setup")
#     print("─" * 45)

#     # ── SSH password ─────────────────────────────────────────────────────────
#     if ssh_pass_from_env:
#         _ssh_password = ssh_pass_from_env
#         print(f"  SSH password   : loaded from .env")
#     elif ssh_key_from_env:
#         _ssh_password = None
#         print(f"  SSH auth       : key-based ({ssh_key_from_env})")
#     else:
#         print(f"  SSH password required for {ssh_user}@{ssh_host}")
#         _ssh_password = _prompt_password("  Enter SSH password: ")

#     # ── Sudo password ─────────────────────────────────────────────────────────
#     print()
#     print("  Sudo password is used locally for privileged commands.")
#     print("  It is NEVER sent to the AI — only injected into SSH stdin.")
#     print()

#     choice = input("  Use same password for sudo? [yes / no / skip]: ").strip().lower()

#     if choice in ("yes", "y"):
#         _sudo_password = _ssh_password
#         print("  Sudo password  : same as SSH password")

#     elif choice in ("no", "n"):
#         _sudo_password = _prompt_password("  Enter sudo password: ")

#     else:
#         _sudo_password = None
#         print("  Sudo password  : not set (sudo commands may fail if password required)")

#     print("─" * 45)
#     print()
#     return _ssh_password, _sudo_password


# def _prompt_password(prompt: str) -> Optional[str]:
#     """Prompt for a password with hidden input. Returns None if left blank."""
#     try:
#         pwd = getpass.getpass(prompt)
#         return pwd if pwd.strip() else None
#     except (EOFError, KeyboardInterrupt):
#         print("\n[WARN] No password entered.")
#         return None


# def get_sudo_password() -> Optional[str]:
#     """Return the stored sudo password. Called by ssh_client.py at execution time."""
#     return _sudo_password


# def get_ssh_password() -> Optional[str]:
#     """Return the stored SSH password. Called by ssh_client.py at connect time."""
#     return _ssh_password