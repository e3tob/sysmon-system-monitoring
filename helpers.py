import json
import os
import platform
import socket
import time
from datetime import datetime
from pathlib import Path
import psutil


RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"

NEON_CYAN = "\033[38;2;0;245;255m"
NEON_BLUE = "\033[38;2;0;155;255m"
NEON_DEEP = "\033[38;2;0;95;190m"

GREEN = "\033[38;2;0;255;140m"
YELLOW = "\033[38;2;255;210;0m"
RED = "\033[38;2;255;65;95m"
WHITE = "\033[38;2;235;248;255m"


def enable_terminal_colors():
    if os.name == "nt":
        os.system("")


def banner():
    art = rf"""{NEON_CYAN}{BOLD}
   ____            _                 __  __             _ _             _
  / ___| _   _ ___| |_ ___ _ __ ___ |  \/  | ___  _ __ (_) |_ ___  _ __(_)_ __   __ _
  \___ \| | | / __| __/ _ \ '_ ` _ \| |\/| |/ _ \| '_ \| | __/ _ \| '__| | '_ \ / _` |
   ___) | |_| \__ \ ||  __/ | | | | | |  | | (_) | | | | | || (_) | |  | | | | | (_| |
  |____/ \__, |___/\__\___|_| |_| |_|_|  |_|\___/|_| |_|_|\__\___/|_|  |_|_| |_|\__, |
         |___/                                                                   |___/
{RESET}{NEON_BLUE}  [ {NEON_CYAN}{BOLD}SYSTEM MONITORING{RESET}{NEON_BLUE} ]  {NEON_DEEP}│{RESET}  {WHITE}Version v1.0{RESET}
{NEON_CYAN}{"═" * 86}{RESET}"""
    print(art)


def print_info(msg):
    print(f"{NEON_CYAN}{BOLD}[*]{RESET} {WHITE}{msg}{RESET}")


def print_success(msg):
    print(f"{GREEN}{BOLD}[+]{RESET} {WHITE}{msg}{RESET}")


def print_warn(msg):
    print(f"{YELLOW}{BOLD}[!]{RESET} {WHITE}{msg}{RESET}")


def print_error(msg):
    print(f"{RED}{BOLD}[-]{RESET} {WHITE}{msg}{RESET}")


def _print_table(title, headers, rows):
    if not rows:
        print_warn(f"No records to display for: {title}")
        return

    str_rows = [[str(cell) if cell is not None else "-" for cell in r] for r in rows]
    col_widths = [len(h) for h in headers]

    for r in str_rows:
        for i, val in enumerate(r):
            if len(val) > col_widths[i]:
                col_widths[i] = len(val)

    max_col = 34
    col_widths = [min(w, max_col) for w in col_widths]

    def fmt_cell(text, width):
        if len(text) > width:
            return text[: width - 1] + "…"
        return text.ljust(width)

    top = f"{NEON_CYAN}┌" + "┬".join("─" * (w + 2) for w in col_widths) + f"┐{RESET}"
    mid = f"{NEON_BLUE}├" + "┼".join("─" * (w + 2) for w in col_widths) + f"┤{RESET}"
    bot = f"{NEON_CYAN}└" + "┴".join("─" * (w + 2) for w in col_widths) + f"┘{RESET}"

    print(f"\n{NEON_CYAN}{BOLD}▸ {title}{RESET}")
    print(top)
    header_line = (
        f"{NEON_CYAN}│{RESET} "
        + f" {NEON_BLUE}│{RESET} ".join(
            f"{NEON_CYAN}{BOLD}{fmt_cell(h, col_widths[i])}{RESET}"
            for i, h in enumerate(headers)
        )
        + f" {NEON_CYAN}│{RESET}"
    )
    print(header_line)
    print(mid)

    for r in str_rows:
        row_line = (
            f"{NEON_BLUE}│{RESET} "
            + f" {NEON_DEEP}│{RESET} ".join(
                f"{WHITE}{fmt_cell(val, col_widths[i])}{RESET}"
                for i, val in enumerate(r)
            )
            + f" {NEON_BLUE}│{RESET}"
        )
        print(row_line)

    print(bot)
    print(f"{NEON_BLUE}Total records: {NEON_CYAN}{len(str_rows)}{RESET}")


