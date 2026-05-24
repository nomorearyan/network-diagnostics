#!/usr/bin/env python3
"""
Basic Network Diagnostics Tool
Performs ping checks, DNS resolution, and connectivity validation.
"""

import subprocess
import socket
import platform
import json
import argparse
import logging
import os
from datetime import datetime
from colorama import init, Fore, Style

init(autoreset=True)

# ─── Load Config ─────────────────────────────────────────────
CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config.json")

def load_config():
    with open(CONFIG_PATH, "r") as f:
        return json.load(f)

# ─── Logging Setup ───────────────────────────────────────────
def setup_logging(log_file):
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

# ─── Helpers ─────────────────────────────────────────────────
def print_header(title):
    width = 56
    print(Fore.CYAN + Style.BRIGHT + "=" * width)
    print(Fore.CYAN + Style.BRIGHT + f"  {title}")
    print(Fore.CYAN + Style.BRIGHT + "=" * width)

def print_section(title):
    print(Fore.CYAN + f"\n  ── {title} " + "─" * (48 - len(title)))

def status_label(success):
    if success:
        return Fore.GREEN + "✔  PASS" + Style.RESET_ALL
    return Fore.RED + "✘  FAIL" + Style.RESET_ALL

# ─── Ping Check ──────────────────────────────────────────────
def ping_host(host, count=4):
    """Ping a host and return success status and avg latency."""
    system = platform.system().lower()
    if system == "windows":
        cmd = ["ping", "-n", str(count), host]
    else:
        cmd = ["ping", "-c", str(count), host]

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=15
        )
        output = result.stdout + result.stderr
        success = result.returncode == 0

        # Extract average latency
        avg_ms = "N/A"
        for line in output.splitlines():
            line_lower = line.lower()
            if "average" in line_lower or "avg" in line_lower:
                parts = line.split("/")
                if len(parts) >= 5:
                    avg_ms = parts[4].split()[0] + " ms"
                elif "=" in line:
                    avg_ms = line.split("=")[-1].strip()
                break

        return success, avg_ms, output
    except subprocess.TimeoutExpired:
        return False, "Timeout", ""
    except FileNotFoundError:
        return False, "N/A", "ping command not found"

def run_ping_checks(config):
    hosts = config.get("ping_hosts", [])
    count = config.get("ping_count", 4)
    print_section("Ping Checks")

    for host in hosts:
        success, avg_ms, _ = ping_host(host, count)
        label = status_label(success)
        latency = f"  avg {avg_ms}" if success else ""
        print(f"  {label}  {host:<30}{latency}")
        logging.info(f"Ping [{host}]: {'OK' if success else 'FAIL'} | Latency: {avg_ms}")

# ─── DNS Resolution ──────────────────────────────────────────
def resolve_dns(hostname):
    """Resolve hostname to IP address."""
    try:
        ip = socket.gethostbyname(hostname)
        return True, ip
    except socket.gaierror as e:
        return False, str(e)

def run_dns_checks(config):
    hosts = config.get("dns_hosts", [])
    print_section("DNS Resolution")

    for host in hosts:
        success, result = resolve_dns(host)
        label = status_label(success)
        info = f"  → {result}" if success else f"  ({result})"
        print(f"  {label}  {host:<30}{info}")
        logging.info(f"DNS [{host}]: {'OK' if success else 'FAIL'} | Result: {result}")

# ─── Port Connectivity ───────────────────────────────────────
def check_port(host, port, timeout=5):
    """Check if a TCP port is open on a host."""
    try:
        sock = socket.create_connection((host, port), timeout=timeout)
        sock.close()
        return True
    except (socket.timeout, ConnectionRefusedError, OSError):
        return False

def run_port_checks(config):
    checks = config.get("port_checks", [])
    print_section("Port Connectivity")

    for check in checks:
        host = check["host"]
        port = check["port"]
        label_text = check.get("label", f"{host}:{port}")
        success = check_port(host, port)
        label = status_label(success)
        print(f"  {label}  {label_text:<30}  port {port}")
        logging.info(f"Port [{host}:{port}]: {'OPEN' if success else 'CLOSED'}")

# ─── HTTP Connectivity ───────────────────────────────────────
def check_http(url, timeout=10):
    """Check if a URL returns a successful HTTP response."""
    import urllib.request
    import urllib.error
    try:
        req = urllib.request.urlopen(url, timeout=timeout)
        return True, req.status
    except urllib.error.HTTPError as e:
        return False, e.code
    except Exception as e:
        return False, str(e)

def run_http_checks(config):
    urls = config.get("http_checks", [])
    print_section("HTTP Connectivity")

    for url in urls:
        success, status = check_http(url)
        label = status_label(success)
        info = f"  HTTP {status}" if isinstance(status, int) else f"  ({status})"
        print(f"  {label}  {url:<40}{info}")
        logging.info(f"HTTP [{url}]: {'OK' if success else 'FAIL'} | Status: {status}")

# ─── Local Network Info ──────────────────────────────────────
def get_local_info():
    print_section("Local Network Info")
    try:
        hostname = socket.gethostname()
        local_ip = socket.gethostbyname(hostname)
        print(f"  {'Hostname':<22} {hostname}")
        print(f"  {'Local IP':<22} {local_ip}")
        logging.info(f"Local Hostname: {hostname} | IP: {local_ip}")
    except Exception as e:
        print(f"  {Fore.RED}Could not retrieve local info: {e}")

# ─── Summary ─────────────────────────────────────────────────
def print_summary(results):
    print_section("Summary")
    total  = len(results)
    passed = sum(1 for r in results if r)
    failed = total - passed

    color = Fore.GREEN if failed == 0 else (Fore.YELLOW if failed < total else Fore.RED)
    print(f"  Total Checks : {total}")
    print(f"  {Fore.GREEN}Passed       : {passed}{Style.RESET_ALL}")
    print(f"  {Fore.RED if failed > 0 else Fore.GREEN}Failed       : {failed}{Style.RESET_ALL}")
    print(f"\n  {color}{'All checks passed ✔' if failed == 0 else f'{failed} check(s) failed ✘'}{Style.RESET_ALL}")

# ─── Main ────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="Network Diagnostics Tool")
    parser.add_argument("--log",      action="store_true", help="Enable logging to file")
    parser.add_argument("--ping-only", action="store_true", help="Run only ping checks")
    parser.add_argument("--dns-only",  action="store_true", help="Run only DNS checks")
    args = parser.parse_args()

    config = load_config()

    if args.log:
        log_file = config.get("log_file", "diagnostics.log")
        setup_logging(log_file)
        print(Fore.CYAN + f"  Logging → {log_file}")

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print_header(f"Network Diagnostics  |  {now}")

    results = []

    get_local_info()

    if args.ping_only:
        run_ping_checks(config)
        return

    if args.dns_only:
        run_dns_checks(config)
        return

    # Run all checks and collect pass/fail
    for host in config.get("ping_hosts", []):
        success, _, _ = ping_host(host, config.get("ping_count", 4))
        results.append(success)

    run_ping_checks(config)

    for host in config.get("dns_hosts", []):
        success, _ = resolve_dns(host)
        results.append(success)

    run_dns_checks(config)

    for check in config.get("port_checks", []):
        success = check_port(check["host"], check["port"])
        results.append(success)

    run_port_checks(config)

    for url in config.get("http_checks", []):
        success, _ = check_http(url)
        results.append(success)

    run_http_checks(config)

    print_summary(results)
    print(Fore.CYAN + "\n" + "=" * 56 + "\n")

if __name__ == "__main__":
    main()
