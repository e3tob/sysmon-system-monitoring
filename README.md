# SysMon — System Monitoring Tool

**Python-based system and network monitoring utility.**

SysMon is a command-line system monitoring tool developed in Python. It collects system information, monitors running processes, inspects network connections, and stores collected data in structured JSON files.

## Features

- **Process Monitoring:** Collects process details, including PID, PPID, name, username, executable path, working directory, and creation time.
- **System Information:** Retrieves operating system details, hostname, CPU information, architecture, RAM information, and system boot time.
- **Network Connections:** Inspects TCP and UDP network connections, including source and destination addresses, ports, connection status, and recognized services.
- **PID Lookup:** Searches recorded process information and network connections using a Process ID.
- **Process Management:** Terminates a selected running process with user confirmation.
- **High-Usage Processes:** Identifies processes exceeding the configured CPU (50%) or RAM (15%) usage thresholds.
- **Process Search:** Searches recorded processes by name, including executable names with or without the `.exe` extension.
- **JSON Logging:** Stores collected information in organized, date-based JSON files.

## Technologies Used

- Python
- psutil
- socket
- JSON
- pathlib
- platform

## Project Structure

```text
sysmon-system-monitoring/
│
├── main.py
├── helpers.py
├── .gitignore
└── README.md
```

## Installation

**1. Clone the repository**

```bash
git clone https://github.com/e3tob/sysmon-system-monitoring.git
```

**2. Navigate to the project directory**

```bash
cd sysmon-system-monitoring
```

**3. Install the required dependency**

```bash
python -m pip install psutil
```

**4. Run SysMon**

```bash
python main.py
```

## Data Storage

SysMon stores collected information in JSON files organized by category and date.

The default storage location is:

```text
Desktop/
└── everything/
    ├── proccess/
    │   └── proccess_YYYY-MM-DD.json
    │
    ├── system_info/
    │   └── system_info_YYYY-MM-DD.json
    │
    └── connections/
        └── connections_YYYY-MM-DD.json
```

## Important Notes

- Some process and network connection information may require elevated system privileges.
- Process termination should be used carefully.
- High-resource usage thresholds are currently configured to 50% CPU and 15% RAM.
- Collected information may contain usernames, executable paths, and network addresses. Avoid publishing personal monitoring data.

## Project Status

**Version:** 1.0

SysMon is an ongoing personal project focused on Python-based system monitoring and network visibility.

---

**Developed as a personal Python and cybersecurity learning project.**