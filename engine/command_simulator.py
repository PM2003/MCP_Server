"""
Command Simulator — Simulates realistic hacking terminal output.
"""

import time
import random
from typing import Optional


SIMULATED_COMMANDS = {
    "nmap": {
        "description": "Network port scanner",
        "output_template": """Starting Nmap 7.94 ( https://nmap.org )
Nmap scan report for {target}
Host is up (0.{latency}s latency).

PORT     STATE  SERVICE      VERSION
22/tcp   open   ssh          OpenSSH 8.2p1
80/tcp   open   http         Apache httpd 2.4.41
443/tcp  open   https        Apache httpd 2.4.41
3306/tcp open   mysql        MySQL 5.7.32
8080/tcp closed http-proxy

Nmap done: 1 IP address (1 host up) scanned in {scan_time}s"""
    },
    "sqlmap": {
        "description": "SQL injection testing tool",
        "output_template": """        ___
       __H__
 ___ ___[(]_____ ___ ___  {{1.7.8}}
|_ -| . [)]     | .'| . |
|___|_  [']_|_|_|__,|  _|
      |_|V...       |_|   https://sqlmap.org

[*] starting @ {time}
[INFO] testing connection to the target URL
[INFO] testing if the target URL content is stable
[INFO] target URL content is stable
[INFO] testing if GET parameter 'id' is dynamic
[INFO] GET parameter 'id' is dynamic
[WARNING] heuristic (basic) test shows that GET parameter 'id' might be injectable
[INFO] testing for SQL injection on GET parameter 'id'
[INFO] testing 'AND boolean-based blind - WHERE or HAVING clause'
[INFO] GET parameter 'id' appears to be 'AND boolean-based blind' injectable
[INFO] found: 'MySQL >= 5.0.12 AND time-based blind'
[CRITICAL] identified the following injection point:
Parameter: id (GET)
    Type: boolean-based blind
    Payload: id=1 AND 1=1-- -

[INFO] fetching database names
available databases [3]:
[*] information_schema
[*] mysql  
[*] {dbname}
"""
    },
    "hydra": {
        "description": "Login brute force tool",
        "output_template": """Hydra v9.4 (c) 2022 by van Hauser/THC

[INFO] Attacking {target} with {threads} tasks
[DATA] max {threads} tasks per 1 server, overall {threads} tasks
[DATA] attacking {service}://{target}/
[STATUS] 820 of 14344398 tried, {speed}/sec
[STATUS] 1640 of 14344398 tried, {speed}/sec  
[{port}][{service}] host: {target}   login: {user}   password: {password}
1 of 1 target successfully completed, 1 valid password found"""
    },
    "metasploit": {
        "description": "Exploitation framework",
        "output_template": """       =[ metasploit v6.3.25-dev                          ]
+ -- --=[ 2362 exploits - 1229 auxiliary - 413 post       ]
+ -- --=[ 1390 payloads - 46 encoders - 11 nops            ]
+ -- --=[ 9 evasion                                        ]

msf6 > use {module}
msf6 exploit({exploit_name}) > set RHOSTS {target}
RHOSTS => {target}
msf6 exploit({exploit_name}) > set LHOST {lhost}
LHOST => {lhost}
msf6 exploit({exploit_name}) > run

[*] Started reverse TCP handler on {lhost}:4444
[*] Sending stage ({payload_size} bytes) to {target}
[*] Meterpreter session 1 opened ({lhost}:4444 -> {target}:49821)

meterpreter > sysinfo
Computer  : {hostname}
OS        : {os}
Meterpreter: x64/linux"""
    },
    "gobuster": {
        "description": "Directory brute force tool",
        "output_template": """===============================================================
Gobuster v3.6
by OJ Reeves (@TheColonial) & Christian Meike (@_cmeike_)
===============================================================
[+] Url:                     http://{target}
[+] Threads:                 {threads}
[+] Wordlist:                /usr/share/wordlists/dirb/common.txt
[+] Status codes:            200,204,301,302,307,401,403

Starting gobuster in directory enumeration mode
===============================================================
/admin                (Status: 301) [Size: 312]
/backup               (Status: 200) [Size: 1024]
/config               (Status: 403) [Size: 278]
/login                (Status: 200) [Size: 2048]
/uploads              (Status: 301) [Size: 315]
/.htaccess            (Status: 403) [Size: 278]
/secret               (Status: 200) [Size: 756]
===============================================================
2023/Progress: 4614/4614 (100.00%) | ETA: 0s
==============================================================="""
    },
    "wireshark": {
        "description": "Network packet analyzer (CLI: tshark)",
        "output_template": """tshark: Capturing on '{interface}'
    1 0.000000 {src} → {target} TCP 74 {sport} → 80 [SYN]
    2 0.001203 {target} → {src} TCP 74 80 → {sport} [SYN, ACK]
    3 0.001300 {src} → {target} TCP 66 {sport} → 80 [ACK]
    4 0.002100 {src} → {target} HTTP 142 GET /login HTTP/1.1
    5 0.005200 {target} → {src} HTTP 890 HTTP/1.1 200 OK
[CAPTURED] Credentials in plaintext: admin:{password}"""
    },
    "setoolkit": {
        "description": "Social Engineering Toolkit",
        "output_template": """[---]
  The Social-Engineer Toolkit (SET)
  Created by: David Kennedy (ReL1K)
  Version: 8.0.3
[---]

Select from the menu:
   1) Social-Engineering Attacks
   2) Penetration Testing (Fast-Track)
   3) Third Party Modules

Selected: 1 - Social Engineering Attacks
  > 1) Spear-Phishing Attack Vectors
  > 2) Website Attack Vectors

Selected: Credential Harvester
[*] Cloning site: {target_site}
[*] Phishing server started on port 80
[*] Waiting for connections...
[*] Got connection from: {victim_ip}
[*] Captured credentials:
    Username: {victim_user}
    Password: {victim_pass}"""
    }
}


class CommandSimulator:
    """Simulates hacking command output for the game."""

    def __init__(self, typing_speed: float = 0.02):
        self.typing_speed = typing_speed

    def simulate(self, command: str, params: Optional[dict] = None) -> str:
        """Generate simulated output for a command."""
        params = params or {}
        defaults = {
            "target": "192.168.1.100",
            "target_site": "corporate-portal.com",
            "latency": str(random.randint(10, 99)),
            "scan_time": str(round(random.uniform(1.5, 8.0), 2)),
            "time": "12:34:56",
            "dbname": "corporate_db",
            "threads": "16",
            "speed": f"{random.randint(800, 1200)}",
            "port": "22",
            "service": "ssh",
            "user": "admin",
            "password": "P@ssw0rd123",
            "module": "exploit/multi/handler",
            "exploit_name": "ms17_010_eternalblue",
            "lhost": "10.10.14.5",
            "payload_size": "175686",
            "hostname": "CORP-WORKSTATION-01",
            "os": "Windows 10 (Build 19041)",
            "interface": "eth0",
            "src": "10.10.14.5",
            "sport": str(random.randint(40000, 60000)),
            "victim_ip": "192.168.1.105",
            "victim_user": "john.doe",
            "victim_pass": "Summer2024!"
        }
        defaults.update(params)

        cmd_key = command.lower().split()[0] if command else ""
        if cmd_key in SIMULATED_COMMANDS:
            template = SIMULATED_COMMANDS[cmd_key]["output_template"]
            try:
                return template.format(**defaults)
            except KeyError:
                return template
        return f"bash: {command}: simulated execution complete."

    def get_available_commands(self) -> list:
        """Get list of available simulated commands."""
        return list(SIMULATED_COMMANDS.keys())
