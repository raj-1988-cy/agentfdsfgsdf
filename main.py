import cmd

from tasks import detect_task
from ai_engine import get_ai_command
from safety import is_safe
from ssh_client import get_ssh, run_in_dir, fetch_home_dir
from directory_tracker import update_directory
from config import SSH_HOST, SSH_USER


# def approval_loop(cmd: str) -> str | None:
#     """
#     Show the proposed command and ask the user to approve, cancel.
#     Returns the final command string, or None if cancelled.
#     Re-runs the safety check on edited commands before accepting.
#     """
#     while True:
#         try:
#             action = input("\nRun this? [yes / no / edit: <cmd>] : ").strip()
#         except (EOFError, KeyboardInterrupt):
#             return None

#         if action.lower() in ("yes", "y"):
#             return cmd

#         if action.lower() in ("no", "n"):
#             print("Cancelled.\n")
#             return None

#         if action.lower().startswith("edit:"):
#             edited = action[5:].strip()
#             if not edited:
#                 print("[WARN] Empty edit — try again.")
#                 continue
#             safe, reason = is_safe(edited)
#             if not safe:
#                 print(f"[BLOCKED] Edited command is unsafe: {reason}")
#                 continue
#             return edited

#         print("[WARN] Type  yes,  no,  or  edit: <command>")


# def main() -> None:
#     print("DevOps AI Agent")
#     print("=" * 40)
#     print(f"Connecting to {SSH_HOST} as {SSH_USER} ...")

#     # Establish SSH connection early so we fail fast on bad credentials
#     try:
#         get_ssh()
#         print("SSH connected.\n")
#     except Exception as e:
#         print(f"[FATAL] Cannot connect to SSH host: {e}")
#         return

#     current_dir = fetch_home_dir()
#     print(f"Working directory: {current_dir}\n")

#     while True:
#         # ── Input 
#         try:
#             user_input = input("You: ").strip()
#         except (EOFError, KeyboardInterrupt):
#             print("\nGoodbye!")
#             break

#         if not user_input:
#             continue
#         if user_input.lower() in ("exit", "quit"):
#             print("Goodbye!")
#             break

#         # ── Step 1: Task detection 
#         cmd = detect_task(user_input)
#         source = "TASK"

#         # ── Step 2: AI fallback 
#         if not cmd:
#             print("(asking AI...)")
#             cmd = get_ai_command(user_input)
#             source = "AI"

#         if not cmd:
#             print("[ERROR] Could not generate a command. Please rephrase.\n")
#             continue

#         print(f"\nSource  : {source}")
#         print(f"Command : {cmd}")

#         # ── Step 3: Safety check 
#         safe, reason = is_safe(cmd)
#         if not safe:
#             print(f"[BLOCKED] {reason}\n")
#             continue

#         # ── Step 4: Human approval gate 
#         final_cmd = approval_loop(cmd)
#         if not final_cmd:
#             continue

#         # ── Step 5: Remote execution 
#         print(f"\nDirectory : {current_dir}")
#         output, success = run_in_dir(final_cmd, current_dir)

#         # ── Step 6: Update directory (only on successful cd) 
#         if success and final_cmd.strip().startswith("cd"):
#             current_dir = update_directory(final_cmd, current_dir)

#         status = "Output" if success else "Error"
#         print(f"\n{status}:\n{output}\n")


# if __name__ == "__main__":
#     main()




# """
# DevOps AI Agent — main entry point.

# Supports two targets:
#   linux   — RHEL/Linux server over SSH        (uses linux/ modules)
#   windows — Windows Server over WinRM/PS      (uses windows/ modules)

# Project layout:
#   main.py                         ← this file (orchestration loop)
#   config.py                       ← Linux SSH env vars
#   prompt_loader.py                ← loads prompt.md
#   safety.py                       ← Linux command safety
#   tasks.py                        ← Linux predefined tasks
#   ai_engine.py                    ← AI → Linux command
#   ssh_client.py                   ← SSH connect + exec
#   directory_tracker.py            ← Linux cd tracking
#   prompt.md                       ← Linux AI system prompt

#   windows/
#     __init__.py
#     win_config.py                 ← Windows WinRM env vars
#     win_prompt_loader.py          ← loads windows/win_prompt.md
#     win_safety.py                 ← PowerShell safety check
#     win_tasks.py                  ← Windows predefined tasks
#     win_ai_engine.py              ← AI → PowerShell command
#     win_executor.py               ← WinRM connect + exec
#     win_directory_tracker.py      ← Windows cd tracking
#     win_prompt.md                 ← Windows AI system prompt
# """

# import sys


# # ── OS selection ─────────────────────────────────────────────────────────────

# def pick_os() -> str:
#     """Ask the user which target OS to connect to."""
#     print("=" * 45)
#     print("  DevOps AI Agent")
#     print("=" * 45)
#     print("  [1] Linux  (RHEL / SSH)")
#     print("  [2] Windows (PowerShell / WinRM)")
#     print("=" * 45)

#     while True:
#         try:
#             choice = input("Select target OS [1/2]: ").strip()
#         except (EOFError, KeyboardInterrupt):
#             print("\nGoodbye!")
#             sys.exit(0)

#         if choice == "1":
#             return "linux"
#         if choice == "2":
#             return "windows"
#         print("[WARN] Enter 1 for Linux or 2 for Windows.")


# # ── Shared approval gate ─────────────────────────────────────────────────────

# def approval_loop(cmd: str, safety_fn) -> str | None:
#     """
#     Show proposed command, ask user to approve / cancel / edit.
#     Re-runs safety check on edited commands.
#     Returns final command or None if cancelled.
#     """
#     while True:
#         try:
#             action = input("\nRun this? [yes / no / edit: <cmd>] : ").strip()
#         except (EOFError, KeyboardInterrupt):
#             return None

#         if action.lower() in ("yes", "y"):
#             return cmd

#         if action.lower() in ("no", "n"):
#             print("Cancelled.\n")
#             return None

#         if action.lower().startswith("edit:"):
#             edited = action[5:].strip()
#             if not edited:
#                 print("[WARN] Empty edit — try again.")
#                 continue
#             safe, reason = safety_fn(edited)
#             if not safe:
#                 print(f"[BLOCKED] Edited command is unsafe: {reason}")
#                 continue
#             return edited

#         print("[WARN] Type  yes,  no,  or  edit: <command>")


# # ── Linux agent loop ─────────────────────────────────────────────────────────

# def run_linux() -> None:
#     from tasks            import detect_task
#     from ai_engine        import get_ai_command
#     from safety           import is_safe
#     from ssh_client       import get_ssh, run_in_dir, fetch_home_dir
#     from directory_tracker import update_directory
#     from config           import SSH_HOST, SSH_USER

#     print(f"\n[Linux] Connecting to {SSH_HOST} as {SSH_USER} ...")
#     try:
#         get_ssh()
#         print("[Linux] SSH connected.\n")
#     except Exception as e:
#         print(e)
#         return

#     current_dir = fetch_home_dir()
#     print(f"Working directory: {current_dir}\n")

#     while True:
#         try:
#             user_input = input("You: ").strip()
#         except (EOFError, KeyboardInterrupt):
#             print("\nGoodbye!")
#             break

