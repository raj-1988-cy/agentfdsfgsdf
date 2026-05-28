# import shlex
# from pathlib import Path
# import paramiko
# from config import SSH_HOST, SSH_USER, SSH_PASS, SSH_KEY

# _ssh_client: paramiko.SSHClient | None = None


# def _make_ssh_client() -> paramiko.SSHClient:
#     """Create a new authenticated SSHClient using known_hosts (never auto-accept)."""
#     ssh = paramiko.SSHClient()

#     known_hosts = Path.home() / ".ssh" / "known_hosts"
#     if known_hosts.exists():
#         ssh.load_host_keys(str(known_hosts))
#     ssh.set_missing_host_key_policy(paramiko.RejectPolicy())

#     connect_kwargs: dict = {"username": SSH_USER, "timeout": 10}
#     if SSH_KEY:
#         connect_kwargs["key_filename"] = SSH_KEY
#     else:
#         connect_kwargs["password"] = SSH_PASS

#     ssh.connect(SSH_HOST, **connect_kwargs)
#     return ssh


# def get_ssh() -> paramiko.SSHClient:
#     """Return a live SSH connection, reconnecting transparently if dropped."""
#     global _ssh_client
#     try:
#         if (
#             _ssh_client
#             and _ssh_client.get_transport()
#             and _ssh_client.get_transport().is_active()
#         ):
#             return _ssh_client
#     except Exception:
#         pass
#     _ssh_client = _make_ssh_client()
#     return _ssh_client


# def run_ssh(cmd: str) -> tuple[str, bool]:
#     """
#     Execute a command on the remote host.
#     Returns (output: str, success: bool).
#     """
#     global _ssh_client
#     try:
#         ssh = get_ssh()
#         _, stdout, stderr = ssh.exec_command(cmd, timeout=30)
#         out  = stdout.read().decode(errors="replace").strip()
#         err  = stderr.read().decode(errors="replace").strip()
#         code = stdout.channel.recv_exit_status()

#         if code == 0:
#             return out or "(command completed, no output)", True
#         return err or out or f"Exited with code {code}", False

#     except Exception as e:
#         _ssh_client = None  # force reconnect next time
#         return f"SSH error: {e}", False


# def fetch_home_dir() -> str:
#     """Ask the remote shell for the real home directory."""
#     try:
#         output, ok = run_ssh("echo $HOME")
#         if ok and output.startswith("/"):
#             return output.strip()
#     except Exception:
#         pass
#     return f"/home/{SSH_USER or 'user'}"


# def run_in_dir(cmd: str, current_dir: str) -> tuple[str, bool]:
#     """Run a command relative to current_dir on the remote host."""
#     full = f"cd {shlex.quote(current_dir)} && {cmd}"
#     return run_ssh(full)





# import shlex
# from pathlib import Path
# import paramiko
# from config import SERVERS

# # One persistent connection per server
# _connections: dict[str, paramiko.SSHClient] = {}


# # def _make_client(server: dict) -> paramiko.SSHClient:
# #     ssh = paramiko.SSHClient()

# #     known_hosts = Path.home() / ".ssh" / "known_hosts"
# #     if known_hosts.exists():
# #         ssh.load_host_keys(str(known_hosts))
# #     ssh.set_missing_host_key_policy(paramiko.RejectPolicy())

# #     kwargs = {"username": server["user"], "timeout": 10}
# #     if server.get("key"):
# #         kwargs["key_filename"] = server["key"]
# #     else:
# #         kwargs["password"] = server["password"]

# #     ssh.connect(server["host"], **kwargs)
# #     return ssh
# def _make_client(server: dict) -> paramiko.SSHClient:
#     ssh = paramiko.SSHClient()

#     known_hosts = Path.home() / ".ssh" / "known_hosts"
#     if known_hosts.exists():
#         ssh.load_host_keys(str(known_hosts))

#     ssh.set_missing_host_key_policy(paramiko.RejectPolicy())

#     # ✅ FORCE KEY ONLY
#     kwargs = {
#         "hostname": server["host"],
#         "username": server["user"],
#         "key_filename": server["key"],
#         "timeout": 10
#     }

#     print(f"[SSH] Connecting to {server['name']} using key: {server['key']}")

#     ssh.connect(**kwargs)
#     return ssh


# def get_ssh(server: dict) -> paramiko.SSHClient:
#     """Return a live SSH connection for the given server, reconnecting if dropped."""
#     name = server["name"]
#     try:
#         conn = _connections.get(name)
#         if conn and conn.get_transport() and conn.get_transport().is_active():
#             return conn
#     except Exception:
#         pass
#     _connections[name] = _make_client(server)
#     return _connections[name]


# def run_ssh(cmd: str, server: dict) -> tuple[str, bool]:
#     """Execute a command on the given server."""
#     try:
#         ssh = get_ssh(server)
#         _, stdout, stderr = ssh.exec_command(cmd, timeout=30)
#         out  = stdout.read().decode(errors="replace").strip()
#         err  = stderr.read().decode(errors="replace").strip()
#         code = stdout.channel.recv_exit_status()