def _print_record_card(title, data_dict):
    print(f"\n{NEON_CYAN}{BOLD}▸ {title}{RESET}")
    print(f"{NEON_CYAN}{'─' * 56}{RESET}")
    for k, v in data_dict.items():
        val_str = "-" if v is None else str(v)
        print(
            f"  {NEON_CYAN}{BOLD}{str(k):<18}{RESET} "
            f"{NEON_BLUE}:{RESET} {WHITE}{val_str}{RESET}"
        )
    print(f"{NEON_CYAN}{'─' * 56}{RESET}")


def _format_bytes(num_bytes):
    if not isinstance(num_bytes, (int, float)) or num_bytes < 0:
        return "-"
    units = ["B", "KB", "MB", "GB", "TB"]
    size = float(num_bytes)
    for unit in units:
        if size < 1024 or unit == units[-1]:
            return f"{size:.2f} {unit}"
        size /= 1024


def path():
    return Path.home() / "Desktop" / "everything"


def creat():
    loc = path() / "proccess"
    loc.mkdir(parents=True, exist_ok=True)

    today = datetime.now().strftime("%Y-%m-%d")
    json_file = loc / f"proccess_{today}.json"

    if not json_file.exists():
        with open(json_file, "w", encoding="utf-8") as f:
            json.dump([], f, indent=4)

    return json_file, today


def check():
    json_file, today = creat()
    return json_file


def add_proccess():
    json_file, today = creat()

    try:
        with open(json_file, "r", encoding="utf-8") as f:
            old_data = json.load(f)
    except (json.JSONDecodeError, OSError) as e:
        print_error(f"Failed to read process log: {e}")
        return

    added_count = 0

    for new_proc in psutil.process_iter(
        ["pid", "ppid", "name", "username", "exe", "cwd", "create_time"]
    ):
        try:
            new_info = new_proc.info

            create_time = (
                datetime.fromtimestamp(new_info["create_time"]).strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
                if new_info.get("create_time")
                else None
            )

            found = False
            for proc in old_data:
                if (
                    proc["PID"] == new_info["pid"]
                    and proc["PPID"] == new_info["ppid"]
                    and proc["NAME"] == new_info["name"]
                    and proc["USERNAME"] == new_info["username"]
                    and proc["EXE"] == new_info["exe"]
                    and proc["CWD"] == new_info["cwd"]
                    and proc["CREATE"] == create_time
                ):
                    found = True
                    break

            if not found:
                old_data.append(
                    {
                        "PID": new_info["pid"],
                        "PPID": new_info["ppid"],
                        "NAME": new_info["name"],
                        "USERNAME": new_info["username"],
                        "EXE": new_info["exe"],
                        "CWD": new_info["cwd"],
                        "CREATE": create_time,
                    }
                )
                added_count += 1

        except (
            psutil.AccessDenied,
            psutil.NoSuchProcess,
            psutil.ZombieProcess,
            TypeError,
            OSError,
        ):
            continue

    try:
        with open(json_file, "w", encoding="utf-8") as f:
            json.dump(old_data, f, indent=4, ensure_ascii=False)
        print_success(f"Synced processes ({added_count} new entry/entries added).")
    except OSError as e:
        print_error(f"Failed to save process log: {e}")


def load_proccess():
    json_file = check()

    try:
        with open(json_file, "r", encoding="utf-8") as f:
            result = json.load(f)
    except (json.JSONDecodeError, OSError) as e:
        print_error(f"Failed to load processes: {e}")
        return

    rows = [
        [
            p.get("PID"),
            p.get("PPID"),
            p.get("NAME"),
            p.get("USERNAME"),
            p.get("CREATE"),
        ]
        for p in result
    ]
    _print_table(
        "Recorded Processes",
        ["PID", "PPID", "NAME", "USER", "CREATED AT"],
        rows,
    )


def system_info_file_create():
    today = datetime.now().strftime("%Y-%m-%d")

    loc = path() / "system_info"
    loc.mkdir(parents=True, exist_ok=True)

    json_file_systeminfo = loc / f"system_info_{today}.json"

    if not json_file_systeminfo.exists():
        with open(json_file_systeminfo, "w", encoding="utf-8") as f:
            json.dump({}, f, indent=4)

    return json_file_systeminfo


def check_system():
    return system_info_file_create()


