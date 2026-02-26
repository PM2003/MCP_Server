"""
Command Simulator — Simulates realistic hacking terminal output.
"""
import random
from typing import Optional

SIMULATED_COMMANDS = {
    "nmap": """Starting Nmap 7.94 ( https://nmap.org )
Nmap scan report for {target}
Host is up ({latency}s latency).

PORT      STATE  SERVICE      VERSION
22/tcp    open   ssh          OpenSSH 8.2p1 Ubuntu
80/tcp    open   http         Apache httpd 2.4.52
443/tcp   open   https        Apache httpd 2.4.52
3306/tcp  open   mysql        MySQL 5.7.39
5900/tcp  open   vnc          VNC (protocol 3.8)
8080/tcp  open   http-proxy   Nginx 1.18.0

Nmap done: 1 IP address (1 host up) scanned in {scan_time}s""",

    "gobuster": """===============================================================
Gobuster v3.6 by OJ Reeves
===============================================================
[+] Url: http://{target}
[+] Threads: 30
[+] Wordlist: /usr/share/wordlists/dirb/common.txt
===============================================================
/admin          (Status: 301) [Size: 312]
/backup         (Status: 200) [Size: 10240]
/config         (Status: 403) [Size: 278]
/dashboard      (Status: 200) [Size: 8192]
/login          (Status: 200) [Size: 2048]
/api/v1         (Status: 200) [Size: 512]
/secret         (Status: 200) [Size: 756]
/.env           (Status: 200) [Size: 128]
===============================================================
Finished""",

    "sqlmap": """        ___
       __H__
 ___ ___[)]_____ ___ ___  {1.7.8}
|_ -| . [,]     | .'| . |
|___|_  [.]_|_|_|__,|  _|
      |_|V...       |_|
https://sqlmap.org

[INFO] testing connection to target
[INFO] target URL content is stable
[INFO] GET parameter 'id' is dynamic
[WARNING] heuristic test shows parameter 'id' might be injectable
[INFO] testing 'AND boolean-based blind'
[CRITICAL] identified injection point:
  Parameter: id (GET)
  Type: boolean-based blind
  Payload: id=1 AND 1=1-- -

[INFO] fetching databases
available databases [3]:
[*] information_schema
[*] mysql
[*] {dbname}

[INFO] dumping table: users
| id | username | password_hash              | role  |
|----|----------|----------------------------|-------|
| 1  | admin    | 5f4dcc3b5aa765d61d8327de   | admin |
| 2  | {user}   | {passhash}                 | user  |""",

    "hydra": """Hydra v9.4 (c) 2022 by van Hauser/THC
Hydra (https://github.com/vanhauser-thc/thc-hydra)

[DATA] attacking {service}://{target}/
[STATUS] {speed} tries/min, {tries} tried
[{port}][{service}] host: {target}  login: {user}  password: {password}
1 of 1 target successfully completed, 1 valid password found.

Hydra finished.""",

    "metasploit": """       =[ metasploit v6.3.25 ]
+ -- --=[ 2362 exploits ]

msf6 > use {module}
msf6 exploit > set RHOSTS {target}
RHOSTS => {target}
msf6 exploit > set LHOST {lhost}
LHOST => {lhost}
msf6 exploit > run

[*] Started reverse TCP handler on {lhost}:4444
[*] Sending stage to {target}
[*] Meterpreter session 1 opened

meterpreter > sysinfo
Computer  : {hostname}
OS        : {os}
User      : {user}
Meterpreter: x64/linux""",

    "wireshark": """tshark: Capturing on 'eth0'
  1  0.000 {src} -> {target}  TCP SYN
  2  0.001 {target} -> {src}  TCP SYN-ACK
  3  0.002 {src} -> {target}  HTTP GET /login
  4  0.009 {target} -> {src}  HTTP 200 OK
  5  0.015 {src} -> {target}  HTTP POST credentials

[ALERT] Cleartext credentials detected:
  Username: {user}
  Password: {password}""",

    "aircrack-ng": """Aircrack-ng 1.7

[00:00:01] 1024/10000 keys tested (1024.00 k/s)
[00:00:03] 3841/10000 keys tested
[00:00:07] 7362/10000 keys tested

KEY FOUND! [ {password} ]

Master Key     : A1 B2 C3 D4 E5 F6 07 08
Transient Key  : 09 0A 0B 0C 0D 0E 0F 10""",

    "msfvenom": """[-] No platform was selected, choosing Msf::Module::Platform::Linux
[-] No arch selected, selecting arch: x64
No encoder specified, outputting raw payload
Payload size: 177 bytes
Final size of elf file: 8792 bytes
Saved as: {output}""",

    "hashcat": """hashcat (v6.2.6)

Dictionary cache hit:
* Filename..: /usr/share/wordlists/rockyou.txt
* Passwords.: 14344391

5f4dcc3b5aa765d61d8327de:{password}

Session..........: hashcat
Status...........: Cracked
Hash.Type........: MD5
Time.Started.....: {time}
Time.Estimated...: 0 secs

Started: {time}
Stopped: {time}""",

    "tcpdump": """tcpdump: verbose output suppressed
listening on eth0, link-type EN10MB
{time} IP {src}.{sport} > {target}.80: Flags [S]
{time} IP {target}.80 > {src}.{sport}: Flags [S.]
{time} IP {src}.{sport} > {target}.80: Flags [.]
[CAPTURED] ATC Beacon Packet:
  Freq: 119.5 MHz  Flight: CX-447
  ALT: 35000ft  HDG: 247  SPD: 480kts""",

    "ping": """PING {target} ({target}): 56 data bytes
64 bytes from {target}: icmp_seq=0 ttl=64 time={latency} ms
64 bytes from {target}: icmp_seq=1 ttl=64 time=1.23 ms
64 bytes from {target}: icmp_seq=2 ttl=64 time=0.98 ms

--- {target} ping statistics ---
3 packets transmitted, 3 received, 0% packet loss""",

    "ssh": """Warning: Permanently added '{target}' (ECDSA) to the list of known hosts.
{user}@{target}'s password: 
Welcome to Ubuntu 20.04.5 LTS

Last login: Mon Jan 15 03:22:11 2024
{user}@{hostname}:~$""",

    "curl": """  % Total    % Received  Xferd  Average Speed
100  2048  100  2048    0     0   4096      0

HTTP/1.1 200 OK
Content-Type: application/json

{"status":"ok","data":{"token":"{token}","role":"admin"}}""",

    "steghide": """steghide embed
covering file: vacation.jpg
embedding file: {output}
Using passphrase: ****
Done.

steghide info vacation.jpg
  format: jpeg
  capacity: 34.0 KB
  embedded files:
    "{output}": 28.4 KB""",

    "help": """WARGAMING TERMINAL v2.0 — Available Tools:

  RECONNAISSANCE:
    nmap <target>        — Port & service scanner
    ping <target>        — Host availability check
    tcpdump              — Packet capture & analysis
    wireshark            — Deep packet inspection

  WEB ATTACKS:
    gobuster <target>    — Directory brute force
    sqlmap <target>      — SQL injection tester
    curl <url>           — HTTP request tool

  EXPLOITATION:
    metasploit           — Framework for exploitation
    hydra <target>       — Login brute force
    msfvenom             — Payload generator
    ssh <user@target>    — Secure shell access

  POST-EXPLOITATION:
    hashcat              — Password cracker
    steghide             — Steganography tool
    aircrack-ng          — WiFi password cracker

  Type any tool name to simulate its execution.
  Type 'hint' for current mission objective hint."""
}


