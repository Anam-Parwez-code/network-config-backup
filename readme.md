\# Network Config Backup (Python + Netmiko)



A Python script that connects to network devices over SSH, runs a list of

commands, and saves the output as a timestamped backup file.



\## Features

\- Devices and commands defined in `devices.yaml` (no code change to add a device)

\- Works with Linux (`linux`) and Cisco IOS (`cisco\_ios`) device types

\- Timestamped backup per device: `backups/<name>\_<date>\_<time>.txt`

\- One device failing does not stop the others

\- Success and failure written to `backup.log`

\- Password read from `.env`, never stored in the code



\## Setup

&#x20;   python -m venv venv

&#x20;   .\\venv\\Scripts\\Activate.ps1

&#x20;   pip install netmiko pyyaml python-dotenv

&#x20;   copy .env.example .env      (then put your real password in .env)



\## Run

&#x20;   python backup.py



\## Tested on

Ubuntu (WSL2) acting as a practice device with the OpenSSH server.

A second entry in `devices.yaml` points to an unreachable address to test

the failure handling (it is logged and skipped).



\## What I learned

\- Netmiko waits for the device prompt to know a command has finished

\- Using `try/except` per device so one failure does not stop the run

\- Keeping secrets out of Git with `.env` and `.gitignore`