#         if not user_input:
#             continue
#         if user_input.lower() in ("exit", "quit"):
#             print("Goodbye!")
#             break

#         # Step 1: task detection
#         cmd    = detect_task(user_input)
#         source = "TASK"

#         # Step 2: AI fallback
#         if not cmd:
#             print("(asking AI...)")
#             cmd    = get_ai_command(user_input)
#             source = "AI"

#         if not cmd:
#             print("[ERROR] Could not generate a command. Please rephrase.\n")
#             continue

#         print(f"\nSource  : {source}")
#         print(f"Command : {cmd}")

#         # Step 3: safety check
#         safe, reason = is_safe(cmd)
#         if not safe:
#             print(f"[BLOCKED] {reason}\n")
#             continue

#         # Step 4: approval
#         final_cmd = approval_loop(cmd, is_safe)
#         if not final_cmd:
#             continue

#         # Step 5: execute
#         print(f"\nDirectory : {current_dir}")
#         output, success = run_in_dir(final_cmd, current_dir)

#         # Step 6: update directory
#         if success and final_cmd.strip().startswith("cd"):
#             current_dir = update_directory(final_cmd, current_dir)

#         status = "Output" if success else "Error"
#         print(f"\n{status}:\n{output}\n")


# # ── Windows agent loop ───────────────────────────────────────────────────────

# def run_windows() -> None:
#     from windows.win_tasks            import detect_win_task
#     from windows.win_ai_engine        import get_win_ai_command
#     from windows.win_safety           import is_safe as win_is_safe
#     from windows.win_executor         import get_session, run_ps, fetch_win_home
#     from windows.win_directory_tracker import update_win_directory
#     from windows.win_config           import WIN_HOST, WIN_USER

#     print(f"\n[Windows] Connecting to {WIN_HOST} as {WIN_USER} ...")
#     try:
#         get_session()
#         print("[Windows] WinRM connected.\n")
#     except Exception as e:
#         print(e)
#         return

#     current_dir = fetch_win_home()
#     print(f"Working directory: {current_dir}\n")

#     while True:
#         try:
#             user_input = input("You: ").strip()
#         except (EOFError, KeyboardInterrupt):
#             print("\nGoodbye!")
#             break

#         if not user_input:
#             continue
#         if user_input.lower() in ("exit", "quit"):
#             print("Goodbye!")
#             break

#         # Step 1: task detection
#         cmd    = detect_win_task(user_input)
#         source = "TASK"

#         # Step 2: AI fallback
#         if not cmd:
#             print("(asking AI...)")
#             cmd    = get_win_ai_command(user_input)
#             source = "AI"

#         if not cmd:
#             print("[ERROR] Could not generate a command. Please rephrase.\n")
#             continue

#         print(f"\nSource  : {source}")
#         print(f"Command : {cmd}")

#         # Step 3: safety check
#         safe, reason = win_is_safe(cmd)
#         if not safe:
#             print(f"[BLOCKED] {reason}\n")
#             continue

#         # Step 4: approval
#         final_cmd = approval_loop(cmd, win_is_safe)
#         if not final_cmd:
#             continue

#         # Step 5: execute
#         print(f"\nDirectory : {current_dir}")
#         output, success = run_ps(final_cmd, current_dir)

#         # Step 6: update directory
#         lower = final_cmd.strip().lower()
#         is_cd = (
#             lower.startswith("cd ")
#             or lower.startswith("set-location")
#             or lower.startswith("sl ")
#             or lower.startswith("push-location")
#         )
#         if success and is_cd:
#             current_dir = update_win_directory(final_cmd, current_dir)

#         status = "Output" if success else "Error"
#         print(f"\n{status}:\n{output}\n")


# # ── Entry point ───────────────────────────────────────────────────────────────

# if __name__ == "__main__":
#     target = pick_os()
#     if target == "linux":
#         run_linux()
#     else:
#         run_windows()








# """
# DevOps AI Agent — main entry point.

# Supports two targets:
#   linux   — RHEL/Linux servers over SSH     (supports multiple servers)
#   windows — Windows Server over WinRM/PS

# Project layout:
#   main.py                         ← this file (orchestration loop)
#   config.py                       ← Linux SSH env vars + server list
#   prompt_loader.py                ← loads prompt.md
#   safety.py                       ← Linux command safety
#   tasks.py                        ← Linux predefined tasks
#   ai_engine.py                    ← AI → Linux command
#   ssh_client.py                   ← SSH connect + exec (multi-server)
#   directory_tracker.py            ← Linux cd tracking
#   prompt.md                       ← Linux AI system prompt

#   windows/
#     __init__.py
#     win_config.py                 ← Windows WinRM env vars
#     win_prompt_loader.py          ← loads windows/win_prompt.md
#     win_safety.py                 ← PowerShell safety check
#     win_tasks.py                  ← Windows predefined tasks
#     win_ai_engine.py              ← AI → PowerShell command
#     win_executor.py               ← WinRM connect + exec
#     win_directory_tracker.py      ← Windows cd tracking
#     win_prompt.md                 ← Windows AI system prompt
# """

# import sys


# # ── OS selection 

# def pick_os() -> str:
#     """Ask the user which target OS to connect to."""
#     print("=" * 45)
#     print("  DevOps AI Agent")
#     print("=" * 45)
#     print("  [1] Linux  (RHEL / SSH)")
#     print("  [2] Windows (PowerShell / WinRM)")
#     print("=" * 45)

#     while True:
#         try:
#             choice = input("Select target OS [1/2]: ").strip()
#         except (EOFError, KeyboardInterrupt):
#             print("\nGoodbye!")
#             sys.exit(0)

#         if choice == "1":
#             return "linux"
#         if choice == "2":
#             return "windows"
#         print("[WARN] Enter 1 for Linux or 2 for Windows.")


# # ── Shared approval gate 

# def approval_loop(cmd: str, safety_fn) -> str | None:
#     """
#     Show proposed command, ask user to approve / cancel / edit.
#     Re-runs safety check on edited commands.
#     Returns final command or None if cancelled.
#     """
#     while True:
#         try:
#             action = input("\nRun this? [yes / no / edit: <cmd>] : ").strip()
#         except (EOFError, KeyboardInterrupt):
#             return None

#         if action.lower() in ("yes", "y"):
#             return cmd

#         if action.lower() in ("no", "n"):
#             print("Cancelled.\n")
#             return None

#         if action.lower().startswith("edit:"):
#             edited = action[5:].strip()
#             if not edited:
#                 print("[WARN] Empty edit — try again.")
#                 continue
#             safe, reason = safety_fn(edited)
#             if not safe:
#                 print(f"[BLOCKED] Edited command is unsafe: {reason}")
#                 continue
#             return edited

#         print("[WARN] Type  yes,  no,  or  edit: <command>")


# # ── Linux agent loop 

# def run_linux() -> None:
#     from tasks             import detect_task
#     from ai_engine         import get_ai_command
#     from safety            import is_safe
#     from ssh_client        import get_ssh, run_in_dir, fetch_home_dir, close_all
#     from directory_tracker import update_directory
#     from config            import SERVERS