def systeminfo_add():
    json_file_systeminfo = check_system()

    try:
        with open(json_file_systeminfo, "r", encoding="utf-8") as fr:
            old_data = json.load(fr)
    except (json.JSONDecodeError, OSError) as e:
        print_error(f"Failed to read system info file: {e}")
        return

    vm = psutil.virtual_memory()
    info = {
        "OS": platform.system(),
        "OS_VERSION": platform.version(),
        "ARCHITECTURE": platform.machine(),
        "HOSTNAME": socket.gethostname(),
        "CPU": platform.processor(),
        "CPU_CORES": psutil.cpu_count(),
        "TOTAL_RAM": vm.total,
        "AVAILABLE_RAM": vm.available,
        "BOOT_TIME": datetime.fromtimestamp(psutil.boot_time()).strftime(
            "%Y-%m-%d %H:%M:%S"
        ),
    }

    old_data.update(info)

    try:
        with open(json_file_systeminfo, "w", encoding="utf-8") as fw:
            json.dump(old_data, fw, indent=4, ensure_ascii=False)
        print_success("System information updated.")
    except OSError as e:
        print_error(f"Failed to write system info file: {e}")


def load_systeminfo():
    json_file_systeminfo = check_system()

    try:
        with open(json_file_systeminfo, "r", encoding="utf-8") as f:
            result = json.load(f)
    except (json.JSONDecodeError, OSError) as e:
        print_error(f"Failed to load system info: {e}")
        return

    formatted = dict(result)
    if "TOTAL_RAM" in formatted and isinstance(formatted["TOTAL_RAM"], (int, float)):
        formatted["TOTAL_RAM"] = _format_bytes(formatted["TOTAL_RAM"])
    if "AVAILABLE_RAM" in formatted and isinstance(
        formatted["AVAILABLE_RAM"], (int, float)
    ):
        formatted["AVAILABLE_RAM"] = _format_bytes(formatted["AVAILABLE_RAM"])

    _print_record_card("System Information", formatted)


def cr_connection_file():
    con_dr = path() / "connections"
    con_dr.mkdir(parents=True, exist_ok=True)

    today_date = datetime.now().strftime("%Y-%m-%d")
    json_file = con_dr / f"connections_{today_date}.json"

    if not json_file.exists():
        with open(json_file, "w", encoding="utf-8") as cf:
            json.dump([], cf, indent=4)

    return json_file


def chek_connections_file():
    return cr_connection_file()


def define_connections():
    protocols = {
        socket.SOCK_DGRAM: "UDP",
        socket.SOCK_STREAM: "TCP",
    }

    services = {
        20: "FTP-DATA",
        21: "FTP",
        69: "TFTP",
        115: "SFTP",
        22: "SSH",
        23: "TELNET",
        3389: "RDP",
        5900: "VNC",
        80: "HTTP",
        443: "HTTPS",
        8080: "HTTP-ALT",
        8443: "HTTPS-ALT",
        53: "DNS",
        67: "DHCP-SERVER",
        68: "DHCP-CLIENT",
        123: "NTP",
        161: "SNMP",
        162: "SNMP-TRAP",
        514: "SYSLOG",
        25: "SMTP",
        110: "POP3",
        143: "IMAP",
        465: "SMTPS",
        587: "SMTP-SUBMISSION",
        993: "IMAPS",
        995: "POP3S",
        1433: "MS-SQL",
        1521: "ORACLE",
        3306: "MYSQL",
        5432: "POSTGRESQL",
        27017: "MONGODB",
        139: "NETBIOS",
        445: "SMB",
        2049: "NFS",
        389: "LDAP",
        636: "LDAPS",
        88: "KERBEROS",
        500: "IPSEC-IKE",
        1723: "PPTP",
        1194: "OPENVPN",
        51820: "WIREGUARD",
        1883: "MQTT",
        8883: "MQTT-TLS",
    }

    return protocols, services


def get_address(address):
    if address:
        return address.ip, address.port
    return None, None


