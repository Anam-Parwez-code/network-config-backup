import logging
import os
import re
from datetime import datetime
from getpass import getpass

import yaml
from dotenv import load_dotenv
from netmiko import ConnectHandler

load_dotenv()

logging.basicConfig(
    filename="backup.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

PROMPT_PATTERN = r"anam@Saman:.*\$"
ANSI_RE = re.compile(r"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b\[[0-?]*[ -/]*[@-~]")


def clean_output(text: str) -> str:
    return ANSI_RE.sub("", text).replace("\r", "").strip()


def sanitize_filename(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]", "_", name).strip("_") or "device"


def main() -> None:
    password = os.getenv("DEVICE_PASSWORD") or getpass("Device password: ")

    with open("devices.yaml", "r", encoding="utf-8") as f:
        devices = yaml.safe_load(f)["devices"]

    os.makedirs("backups", exist_ok=True)
    ok, failed = [], []

    for dev in devices:
        raw_name = dev["name"]
        safe_name = sanitize_filename(raw_name)
        port = dev.get("port", 22)
        print(f"--> {raw_name} ({dev['host']}:{port}) ...")

        conn = None
        lines = []
        try:
            conn = ConnectHandler(
                device_type=dev["device_type"],
                host=dev["host"],
                port=port,
                username=dev["username"],
                password=password,
                conn_timeout=5,
                banner_timeout=5,
                auth_timeout=5,
            )

            lines = [f"Device: {raw_name}", f"Host: {dev['host']}:{port}", ""]
            for cmd in dev.get("commands", []):
                if dev["device_type"] == "linux":
                    raw = conn.send_command(cmd, expect_string=PROMPT_PATTERN)
                else:
                    raw = conn.send_command(cmd)
                lines.append(f"===== {cmd} =====")
                lines.append(clean_output(raw))
                lines.append("")
        except Exception as e:
            print(f"    FAILED: {type(e).__name__}")
            logging.error("%s backup FAILED: %s", raw_name, e)
            failed.append(raw_name)
            continue
        finally:
            if conn is not None:
                conn.disconnect()

        stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = os.path.join("backups", f"{safe_name}_{stamp}.txt")
        with open(filename, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        print(f"    OK, saved: {filename}")
        logging.info("%s backup OK -> %s", raw_name, filename)
        ok.append(raw_name)

    print(f"\nSummary: {len(ok)} OK, {len(failed)} failed")
    if failed:
        print("Failed devices:", ", ".join(failed))


if __name__ == "__main__":
    main()