class CommandSimulator:
    def simulate(self, command: str, params: Optional[dict] = None) -> str:
        params = params or {}
        base_cmd = command.strip().lower().split()[0] if command.strip() else ""

        defaults = {
            "target": "192.168.1.100",
            "src": "10.10.14.5",
            "latency": f"0.0{random.randint(10,99)}",
            "scan_time": f"{random.uniform(1.5, 8.0):.2f}",
            "dbname": "corporate_db",
            "user": "admin",
            "passhash": "482c811da5d5b4bc6d497ffa98491e38",
            "password": "P@ssw0rd2024!",
            "service": "ssh",
            "port": "22",
            "tries": str(random.randint(1000, 5000)),
            "speed": str(random.randint(800, 1400)),
            "module": "exploit/multi/handler",
            "lhost": "10.10.14.5",
            "hostname": "CORP-SERVER-01",
            "os": "Ubuntu 20.04.5 LTS",
            "sport": str(random.randint(40000, 60000)),
            "output": "payload.elf",
            "token": "eyJhbGciOiJIUzI1NiJ9.e30.abc123",
            "time": "12:34:56",
        }
        defaults.update(params)

        if base_cmd in SIMULATED_COMMANDS:
            try:
                return SIMULATED_COMMANDS[base_cmd].format(**defaults)
            except KeyError:
                return SIMULATED_COMMANDS[base_cmd]
        elif base_cmd == "hint":
            return "[HINT] Check the mission objective above. Type 'help' for available tools."
        elif base_cmd == "clear":
            return "__CLEAR__"
        elif base_cmd in ("ls", "dir"):
            return "drwxr-xr-x  tools/\ndrwxr-xr-x  loot/\n-rw-r--r--  notes.txt\n-rwxr-xr-x  exploit.py"
        elif base_cmd == "cat":
            return "[FILE CONTENTS]\nTarget: See mission briefing\nCredentials: Pending extraction\nStatus: ACTIVE"
        elif base_cmd == "whoami":
            return "root"
        elif base_cmd == "ifconfig" or base_cmd == "ip":
            return "eth0: flags=4163<UP,BROADCAST,RUNNING,MULTICAST>\n  inet 10.10.14.5  netmask 255.255.254.0"
        else:
            return f"bash: {command}: simulated ─ execution complete."

    def get_available_commands(self):
        return list(SIMULATED_COMMANDS.keys())