#         if code == 0:
#             return out or "(command completed, no output)", True
#         return err or out or f"Exited with code {code}", False

#     except Exception as e:
#         _connections.pop(server["name"], None)  # force reconnect next time
#         return f"SSH error: {e}", False


# def fetch_home_dir(server: dict) -> str:
#     """Get the home directory on the given server."""
#     try:
#         output, ok = run_ssh("echo $HOME", server)
#         if ok and output.startswith("/"):
#             return output.strip()
#     except Exception:
#         pass
#     return f"/home/{server['user']}"


# def run_in_dir(cmd: str, current_dir: str, server: dict) -> tuple[str, bool]:
#     """Run a command relative to current_dir on the given server."""
#     full = f"cd {shlex.quote(current_dir)} && {cmd}"
#     return run_ssh(full, server)


# def close_all():
#     """Close all open SSH connections cleanly."""
#     for name, conn in _connections.items():
#         try:
#             conn.close()
#             print(f"[SSH] Closed connection to {name}")
#         except Exception:
#             pass
#     _connections.clear()


# ssh_client.py

import shlex
from pathlib import Path
import paramiko

_connections: dict[str, paramiko.SSHClient] = {}


def _make_client(server: dict) -> paramiko.SSHClient:

    ssh = paramiko.SSHClient()

    known_hosts = Path.home() / ".ssh" / "known_hosts"

    if known_hosts.exists():
        ssh.load_host_keys(str(known_hosts))

    ssh.set_missing_host_key_policy(
        paramiko.AutoAddPolicy()
    )

    kwargs = {
        "hostname": server["host"],
        "username": server["user"],
        "timeout": 15,
    }

    if server.get("key"):

        kwargs["key_filename"] = server["key"]

        auth_method = f"SSH key: {server['key']}"

    elif server.get("password"):

        kwargs["password"] = server["password"]

        auth_method = "password authentication"

    else:
        raise ValueError(
            "No SSH key or password configured."
        )

    print(
        f"[SSH] Connecting to "
        f"{server['name']} "
        f"using {auth_method}"
    )

    ssh.connect(**kwargs)

    print(
        f"[SUCCESS] Connected to "
        f"{server['host']}"
    )

    return ssh


def get_ssh(server: dict) -> paramiko.SSHClient:

    name = server["name"]

    try:

        conn = _connections.get(name)

        if (
            conn
            and conn.get_transport()
            and conn.get_transport().is_active()
        ):
            return conn

    except Exception:
        pass

    _connections[name] = _make_client(server)

    return _connections[name]


def run_ssh(cmd: str, server: dict) -> tuple[str, bool]:

    try:

        ssh = get_ssh(server)

        print(f"\n[COMMAND]\n{cmd}\n")

        _, stdout, stderr = ssh.exec_command(
            cmd,
            timeout=60
        )

        out = stdout.read().decode(
            errors="replace"
        ).strip()

        err = stderr.read().decode(
            errors="replace"
        ).strip()

        code = stdout.channel.recv_exit_status()

        if code == 0:

            return (
                out or "(command completed successfully)",
                True
            )

        return (
            err or out or f"Exited with code {code}",
            False
        )

    except Exception as e:

        _connections.pop(server["name"], None)

        return (f"SSH error: {e}", False)


def fetch_home_dir(server: dict) -> str:

    output, ok = run_ssh("echo $HOME", server)

    if ok and output.startswith("/"):
        return output.strip()

    return f"/home/{server['user']}"


def run_in_dir(
    cmd: str,
    current_dir: str,
    server: dict
) -> tuple[str, bool]:

    full = (
        f"cd {shlex.quote(current_dir)} "
        f"&& {cmd}"
    )

    return run_ssh(full, server)


def close_all():

    for name, conn in _connections.items():

        try:

            conn.close()

            print(
                f"[SSH] Closed connection to {name}"
            )

        except Exception:
            pass

    _connections.clear()





# """
# ssh_client.py

# Handles SSH connection and remote command execution.
# Sudo password is sourced from password_manager — NEVER from the AI or config directly.
# """

# import shlex
# import logging
# from pathlib import Path
# import paramiko
# from config import SSH_HOST, SSH_USER, SSH_KEY
# import password_manager

# logging.getLogger("paramiko").setLevel(logging.WARNING)

# _ssh_client: paramiko.SSHClient | None = None


# def _resolve_host_key_policy(ssh: paramiko.SSHClient) -> None:
#     """
#     Trust On First Use (TOFU):
#       - Known host → strict RejectPolicy
#       - Unknown host → accept once and save to known_hosts
#     """
#     known_hosts_path = Path.home() / ".ssh" / "known_hosts"
#     known_hosts_path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)

#     if known_hosts_path.exists():
#         ssh.load_host_keys(str(known_hosts_path))

#     host_already_known = (
#         known_hosts_path.exists()
#         and SSH_HOST in ssh.get_host_keys()
#     )

#     if host_already_known:
#         ssh.set_missing_host_key_policy(paramiko.RejectPolicy())
#         print(f"[SSH] Host key verified from known_hosts.")
#     else:
#         ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
#         print(f"[SSH] New host — key will be saved to known_hosts.")