#     if not SERVERS:
#         print("[ERROR] No servers defined in config.py")
#         return

#     # ── Server selection 
#     print("\nAvailable servers:")
#     for i, s in enumerate(SERVERS, 1):
#         print(f"  [{i}] {s['name']}  ({s['host']})")
#     print(f"  [A] All servers (broadcast mode)")
#     print("=" * 45)

#     while True:
#         try:
#             choice = input("Select server(s) [1/2/.../A]: ").strip().lower()
#         except (EOFError, KeyboardInterrupt):
#             print("\nGoodbye!")
#             return

#         if choice == "a":
#             targets = SERVERS
#             break
#         elif choice.isdigit() and 1 <= int(choice) <= len(SERVERS):
#             targets = [SERVERS[int(choice) - 1]]
#             break
#         else:
#             print(f"[WARN] Enter a number between 1-{len(SERVERS)} or A for all.")

#     # ── Connect to selected servers 
#     active = []
#     for server in targets:
#         print(f"\n[Linux] Connecting to {server['name']} ({server['host']}) as {server['user']} ...")
#         try:
#             get_ssh(server)
#             print(f"[Linux] Connected to {server['name']}")
#             active.append(server)
#         except Exception as e:
#             print(f"[ERROR] Could not connect to {server['name']}: {e}")

#     if not active:
#         print("[FATAL] No servers could be reached.")
#         return

#     # Per-server directory state
#     current_dirs = {s["name"]: fetch_home_dir(s) for s in active}

#     mode = "broadcast" if len(active) > 1 else active[0]["name"]
#     print(f"\nMode    : {mode}")
#     print(f"Servers : {', '.join(s['name'] for s in active)}\n")

#     # ── Main loop 
#     while True:
#         try:
#             user_input = input("You: ").strip()
#         except (EOFError, KeyboardInterrupt):
#             print("\nGoodbye!")
#             break

#         if not user_input:
#             continue
#         if user_input.lower() in ("exit", "quit"):
#             print("Goodbye!")
#             break

#         # Step 1: task detection
#         cmd    = detect_task(user_input)
#         source = "TASK"

#         # Step 2: AI fallback
#         if not cmd:
#             print("(asking AI...)")
#             cmd    = get_ai_command(user_input)
#             source = "AI"

#         if not cmd:
#             print("[ERROR] Could not generate a command. Please rephrase.\n")
#             continue

#         print(f"\nSource  : {source}")
#         print(f"Command : {cmd}")

#         # Step 3: safety check
#         safe, reason = is_safe(cmd)
#         if not safe:
#             print(f"[BLOCKED] {reason}\n")
#             continue

#         # Step 4: approval (one gate for all servers)
#         final_cmd = approval_loop(cmd, is_safe)
#         if not final_cmd:
#             continue

#         # Step 5: execute on each active server
#         for server in active:
#             cdir = current_dirs[server["name"]]
#             print(f"\n── {server['name']} ({cdir}) ──")
#             output, success = run_in_dir(final_cmd, cdir, server)

#             # Step 6: update directory per server independently
#             if success and final_cmd.strip().startswith("cd"):
#                 current_dirs[server["name"]] = update_directory(final_cmd, cdir)

#             status = "Output" if success else "Error"
#             print(f"{status}:\n{output}\n")

#     close_all()


# # ── Windows agent loop 

# def run_windows() -> None:
#     from windows.win_tasks             import detect_win_task
#     from windows.win_ai_engine         import get_win_ai_command
#     from windows.win_safety            import is_safe as win_is_safe
#     from windows.win_executor          import get_session, run_ps, fetch_win_home
#     from windows.win_directory_tracker import update_win_directory
#     from windows.win_config            import WIN_HOST, WIN_USER

#     print(f"\n[Windows] Connecting to {WIN_HOST} as {WIN_USER} ...")
#     try:
#         get_session()
#         print("[Windows] WinRM connected.\n")
#     except Exception as e:
#         print(e)
#         return

#     current_dir = fetch_win_home()
#     print(f"Working directory: {current_dir}\n")

#     while True:
#         try:
#             user_input = input("You: ").strip()
#         except (EOFError, KeyboardInterrupt):
#             print("\nGoodbye!")
#             break

#         if not user_input:
#             continue
#         if user_input.lower() in ("exit", "quit"):
#             print("Goodbye!")
#             break

#         # Step 1: task detection
#         cmd    = detect_win_task(user_input)
#         source = "TASK"

#         # Step 2: AI fallback
#         if not cmd:
#             print("(asking AI...)")
#             cmd    = get_win_ai_command(user_input)
#             source = "AI"

#         if not cmd:
#             print("[ERROR] Could not generate a command. Please rephrase.\n")
#             continue

#         print(f"\nSource  : {source}")
#         print(f"Command : {cmd}")

#         # Step 3: safety check
#         safe, reason = win_is_safe(cmd)
#         if not safe:
#             print(f"[BLOCKED] {reason}\n")
#             continue

#         # Step 4: approval
#         final_cmd = approval_loop(cmd, win_is_safe)
#         if not final_cmd:
#             continue

#         # Step 5: execute
#         print(f"\nDirectory : {current_dir}")
#         output, success = run_ps(final_cmd, current_dir)

#         # Step 6: update directory
#         lower = final_cmd.strip().lower()
#         is_cd = (
#             lower.startswith("cd ")
#             or lower.startswith("set-location")
#             or lower.startswith("sl ")
#             or lower.startswith("push-location")
#         )
#         if success and is_cd:
#             current_dir = update_win_directory(final_cmd, current_dir)

#         status = "Output" if success else "Error"
#         print(f"\n{status}:\n{output}\n")


# # ── Entry point 

# if __name__ == "__main__":
#     target = pick_os()
#     if target == "linux":
#         run_linux()
#     else:
#         run_windows()







# """
# DevOps AI Agent — main entry point.

# Module layout:
#   main.py              <- orchestration loop (this file)
#   config.py            <- env vars and constants
#   password_manager.py  <- secure local password collection (never sent to AI)
#   prompt_loader.py     <- loads prompt.md
#   safety.py            <- command safety validation
#   tasks.py             <- predefined keyword to command mapping
#   ai_engine.py         <- AI command generation
#   ssh_client.py        <- SSH connect and remote execution
#   directory_tracker.py <- tracks remote working directory
#   prompt.md            <- AI system prompt (edit to change AI behaviour)
# """

# import sys


# # ── OS selection 

# def pick_os() -> str:
#     print("=" * 45)
#     print("  DevOps AI Agent")
#     print("=" * 45)
#     print("  [1] Linux  (RHEL / SSH)")
#     print("  [2] Windows (PowerShell / WinRM)")
#     print("=" * 45)
#     while True:
#         try:
#             choice = input("Select target OS [1/2]: ").strip()
#         except (EOFError, KeyboardInterrupt):
#             print("\nGoodbye!")
#             sys.exit(0)
#         if choice == "1":
#             return "linux"
#         if choice == "2":
#             return "windows"
#         print("[WARN] Enter 1 or 2.")


# # ── Approval gate 

