from getpass import getpass
from netmiko import ConnectHandler

device = {
    "device_type": "linux",
    "host": "172.21.34.117",
    "port": 2222,
    "username": "anam",
    "password": getpass("Ubuntu password: "),
}

conn = ConnectHandler(**device)
print("Prompt:", conn.find_prompt())
print("Hostname:", conn.send_command("hostname", expect_string=r"anam@Saman:.*\$"))
print("System:", conn.send_command("uname -a", expect_string=r"anam@Saman:.*\$"))
conn.disconnect()
print("Done, connection closed.")