import os
import re
from datetime import datetime
from getpass import getpass
from netmiko import ConnectHandler

COMMANDS = [
    "ip -brief addr",
    "ip route",
    "uname -a",
]

PROMPT_PATTERN = r"anam@Saman:.*\$"
ANSI_RE = re.compile(r"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b\[[0-?]*[ -/]*[@-~]")

def clean_output(text: str) -> str:
    return ANSI_RE.sub("", text).replace("\r", "").strip()

device = {
    "device_type": "linux",
    "host": "172.21.34.117",
    "port": 2222,
    "username": "anam",
    "password": getpass("Ubuntu password: "),
}

conn = ConnectHandler(**device)

try:
    raw_hostname = conn.send_command("hostname", expect_string=PROMPT_PATTERN)
    hostname_lines = [line.strip() for line in clean_output(raw_hostname).splitlines() if line.strip()]
    hostname = re.sub(r"[^A-Za-z0-9._-]", "_", hostname_lines[-2] if len(hostname_lines) >= 2 else hostname_lines[-1])

    backup_lines = [f"Device: {hostname}", f"Host: {device['host']}:{device['port']}", ""]
    for cmd in COMMANDS:
        output = clean_output(conn.send_command(cmd, expect_string=PROMPT_PATTERN))
        backup_lines.append(f"===== {cmd} =====")
        backup_lines.append(output)
        backup_lines.append("")

    backup_text = "\n".join(backup_lines)
finally:
    conn.disconnect()
    print("SSH session disconnected.")

os.makedirs("backups", exist_ok=True)
stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
filename = os.path.join("backups", f"{hostname}_{stamp}.txt")

with open(filename, "w", encoding="utf-8") as f:
    f.write(backup_text)

print("Backup saved:", filename)