def add_connections():
    protocols, services = define_connections()
    json_file = cr_connection_file()

    try:
        with open(json_file, "r", encoding="utf-8") as rf:
            old_data = json.load(rf)
    except (json.JSONDecodeError, OSError) as e:
        print_error(f"Failed to read connections file: {e}")
        return

    try:
        connections = psutil.net_connections(kind="all")
    except (psutil.AccessDenied, OSError) as e:
        print_error(f"Unable to inspect network connections: {e}")
        return

    added_count = 0

    for net in connections:
        try:
            protocol_type = protocols.get(net.type, "UNKNOWN")
            source_ip, source_port = get_address(net.laddr)
            destination_ip, destination_port = get_address(net.raddr)

            service_port = (
                destination_port if destination_port is not None else source_port
            )
            service_type = services.get(service_port, "UNKNOWN")

            new_connection = {
                "PID": net.pid,
                "PROTOCOL": protocol_type,
                "SOURCE_IP": source_ip,
                "SOURCE_PORT": source_port,
                "DESTINATION_IP": destination_ip,
                "DESTINATION_PORT": destination_port,
                "STATUS": net.status,
                "SERVICE": service_type,
            }

            found = False
            for old_connection in old_data:
                if (
                    old_connection["PID"] == new_connection["PID"]
                    and old_connection["PROTOCOL"] == new_connection["PROTOCOL"]
                    and old_connection["SOURCE_IP"] == new_connection["SOURCE_IP"]
                    and old_connection["SOURCE_PORT"] == new_connection["SOURCE_PORT"]
                    and old_connection["DESTINATION_IP"]
                    == new_connection["DESTINATION_IP"]
                    and old_connection["DESTINATION_PORT"]
                    == new_connection["DESTINATION_PORT"]
                ):
                    found = True
                    break

            if not found:
                old_data.append(new_connection)
                added_count += 1

        except (
            psutil.AccessDenied,
            psutil.NoSuchProcess,
            psutil.ZombieProcess,
            OSError,
        ):
            continue

    try:
        with open(json_file, "w", encoding="utf-8") as wf:
            json.dump(old_data, wf, indent=4, ensure_ascii=False)
        print_success(
            f"Synced network connections ({added_count} new entry/entries added)."
        )
    except OSError as e:
        print_error(f"Failed to save connections file: {e}")


def load_connections():
    json_file = chek_connections_file()

    try:
        with open(json_file, "r", encoding="utf-8") as f:
            result = json.load(f)
    except (json.JSONDecodeError, OSError) as e:
        print_error(f"Failed to load connections: {e}")
        return

    rows = [
        [
            c.get("PID"),
            c.get("PROTOCOL"),
            f"{c.get('SOURCE_IP')}:{c.get('SOURCE_PORT')}"
            if c.get("SOURCE_IP")
            else "-",
            f"{c.get('DESTINATION_IP')}:{c.get('DESTINATION_PORT')}"
            if c.get("DESTINATION_IP")
            else "-",
            c.get("STATUS"),
            c.get("SERVICE"),
        ]
        for c in result
    ]
    _print_table(
        "Network Connections",
        ["PID", "PROTO", "SOURCE", "DESTINATION", "STATUS", "SERVICE"],
        rows,
    )


def serch_specefic_pid_for_proccess_monotiring():
    json_file = check()

    try:
        pid = int(input(f"{NEON_CYAN}{BOLD}[?]{RESET} Enter the PID: "))
        with open(json_file, "r", encoding="utf-8") as f:
            old_data = json.load(f)
    except ValueError:
        print_warn("Please enter a valid numeric PID.")
        return
    except (json.JSONDecodeError, OSError) as e:
        print_error(f"Error reading process file: {e}")
        return

    for search in old_data:
        if search.get("PID") == pid:
            _print_record_card(f"Process Details (PID {pid})", search)
            return

    print_warn(f"No process found with PID: {pid}")


def search_connections_by_pid():
    json_file = chek_connections_file()

    try:
        pid = int(input(f"{NEON_CYAN}{BOLD}[?]{RESET} Enter the PID: "))
        with open(json_file, "r", encoding="utf-8") as f:
            old_data = json.load(f)
    except ValueError:
        print_warn("Please enter a valid numeric PID.")
        return
    except (json.JSONDecodeError, OSError) as e:
        print_error(f"Error reading connections file: {e}")
        return

    matches = [c for c in old_data if c.get("PID") == pid]
    if not matches:
        print_warn(f"No connections found with PID: {pid}")
        return

    rows = [
        [
            c.get("PROTOCOL"),
            f"{c.get('SOURCE_IP')}:{c.get('SOURCE_PORT')}"
            if c.get("SOURCE_IP")
            else "-",
            f"{c.get('DESTINATION_IP')}:{c.get('DESTINATION_PORT')}"
            if c.get("DESTINATION_IP")
            else "-",
            c.get("STATUS"),
            c.get("SERVICE"),
        ]
        for c in matches
    ]
    _print_table(
        f"Connections for PID {pid}",
        ["PROTO", "SOURCE", "DESTINATION", "STATUS", "SERVICE"],
        rows,
    )