# def _make_ssh_client() -> paramiko.SSHClient:
#     """Create a fully authenticated SSHClient."""
#     ssh = paramiko.SSHClient()
#     _resolve_host_key_policy(ssh)

#     connect_kwargs: dict = {
#         "hostname":      SSH_HOST,
#         "username":      SSH_USER,
#         "timeout":       10,
#         "allow_agent":   True,
#         "look_for_keys": True,
#     }

#     if SSH_KEY:
#         connect_kwargs["key_filename"] = SSH_KEY
#         print(f"[SSH] Connecting to {SSH_HOST} using key: {SSH_KEY}")
#     else:
#         ssh_pass = password_manager.get_ssh_password()
#         if ssh_pass:
#             connect_kwargs["password"] = ssh_pass
#             print(f"[SSH] Connecting to {SSH_HOST} using password.")
#         else:
#             print(f"[SSH] Connecting to {SSH_HOST} via ssh-agent / default keys.")

#     try:
#         ssh.connect(**connect_kwargs)
#     except paramiko.AuthenticationException:
#         raise ConnectionError(
#             f"[FATAL] Authentication failed for '{SSH_USER}@{SSH_HOST}'.\n"
#             f"  → Check your SSH password or key.\n"
#             f"  → For root: ensure PermitRootLogin yes in /etc/ssh/sshd_config"
#         )
#     except paramiko.SSHException as e:
#         raise ConnectionError(f"[FATAL] SSH negotiation failed: {e}")
#     except TimeoutError:
#         raise ConnectionError(
#             f"[FATAL] Connection to '{SSH_HOST}' timed out — check host and port 22."
#         )
#     except Exception as e:
#         raise ConnectionError(f"[FATAL] Could not connect to '{SSH_HOST}': {e}")

#     known_hosts_path = Path.home() / ".ssh" / "known_hosts"
#     ssh.save_host_keys(str(known_hosts_path))
#     print(f"[SSH] Connected  →  {SSH_USER}@{SSH_HOST}")
#     return ssh


# def get_ssh() -> paramiko.SSHClient:
#     """Return a live SSH connection, reconnecting transparently if dropped."""
#     global _ssh_client
#     try:
#         if (
#             _ssh_client
#             and _ssh_client.get_transport()
#             and _ssh_client.get_transport().is_active()
#         ):
#             return _ssh_client
#     except Exception:
#         pass
#     _ssh_client = _make_ssh_client()
#     return _ssh_client


# def run_ssh(cmd: str) -> tuple[str, bool]:
#     """
#     Execute a command on the remote host.

#     If the command starts with 'sudo', rewrites it as:
#         sudo -S -p '' <rest of command>
#     and feeds the sudo password from password_manager via stdin.
#     The password never appears in the command string or logs.

#     Returns (output: str, success: bool).
#     """
#     global _ssh_client
#     try:
#         ssh = get_ssh()

#         # ── sudo password injection 
#         actual_cmd    = cmd
#         sudo_password = None

#         tokens = cmd.strip().split(None, 1)
#         if tokens and tokens[0] == "sudo":
#             sudo_password = password_manager.get_sudo_password()
#             if sudo_password:
#                 rest       = tokens[1] if len(tokens) > 1 else ""
#                 actual_cmd = f"sudo -S -p '' {rest}"
#             else:
#                 # No sudo password available — try anyway (passwordless sudo / root)
#                 actual_cmd = cmd

#         # ── execute 
#         stdin, stdout, stderr = ssh.exec_command(actual_cmd, timeout=30, get_pty=False)

#         if sudo_password:
#             try:
#                 stdin.write(sudo_password + "\n")
#                 stdin.flush()
#             except OSError:
#                 pass

#         out  = stdout.read().decode(errors="replace").strip()
#         err  = stderr.read().decode(errors="replace").strip()
#         code = stdout.channel.recv_exit_status()

#         # Strip sudo noise from stderr
#         if sudo_password:
#             err_lines = [
#                 line for line in err.splitlines()
#                 if not line.strip().startswith(sudo_password)
#                 and "sudo:" not in line.lower()
#             ]
#             err = "\n".join(err_lines).strip()

#         if code == 0:
#             return out or "(command completed, no output)", True
#         return err or out or f"Exited with code {code}", False

#     except Exception as e:
#         _ssh_client = None
#         return f"SSH error: {e}", False


# def fetch_home_dir() -> str:
#     """Ask the remote shell for the real home directory."""
#     try:
#         output, ok = run_ssh("echo $HOME")
#         if ok and output.startswith("/"):
#             return output.strip()
#     except Exception:
#         pass
#     return "/root" if SSH_USER == "root" else f"/home/{SSH_USER or 'user'}"


# def run_in_dir(cmd: str, current_dir: str) -> tuple[str, bool]:
#     """Run a command scoped to current_dir on the remote host."""
#     full = f"cd {shlex.quote(current_dir)} && {cmd}"
#     return run_ssh(full)