# def approval_loop(cmd: str, safety_fn) -> str | None:
#     """Ask user to approve, cancel the proposed command."""
#     while True:
#         try:
#             action = input("\nRun this? [yes / no / edit: <cmd>] : ").strip()
#         except (EOFError, KeyboardInterrupt):
#             return None

#         if action.lower() in ("yes", "y"):
#             return cmd

#         if action.lower() in ("no", "n"):
#             print("Cancelled.\n")
#             return None

#         if action.lower().startswith("edit:"):
#             edited = action[5:].strip()
#             if not edited:
#                 print("[WARN] Empty edit — try again.")
#                 continue
#             safe, reason = safety_fn(edited)
#             if not safe:
#                 print(f"[BLOCKED] Edited command is unsafe: {reason}")
#                 continue
#             return edited

#         print("[WARN] Type  yes,  no,  or  edit: <command>")


# # ── Linux agent loop 

# def run_linux() -> None:
#     from config            import SSH_HOST, SSH_USER, SSH_PASS, SSH_KEY
#     from password_manager  import collect_passwords
#     from tasks             import detect_task
#     from ai_engine         import get_ai_command
#     from safety            import is_safe
#     from ssh_client        import get_ssh, run_in_dir, fetch_home_dir
#     from directory_tracker import update_directory

#     # Collect passwords locally — never passed to AI
#     collect_passwords(
#         ssh_user          = SSH_USER  or "",
#         ssh_host          = SSH_HOST  or "",
#         ssh_pass_from_env = SSH_PASS,
#         ssh_key_from_env  = SSH_KEY,
#     )

#     # Connect
#     print(f"\n[Linux] Connecting to {SSH_HOST} as {SSH_USER} ...")
#     try:
#         get_ssh()
#         print(f"[Linux] Connected to {SSH_HOST}\n")
#     except Exception as e:
#         print(e)
#         return

#     current_dir = fetch_home_dir()
#     print(f"Working directory: {current_dir}\n")

#     # Main loop
#     while True:
#         try:
#             user_input = input("You: ").strip()
#         except (EOFError, KeyboardInterrupt):
#             print("\nGoodbye!")
#             break

#         if not user_input:
#             continue
#         if user_input.lower() in ("exit", "quit"):
#             print("Goodbye!")
#             break

#         # Step 1: task detection
#         cmd    = detect_task(user_input)
#         source = "TASK"

#         # Step 2: AI fallback — password is NEVER passed here
#         if not cmd:
#             print("(asking AI...)")
#             cmd    = get_ai_command(user_input)
#             source = "AI"

#         if not cmd:
#             print("[ERROR] Could not generate a command. Please rephrase.\n")
#             continue

#         print(f"\nSource  : {source}")
#         print(f"Command : {cmd}")

#         # Step 3: safety check
#         safe, reason = is_safe(cmd)
#         if not safe:
#             print(f"[BLOCKED] {reason}\n")
#             continue

#         # Step 4: approval
#         final_cmd = approval_loop(cmd, is_safe)
#         if not final_cmd:
#             continue

#         # Step 5: execute (sudo password injected silently inside ssh_client)
#         print(f"\nDirectory : {current_dir}")
#         output, success = run_in_dir(final_cmd, current_dir)

#         # Step 6: update directory
#         if success and final_cmd.strip().startswith("cd"):
#             current_dir = update_directory(final_cmd, current_dir)

#         status = "Output" if success else "Error"
#         print(f"\n{status}:\n{output}\n")


# # ── Windows agent loop 

# def run_windows() -> None:
#     from windows.win_tasks             import detect_win_task
#     from windows.win_ai_engine         import get_win_ai_command
#     from windows.win_safety            import is_safe as win_is_safe
#     from windows.win_executor          import get_session, run_ps, fetch_win_home
#     from windows.win_directory_tracker import update_win_directory
#     from config                        import WIN_HOST, WIN_USER

#     print(f"\n[Windows] Connecting to {WIN_HOST} as {WIN_USER} ...")
#     try:
#         get_session()
#         print("[Windows] WinRM connected.\n")
#     except Exception as e:
#         print(e)
#         return

#     current_dir = fetch_win_home()
#     print(f"Working directory: {current_dir}\n")

#     while True:
#         try:
#             user_input = input("You: ").strip()
#         except (EOFError, KeyboardInterrupt):
#             print("\nGoodbye!")
#             break

#         if not user_input:
#             continue
#         if user_input.lower() in ("exit", "quit"):
#             print("Goodbye!")
#             break

#         cmd    = detect_win_task(user_input)
#         source = "TASK"

#         if not cmd:
#             print("(asking AI...)")
#             cmd    = get_win_ai_command(user_input)
#             source = "AI"

#         if not cmd:
#             print("[ERROR] Could not generate a command. Please rephrase.\n")
#             continue

#         print(f"\nSource  : {source}")
#         print(f"Command : {cmd}")

#         safe, reason = win_is_safe(cmd)
#         if not safe:
#             print(f"[BLOCKED] {reason}\n")
#             continue

#         final_cmd = approval_loop(cmd, win_is_safe)
#         if not final_cmd:
#             continue

#         print(f"\nDirectory : {current_dir}")
#         output, success = run_ps(final_cmd, current_dir)

#         lower = final_cmd.strip().lower()
#         is_cd = any(lower.startswith(p) for p in ("cd ", "set-location", "sl ", "push-location"))
#         if success and is_cd:
#             current_dir = update_win_directory(final_cmd, current_dir)

#         status = "Output" if success else "Error"
#         print(f"\n{status}:\n{output}\n")


# # ── Entry point 

# if __name__ == "__main__":
#     target = pick_os()
#     if target == "linux":
#         run_linux()
#     else:
#         run_windows()





# """
# DevOps AI Agent — main entry point.

#   [1] Linux   — RHEL/Linux over SSH       (linux modules)
#   [2] Windows — local PowerShell via subprocess (windows/ modules)

# Project layout:
#   main.py                         ← this file
#   config.py                       ← Linux SSH env vars
#   prompt_loader.py                ← loads prompt.md
#   safety.py                       ← Linux command safety
#   tasks.py                        ← Linux predefined tasks
#   ai_engine.py                    ← AI → Linux command
#   ssh_client.py                   ← SSH connect + exec
#   directory_tracker.py            ← Linux cd tracking
#   prompt.md                       ← Linux AI system prompt

#   windows/
#     __init__.py
#     win_config.py                 ← reads USERNAME/USERPROFILE from env
#     win_prompt_loader.py          ← loads windows/win_prompt.md
#     win_safety.py                 ← PowerShell safety check
#     win_tasks.py                  ← Windows predefined tasks
#     win_ai_engine.py              ← AI → PowerShell command
#     win_executor.py               ← local subprocess PowerShell exec
#     win_directory_tracker.py      ← Windows path resolution
#     win_prompt.md                 ← Windows AI system prompt
# """

# import sys


# # ── OS picker ─────────────────────────────────────────────────────────────────

# def pick_os() -> str:
#     print("=" * 45)
#     print("  DevOps AI Agent")
#     print("=" * 45)
#     print("  [1] Linux   (RHEL / SSH)")
#     print("  [2] Windows (local PowerShell)")
#     print("=" * 45)