def high_usage_process():
    json_file = check()

    try:
        with open(json_file, "r", encoding="utf-8") as fr:
            old_data = json.load(fr)
    except (json.JSONDecodeError, OSError) as e:
        print_error(f"File error: {e}")
        return

    print_info("Scanning processes for high CPU (>= 50%) or RAM (>= 15%) usage...")

    cores = psutil.cpu_count(logical=True) or 1
    active_procs = []

    for p in psutil.process_iter(["pid", "name"]):
        try:
            p.cpu_percent(interval=None)
            active_procs.append(p)
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue

    time.sleep(0.5)

    high_usage_rows = []
    seen_pids = set()

    for process in active_procs:
        pid = process.pid
        if pid in seen_pids:
            continue
        seen_pids.add(pid)

        try:
            cpu = process.cpu_percent(interval=None) / cores
            ram = process.memory_percent()
            name = process.info.get("name") or process.name()

            if (
                pid != 0
                and name.lower() != "system idle process"
                and (cpu >= 50 or ram >= 15)
            ):
                high_usage_rows.append(
                    [pid, name, f"{cpu:.2f}%", f"{ram:.2f}%"]
                )
        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess,
        ):
            continue

    if not high_usage_rows:
        print_success("No processes are currently using CPU or RAM heavily.")
        return

    _print_table(
        "High-Usage Processes",
        ["PID", "NAME", "CPU USAGE", "RAM USAGE"],
        high_usage_rows,
    )


def kill_proccess_func():
    try:
        pid = int(input(f"{NEON_CYAN}{BOLD}[?]{RESET} Enter PID to terminate: "))
    except ValueError:
        print_warn("Please enter a valid numeric PID.")
        return

    if pid <= 0:
        print_warn("Invalid PID.")
        return

    try:
        proc = psutil.Process(pid)
        proc_name = proc.name()
    except psutil.NoSuchProcess:
        print_warn(f"No active process found with PID: {pid}")
        return
    except psutil.AccessDenied:
        print_error(f"Access denied when inspecting PID: {pid}")
        return

    confirm = (
        input(
            f"{YELLOW}{BOLD}[!]{RESET} Terminate {NEON_CYAN}{BOLD}{proc_name}{RESET} (PID {pid})? [y/N]: "
        )
        .strip()
        .lower()
    )
    if confirm != "y":
        print_info("Operation cancelled.")
        return

    try:
        proc.terminate()
        proc.wait(timeout=3)
        print_success(f"Process {proc_name} (PID {pid}) terminated cleanly.")
    except psutil.TimeoutExpired:
        proc.kill()
        print_success(f"Process {proc_name} (PID {pid}) force-killed.")
    except psutil.AccessDenied:
        print_error(f"Permission denied: run with higher privileges to kill PID {pid}.")
    except psutil.NoSuchProcess:
        print_warn(f"Process {pid} already exited.")


def search_proccess_by_name():
    json_file, today = creat()
    pid_name = input(f"{NEON_CYAN}{BOLD}[?]{RESET} Enter the name plz: ").strip()

    try:
        with open(json_file, "r", encoding="utf-8") as fr:
            old_data = json.load(fr)
    except (json.JSONDecodeError, OSError, ValueError) as e:
        print_error(f"Error reading process file: {e}")
        return

    query = pid_name.lower()
    if query.endswith(".exe"):
        query = query[:-4]

    found = False

    for search in old_data:
        proc_name = str(search.get("NAME") or "").lower()
        proc_base = proc_name[:-4] if proc_name.endswith(".exe") else proc_name

        if proc_name == query or proc_base == query:
            _print_record_card(f"Process Details ('{pid_name}')", search)
            found = True
            break

    if not found:
        print_warn(f"No process found with name: {pid_name}")
        
if __name__ == "__main__":
    pass