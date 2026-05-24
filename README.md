# 🌐 Basic Network Diagnostics Tool

A Python-based utility to perform **ping checks**, **DNS resolution**, **port connectivity**, and **HTTP validation** — with color-coded results and optional logging.

---

## 📋 Features

- ✅ **Ping Checks** — test reachability and average latency
- ✅ **DNS Resolution** — resolve hostnames to IP addresses
- ✅ **Port Connectivity** — verify TCP ports are open
- ✅ **HTTP Checks** — validate URLs return successful responses
- ✅ **Local Network Info** — display hostname and local IP
- ✅ **Color-coded results** — green ✔ PASS / red ✘ FAIL
- ✅ **Summary report** — total passed/failed at the end
- ✅ **Optional logging** — save results to a log file
- ✅ **Configurable** — all targets defined in `config.json`

---

## 📁 Project Structure

```
network-diagnostics/
├── diagnostics.py     # Main Python script
├── config.json        # Hosts, ports, and URLs to check
├── requirements.txt   # Python dependencies
├── setup.sh           # Setup script
├── .gitignore
└── README.md
```

---

## 🚀 Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/network-diagnostics.git
cd network-diagnostics
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run diagnostics
```bash
python diagnostics.py
```

---

## 🛠️ Options

| Flag | Description |
|---|---|
| `--log` | Save results to `diagnostics.log` |
| `--ping-only` | Run only ping checks |
| `--dns-only` | Run only DNS resolution checks |

**Examples:**
```bash
python diagnostics.py --log
python diagnostics.py --ping-only
python diagnostics.py --dns-only
```

---

## ⚙️ Configuration (`config.json`)

```json
{
  "ping_hosts":  ["google.com", "8.8.8.8"],
  "dns_hosts":   ["google.com", "github.com"],
  "port_checks": [
    { "host": "google.com", "port": 443, "label": "google.com HTTPS" }
  ],
  "http_checks": ["https://www.google.com"],
  "log_file":    "diagnostics.log"
}
```

Edit this file to add your own hosts, ports, and URLs.

---

## 📸 Sample Output

```
========================================================
  Network Diagnostics  |  2024-01-15 14:30:22
========================================================

  ── Local Network Info ───────────────────────────────
  Hostname               DESKTOP-ABC123
  Local IP               192.168.1.10

  ── Ping Checks ──────────────────────────────────────
  ✔  PASS  google.com          avg 12.3 ms
  ✔  PASS  8.8.8.8             avg 10.1 ms
  ✔  PASS  1.1.1.1             avg 9.8 ms

  ── DNS Resolution ───────────────────────────────────
  ✔  PASS  google.com          → 142.250.80.46
  ✔  PASS  github.com          → 140.82.113.4

  ── Port Connectivity ────────────────────────────────
  ✔  PASS  google.com HTTPS    port 443
  ✔  PASS  Google DNS          port 53

  ── HTTP Connectivity ────────────────────────────────
  ✔  PASS  https://www.google.com     HTTP 200

  ── Summary ──────────────────────────────────────────
  Total Checks : 10
  Passed       : 10
  Failed       : 0

  All checks passed ✔
========================================================
```

---

## 📄 License

MIT License — free to use and modify.