#     while True:
#         try:
#             choice = input("Select target OS [1/2]: ").strip()
#         except (EOFError, KeyboardInterrupt):
#             print("\nGoodbye!")
#             sys.exit(0)

#         if choice == "1":
#             return "linux"
#         if choice == "2":
#             return "windows"
#         print("[WARN] Enter 1 for Linux or 2 for Windows.")


# # ── Shared approval gate ──────────────────────────────────────────────────────

# def approval_loop(cmd: str, safety_fn) -> str | None:
#     """Approve / cancel / edit a proposed command. Re-checks safety on edits."""
#     while True:
#         try:
#             action = input("\nRun this? [yes / no / edit: <cmd>] : ").strip()
#         except (EOFError, KeyboardInterrupt):
#             return None

#         if action.lower() in ("yes", "y"):
#             return cmd

#         if action.lower() in ("no", "n"):
#             print("Cancelled.\n")
#             return None

#         if action.lower().startswith("edit:"):
#             edited = action[5:].strip()
#             if not edited:
#                 print("[WARN] Empty edit — try again.")
#                 continue
#             safe, reason = safety_fn(edited)
#             if not safe:
#                 print(f"[BLOCKED] Edited command is unsafe: {reason}")
#                 continue
#             return edited

#         print("[WARN] Type  yes,  no,  or  edit: <command>")


# # ── Linux agent loop ──────────────────────────────────────────────────────────

# def run_linux() -> None:
#     from tasks             import detect_task
#     from ai_engine         import get_ai_command
#     from safety            import is_safe
#     from ssh_client        import get_ssh, run_in_dir, fetch_home_dir
#     from directory_tracker import update_directory
#     from config            import SSH_HOST, SSH_USER

#     print(f"\n[Linux] Connecting to {SSH_HOST} as {SSH_USER} ...")
#     try:
#         get_ssh()
#         print("[Linux] SSH connected.\n")
#     except Exception as e:
#         print(e)
#         return

#     current_dir = fetch_home_dir()
#     print(f"Working directory: {current_dir}\n")

#     while True:
#         try:
#             user_input = input("You: ").strip()
#         except (EOFError, KeyboardInterrupt):
#             print("\nGoodbye!")
#             break

#         if not user_input:
#             continue
#         if user_input.lower() in ("exit", "quit"):
#             print("Goodbye!")
#             break

#         cmd, source = detect_task(user_input), "TASK"
#         if not cmd:
#             print("(asking AI...)")
#             cmd, source = get_ai_command(user_input), "AI"
#         if not cmd:
#             print("[ERROR] Could not generate a command. Please rephrase.\n")
#             continue

#         print(f"\nSource  : {source}\nCommand : {cmd}")

#         safe, reason = is_safe(cmd)
#         if not safe:
#             print(f"[BLOCKED] {reason}\n")
#             continue

#         final_cmd = approval_loop(cmd, is_safe)
#         if not final_cmd:
#             continue

#         print(f"\nDirectory : {current_dir}")
#         output, success = run_in_dir(final_cmd, current_dir)

#         if success and final_cmd.strip().startswith("cd"):
#             current_dir = update_directory(final_cmd, current_dir)

#         print(f"\n{'Output' if success else 'Error'}:\n{output}\n")


# # ── Windows agent loop ────────────────────────────────────────────────────────

# def run_windows() -> None:
#     from windows.win_tasks             import detect_win_task
#     from windows.win_ai_engine         import get_win_ai_command
#     from windows.win_safety            import is_safe as win_is_safe
#     from windows.win_executor          import run_ps, fetch_win_home
#     from windows.win_directory_tracker import update_win_directory
#     from windows.win_config            import WIN_USER, WIN_DEFAULT_DIR

#     # No connection step needed — runs locally via subprocess
#     print(f"\n[Windows] Running local PowerShell as {WIN_USER}")

#     current_dir = fetch_win_home()
#     print(f"Working directory: {current_dir}\n")

#     while True:
#         try:
#             user_input = input("You: ").strip()
#         except (EOFError, KeyboardInterrupt):
#             print("\nGoodbye!")
#             break

#         if not user_input:
#             continue
#         if user_input.lower() in ("exit", "quit"):
#             print("Goodbye!")
#             break

#         cmd, source = detect_win_task(user_input), "TASK"
#         if not cmd:
#             print("(asking AI...)")
#             cmd, source = get_win_ai_command(user_input), "AI"
#         if not cmd:
#             print("[ERROR] Could not generate a command. Please rephrase.\n")
#             continue

#         print(f"\nSource  : {source}\nCommand : {cmd}")

#         safe, reason = win_is_safe(cmd)
#         if not safe:
#             print(f"[BLOCKED] {reason}\n")
#             continue

#         final_cmd = approval_loop(cmd, win_is_safe)
#         if not final_cmd:
#             continue

#         print(f"\nDirectory : {current_dir}")
#         output, success = run_ps(final_cmd, current_dir)

#         lower = final_cmd.strip().lower()
#         is_cd = any(lower.startswith(kw) for kw in
#                     ("cd ", "set-location", "sl ", "push-location"))
#         if success and is_cd:
#             current_dir = update_win_directory(final_cmd, current_dir)

#         print(f"\n{'Output' if success else 'Error'}:\n{output}\n")


# # ── Entry point ───────────────────────────────────────────────────────────────

# if __name__ == "__main__":
#     target = pick_os()
#     if target == "linux":
#         run_linux()
#     else:
#         run_windows()





"""
DevOps AI Agent — main entry point.

  [1] Linux   — RHEL/Linux over SSH       (linux modules)
  [2] Windows — local PowerShell via subprocess (windows/ modules)

Project layout:
  main.py                         ← this file
  config.py                       ← Linux SSH env vars
  prompt_loader.py                ← loads prompt.md
  safety.py                       ← Linux command safety
  tasks.py                        ← Linux predefined tasks
  ai_engine.py                    ← AI → Linux command
  ssh_client.py                   ← SSH connect + exec
  directory_tracker.py            ← Linux cd tracking
  prompt.md                       ← Linux AI system prompt

  windows/
    __init__.py
    win_config.py                 ← reads USERNAME/USERPROFILE from env
    win_prompt_loader.py          ← loads windows/win_prompt.md
    win_safety.py                 ← PowerShell safety check
    win_tasks.py                  ← Windows predefined tasks
    win_ai_engine.py              ← AI → PowerShell command
    win_executor.py               ← local subprocess PowerShell exec
    win_directory_tracker.py      ← Windows path resolution
    win_prompt.md                 ← Windows AI system prompt
"""

import sys


# ── OS picker 

def pick_os() -> str:
    print("=" * 45)
    print("  DevOps AI Agent")
    print("=" * 45)
    print("  [1] Linux   (RHEL / SSH)")
    print("  [2] Windows (local PowerShell)")
    print("=" * 45)

    while True:
        try:
            choice = input("Select target OS [1/2]: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            sys.exit(0)

        if choice == "1":
            return "linux"
        if choice == "2":
            return "windows"
        print("[WARN] Enter 1 for Linux or 2 for Windows.")


# # ── Shared approval gate 

# def approval_loop(cmd: str, safety_fn) -> str | None:
#     """Approve / cancel / edit a proposed command. Re-checks safety on edits."""
#     while True:
#         try:
#             action = input("\nRun this? [yes / no / edit: <cmd>] : ").strip()
#         except (EOFError, KeyboardInterrupt):
#             return None

#         if action.lower() in ("yes", "y"):
#             return cmd

#         if action.lower() in ("no", "n"):
#             print("Cancelled.\n")
#             return None

#         if action.lower().startswith("edit:"):
#             edited = action[5:].strip()
#             if not edited:
#                 print("[WARN] Empty edit — try again.")
#                 continue
#             safe, reason = safety_fn(edited)
#             if not safe:
#                 print(f"[BLOCKED] Edited command is unsafe: {reason}")
#                 continue
#             return edited

#         print("[WARN] Type  yes,  no,  or  edit: <command>")


# ── Linux agent loop 

# def run_linux() -> None:
#     from tasks             import detect_task
#     from ai_engine         import get_ai_command
#     from safety            import is_safe
#     from ssh_client        import get_ssh, run_in_dir, fetch_home_dir
#     from directory_tracker import update_directory
#     from config            import SSH_HOST, SSH_USER

#     print(f"\n[Linux] Connecting to {SSH_HOST} as {SSH_USER} ...")
#     try:
#         get_ssh()
#         print("[Linux] SSH connected.\n")
#     except Exception as e:
#         print(e)
#         return

#     current_dir = fetch_home_dir()
#     print(f"Working directory: {current_dir}\n")

#     while True:
#         try:
#             user_input = input("You: ").strip()
#         except (EOFError, KeyboardInterrupt):
#             print("\nGoodbye!")
#             break

#         if not user_input:
#             continue
#         if user_input.lower() in ("exit", "quit"):
#             print("Goodbye!")
#             break

#         cmd, source = detect_task(user_input), "TASK"
#         if not cmd:
#             print("(asking AI...)")
#             cmd, source = get_ai_command(user_input), "AI"
#         if not cmd:
#             print("[ERROR] Could not generate a command. Please rephrase.\n")
#             continue

#         print(f"\nSource  : {source}\nCommand : {cmd}")

#         safe, reason = is_safe(cmd)
#         if not safe:
#             print(f"[BLOCKED] {reason}\n")
#             continue

#         final_cmd = approval_loop(cmd, is_safe)
#         if not final_cmd:
#             continue

#         print(f"\nDirectory : {current_dir}")
#         output, success = run_in_dir(final_cmd, current_dir)

#         if success and final_cmd.strip().startswith("cd"):
#             current_dir = update_directory(final_cmd, current_dir)

#         print(f"\n{'Output' if success else 'Error'}:\n{output}\n")



# def run_linux() -> None:
#     from tasks             import detect_task
#     from ai_engine         import get_ai_command
#     from safety            import is_safe
#     from ssh_client        import get_ssh, run_in_dir, fetch_home_dir
#     from directory_tracker import update_directory
#     from config            import SERVERS

#     # ✅ Use first server
#     server = SERVERS[0]

#     print(f"\n[Linux] Connecting to {server['host']} as {server['user']} ...")

#     try:
#         get_ssh(server)
#         print("[Linux] SSH connected.\n")
#     except Exception as e:
#         print(e)
#         return

#     current_dir = fetch_home_dir(server)
#     print(f"Working directory: {current_dir}\n")

#     while True:
#         try:
#             user_input = input("You: ").strip()
#         except (EOFError, KeyboardInterrupt):
#             print("\nGoodbye!")
#             break

#         if not user_input:
#             continue
#         if user_input.lower() in ("exit", "quit"):
#             print("Goodbye!")
#             break

#         cmd, source = detect_task(user_input), "TASK"

#         if not cmd:
#             print("(asking AI...)")
#             cmd, source = get_ai_command(user_input), "AI"

#         if not cmd:
#             print("[ERROR] Could not generate a command.\n")
#             continue

#         print(f"\nSource  : {source}\nCommand : {cmd}")

#         safe, reason = is_safe(cmd)
#         if not safe:
#             print(f"[BLOCKED] {reason}\n")
#             continue

#         # final_cmd = approval_loop(cmd, is_safe)
#         # if not final_cmd:
#         #     continue
#         final_cmd = cmd

#         print(f"\nDirectory : {current_dir}")
#         output, success = run_in_dir(final_cmd, current_dir, server)

#         if success and final_cmd.strip().startswith("cd"):
#             current_dir = update_directory(final_cmd, current_dir)

#         print(f"\n{'Output' if success else 'Error'}:\n{output}\n")


# # ── Windows agent loop 

# def run_windows() -> None:
#     from windows.win_tasks             import detect_win_task
#     from windows.win_ai_engine         import get_win_ai_command
#     from windows.win_safety            import is_safe as win_is_safe
#     from windows.win_executor          import run_ps, fetch_win_home, print_shell_info
#     from windows.win_directory_tracker import update_win_directory
#     from windows.win_config            import WIN_USER, WIN_DEFAULT_DIR

#     # Print shell diagnostic banner at startup
#     print_shell_info()

#     current_dir = fetch_win_home()
#     print(f"Working directory: {current_dir}\n")

#     while True:
#         try:
#             user_input = input("You: ").strip()
#         except (EOFError, KeyboardInterrupt):
#             print("\nGoodbye!")
#             break

#         if not user_input:
#             continue
#         if user_input.lower() in ("exit", "quit"):
#             print("Goodbye!")
#             break

#         cmd, source = detect_win_task(user_input), "TASK"
#         if not cmd:
#             print("(asking AI...)")
#             cmd, source = get_win_ai_command(user_input), "AI"
#         if not cmd:
#             print("[ERROR] Could not generate a command. Please rephrase.\n")
#             continue

#         print(f"\nSource  : {source}\nCommand : {cmd}")

#         safe, reason = win_is_safe(cmd)
#         if not safe:
#             print(f"[BLOCKED] {reason}\n")
#             continue

#         # final_cmd = approval_loop(cmd, win_is_safe)
#         # if not final_cmd:
#         #     continue

#         final_cmd = cmd
#         print(f"\nDirectory : {current_dir}")
#         output, success = run_ps(final_cmd, current_dir)

#         lower = final_cmd.strip().lower()
#         is_cd = any(lower.startswith(kw) for kw in
#                     ("cd ", "set-location", "sl ", "push-location"))
#         if success and is_cd:
#             current_dir = update_win_directory(final_cmd, current_dir)

#         print(f"\n{'Output' if success else 'Error'}:\n{output}\n")


# # ── Entry point 

# if __name__ == "__main__":
#     # target = pick_os()
#     # if target == "linux":
#     #     run_linux()
#     # else:
#     #     run_windows()
#     if __name__ == "__main__": run_linux()








# def run_linux() -> None:

#     from tasks             import detect_task
#     from ai_engine         import get_ai_command
#     from safety            import is_safe
#     from ssh_client        import get_ssh, run_in_dir, fetch_home_dir
#     from directory_tracker import update_directory
#     from config            import SERVERS

#     # =====================================================
#     # USE FIRST SERVER
#     # =====================================================

#     server = SERVERS[0]

#     print(
#         f"\n[Linux] Connecting to "
#         f"{server['host']} as {server['user']} ..."
#     )

#     # =====================================================
#     # SSH CONNECT
#     # =====================================================

#     try:

#         get_ssh(server)

#         print("[Linux] SSH connected.\n")

#     except Exception as e:

#         print(e)

#         return

#     # =====================================================
#     # HOME DIRECTORY
#     # =====================================================

#     current_dir = fetch_home_dir(server)

#     print(f"Working directory: {current_dir}\n")

#     # =====================================================
#     # MAIN LOOP
#     # =====================================================

#     while True:

#         try:

#             user_input = input("You: ").strip()

#         except (EOFError, KeyboardInterrupt):

#             print("\nGoodbye!")

#             break

#         # =================================================
#         # EMPTY INPUT
#         # =================================================

#         if not user_input:
#             continue

#         # =================================================
#         # EXIT
#         # =================================================

#         if user_input.lower() in ("exit", "quit"):

#             print("Goodbye!")

#             break

#         # =================================================
#         # TASK DETECTION
#         # =================================================

#         cmd = detect_task(user_input)

#         source = "TASK"

#         oracle_mode = False

#         # =================================================
#         # AI FALLBACK
#         # =================================================

#         if not cmd:

#             print("(asking AI...)")

#             cmd, oracle_mode = get_ai_command(
#                 user_input
#             )

#             source = "AI"

#         # =================================================
#         # AI FAILURE
#         # =================================================

#         if not cmd:

#             print(
#                 "[ERROR] Could not generate "
#                 "a response.\n"
#             )

#             continue

#         # =================================================
#         # PRINT RESPONSE
#         # =================================================

#         print(f"\nSource  : {source}")

#         if oracle_mode:

#             print(cmd)

#         else:

#             print(f"Command : {cmd}")

#         # =================================================
#         # ORACLE CHAT MODE
#         # =================================================

#         if oracle_mode:

#             print()

#             continue

#         # =================================================
#         # SAFETY CHECK
#         # =================================================

#         safe, reason = is_safe(cmd)

#         if not safe:

#             print(f"[BLOCKED] {reason}\n")

#             continue

#         # =================================================
#         # EXECUTE COMMAND
#         # =================================================

#         final_cmd = cmd

#         print(f"\nDirectory : {current_dir}")

#         output, success = run_in_dir(
#             final_cmd,
#             current_dir,
#             server
#         )

#         # =================================================
#         # DIRECTORY UPDATE
#         # =================================================

#         if (
#             success
#             and final_cmd.strip().startswith("cd")
#         ):

#             current_dir = update_directory(
#                 final_cmd,
#                 current_dir
#             )

#         # =================================================
#         # PRINT OUTPUT
#         # =================================================

#         print(
#             f"\n{'Output' if success else 'Error'}:\n"
#             f"{output}\n"
#         )


# # ─────────────────────────────────────────────────────
# # ENTRY POINT
# # ─────────────────────────────────────────────────────

# if __name__ == "__main__":

#     print("MAIN FILE STARTED")

#     run_linux()





# import sys


# def run_linux() -> None:

#     from tasks import detect_task
#     # from ai_engine import get_ai_command
#     from ai_engine import (
#     get_ai_command,
#     add_oracle_context
# )
#     from safety import is_safe

#     from ssh_client import (
#         get_ssh,
#         run_in_dir,
#         fetch_home_dir,
#     )

#     from directory_tracker import (
#         update_directory
#     )

#     from config import SERVERS

#     # =====================================================
#     # SERVER
#     # =====================================================

#     server = SERVERS[0]

#     print(
#         f"\n[Linux] Connecting to "
#         f"{server['host']} as "
#         f"{server['user']} ..."
#     )

#     # =====================================================
#     # SSH CONNECT
#     # =====================================================

#     try:

#         get_ssh(server)

#         print("[Linux] SSH connected.\n")

#     except Exception as e:

#         print(f"[ERROR] {e}")

#         return

#     # =====================================================
#     # HOME DIRECTORY
#     # =====================================================

#     current_dir = fetch_home_dir(server)

#     print(
#         f"Working directory: "
#         f"{current_dir}\n"
#     )

#     # =====================================================
#     # MAIN LOOP
#     # =====================================================

#     while True:

#         try:

#             user_input = input(
#                 "You: "
#             ).strip()

#         except (
#             EOFError,
#             KeyboardInterrupt
#         ):

#             print("\nGoodbye!")

#             break

#         # =================================================
#         # EMPTY INPUT
#         # =================================================

#         if not user_input:
#             continue

#         # =================================================
#         # EXIT
#         # =================================================

#         if user_input.lower() in (
#             "exit",
#             "quit",
#         ):

#             print("Goodbye!")

#             break

#         # =================================================
#         # TASK DETECTION
#         # =================================================

#         cmd = detect_task(user_input)

#         source = "TASK"

#         oracle_mode = False

#         # =================================================
#         # AI FALLBACK
#         # =================================================

#         if not cmd:

#             print("(asking AI...)")

#             cmd, oracle_mode = get_ai_command(
#                 user_input
#             )

#             source = "AI"

#         # =================================================
#         # NO RESPONSE
#         # =================================================

#         if not cmd:

#             print(
#                 "[ERROR] Could not "
#                 "generate a response.\n"
#             )

#             continue

#         # =================================================
#         # SHOW RESPONSE
#         # =================================================

#         print(f"\nSource  : {source}")

#         if oracle_mode:

#             print(cmd)

#         else:

#             print(
#                 f"Command : {cmd}"
#             )

#         # =================================================
#         # ORACLE MODE
#         # =================================================

#         if oracle_mode:

#             print()

#             oracle_lines = cmd.splitlines()

#             run_all = False

#             for line in oracle_lines:

#                 line = line.strip()

#                 # =========================================
#                 # SKIP EMPTY
#                 # =========================================

#                 if not line:
#                     continue

#                 # =========================================
#                 # SKIP NORMAL TEXT
#                 # =========================================

#                 skip_prefixes = [

#                     "[",
#                     "#",
#                     "###",

#                     "Please",
#                     "Reply",
#                     "Now",
#                     "Let's",

#                     "Step",
#                     "Oracle",

#                     "I will",
#                     "I’ll",

#                     "You have",

#                     "The following",
#                 ]

#                 skip_line = False

#                 for prefix in skip_prefixes:

#                     if line.startswith(prefix):

#                         skip_line = True

#                         break

#                 # Skip long English sentences
#                 if (
#                     " " in line
#                     and not any(
#                         sym in line
#                         for sym in [
#                             "/",
#                             "-",
#                             "|",
#                             ">",
#                             ";",
#                             "$",
#                             "=",
#                         ]
#                     )
#                 ):

#                     words = line.split()

#                     if len(words) > 5:

#                         skip_line = True

#                 if skip_line:
#                     continue

#                 # =========================================
#                 # SAFETY CHECK
#                 # =========================================

#                 try:

#                     safe, reason = is_safe(line)

#                     if not safe:

#                         print(
#                             f"[BLOCKED] "
#                             f"{reason}"
#                         )

#                         continue

#                 except Exception:

#                     continue

#                 # =========================================
#                 # ASK USER
#                 # =========================================

#                 print("\n[COMMAND]")
#                 print(line)

#                 if not run_all:

#                     try:

#                         action = input(
#                             "\nRun this command? "
#                             "[yes/no/all] : "
#                         ).strip().lower()

#                     except (
#                         EOFError,
#                         KeyboardInterrupt
#                     ):

#                         print()

#                         continue

#                     # =====================================
#                     # SKIP
#                     # =====================================

#                     if action in [
#                         "no",
#                         "n",
#                     ]:

#                         print("[SKIPPED]\n")

#                         continue

#                     # =====================================
#                     # RUN ALL
#                     # =====================================

#                     if action == "all":

#                         run_all = True

#                 # =========================================
#                 # EXECUTE
#                 # =========================================

#                 try:

#                     output, success = run_in_dir(
#                         line,
#                         current_dir,
#                         server
#                     )

#                     print()

#                     if success:

#                         print(output)

#                     else:

#                         print(
#                             f"[ERROR] "
#                             f"{output}"
#                         )

#                     print()

#                 except Exception as e:

#                     print(
#                         f"[ERROR] {e}"
#                     )

#                     print()

#             continue

#         # =================================================
#         # NORMAL MODE
#         # =================================================

#         safe, reason = is_safe(cmd)

#         if not safe:

#             print(
#                 f"[BLOCKED] "
#                 f"{reason}\n"
#             )

#             continue

#         # =================================================
#         # ASK USER
#         # =================================================

#         print(
#             f"\nCommand : "
#             f"{cmd}"
#         )

#         try:

#             action = input(
#                 "\nRun this command? "
#                 "[yes/no] : "
#             ).strip().lower()

#         except (
#             EOFError,
#             KeyboardInterrupt
#         ):

#             print()

#             continue

#         if action not in [
#             "yes",
#             "y",
#         ]:

#             print("[SKIPPED]\n")

#             continue

#         # =================================================
#         # EXECUTE NORMAL COMMAND
#         # =================================================

#         final_cmd = cmd

#         print(
#             f"\nDirectory : "
#             f"{current_dir}"
#         )

#         output, success = run_in_dir(
#             final_cmd,
#             current_dir,
#             server
#         )

#         # =================================================
#         # UPDATE DIRECTORY
#         # =================================================

#         if (
#             success
#             and final_cmd
#                 .strip()
#                 .startswith("cd")
#         ):

#             current_dir = update_directory(
#                 final_cmd,
#                 current_dir
#             )

#         # =================================================
#         # PRINT OUTPUT
#         # =================================================

#         print(
#             f"\n"
#             f"{'Output' if success else 'Error'}:\n"
#             f"{output}\n"
#         )


# # =====================================================
# # ENTRY POINT
# # =====================================================

# if __name__ == "__main__":

#     print("MAIN FILE STARTED")

#     run_linux()




import sys


def run_linux() -> None:

    from tasks import detect_task

    from ai_engine import (
        get_ai_command,
        add_oracle_context
    )

    from safety import is_safe

    from ssh_client import (
        get_ssh,
        run_in_dir,
        fetch_home_dir,
    )

    from directory_tracker import (
        update_directory
    )

    from config import SERVERS

    server = SERVERS[0]

    print(
        f"\n[Linux] Connecting to "
        f"{server['host']} as "
        f"{server['user']} ..."
    )

    try:

        get_ssh(server)

        print("[Linux] SSH connected.\n")

    except Exception as e:

        print(f"[ERROR] {e}")

        return

    current_dir = fetch_home_dir(server)

    print(
        f"Working directory: "
        f"{current_dir}\n"
    )

    while True:

        try:

            user_input = input(
                "You: "
            ).strip()

        except (
            EOFError,
            KeyboardInterrupt
        ):

            print("\nGoodbye!")

            break

        if not user_input:
            continue

        if user_input.lower() in (
            "exit",
            "quit",
        ):

            print("Goodbye!")

            break

        cmd = detect_task(user_input)

        source = "TASK"

        oracle_mode = False

        if not cmd:

            print("(asking AI...)")

            cmd, oracle_mode = get_ai_command(
                user_input
            )

            source = "AI"

        if not cmd:

            print(
                "[ERROR] Could not "
                "generate a response.\n"
            )

            continue

        print(f"\nSource  : {source}")

        if oracle_mode:

            print(cmd)

        else:

            print(
                f"Command : {cmd}"
            )

        if oracle_mode:

            print()

            max_rounds = 20

            round_count = 0

            current_response = cmd

            while round_count < max_rounds:

                round_count += 1

                oracle_lines = (
                    current_response
                    .splitlines()
                )

                executed_any = False

                for line in oracle_lines:

                    line = line.strip()

                    if not line:
                        continue

                    skip_prefixes = [

                        "[",
                        "#",
                        "###",

                        "Please",
                        "Reply",
                        "Now",
                        "Let's",

                        "Step",
                        "Oracle",

                        "I will",
                        "I’ll",

                        "You have",

                        "The following",
                    ]

                    skip_line = False

                    for prefix in skip_prefixes:

                        if line.startswith(prefix):

                            skip_line = True

                            break

                    if (
                        " " in line
                        and not any(
                            sym in line
                            for sym in [
                                "/",
                                "-",
                                "|",
                                ">",
                                ";",
                                "$",
                                "=",
                            ]
                        )
                    ):

                        words = line.split()

                        if len(words) > 5:

                            skip_line = True

                    if skip_line:
                        continue

                    try:

                        safe, reason = is_safe(line)

                        if not safe:

                            print(
                                f"[BLOCKED] "
                                f"{reason}"
                            )

                            continue

                    except Exception:

                        continue

                    print("\n[COMMAND]")
                    print(line)

                    executed_any = True

                    try:

                        output, success = run_in_dir(
                            line,
                            current_dir,
                            server
                        )

                        print()

                        if success:

                            print(output)

                        else:

                            print(
                                f"[ERROR] "
                                f"{output}"
                            )

                        print()

                        oracle_feedback = f"""
COMMAND:
{line}

SUCCESS:
{success}

OUTPUT:
{output}
"""

                        add_oracle_context(
                            oracle_feedback
                        )

                    except Exception as e:

                        print(
                            f"[ERROR] {e}"
                        )

                        print()

                if not executed_any:

                    break

                next_response, _ = get_ai_command(
                    "continue oracle installation"
                )

                if not next_response:

                    break

                current_response = next_response

                print("\n[AI NEXT STEP]\n")

                print(current_response)

                print()

            continue

        safe, reason = is_safe(cmd)

        if not safe:

            print(
                f"[BLOCKED] "
                f"{reason}\n"
            )

            continue

        final_cmd = cmd

        print(
            f"\nDirectory : "
            f"{current_dir}"
        )

        output, success = run_in_dir(
            final_cmd,
            current_dir,
            server
        )

        if (
            success
            and final_cmd
                .strip()
                .startswith("cd")
        ):

            current_dir = update_directory(
                final_cmd,
                current_dir
            )

        print(
            f"\n"
            f"{'Output' if success else 'Error'}:\n"
            f"{output}\n"
        )


if __name__ == "__main__":

    run_linux()