#!/usr/bin/env python3
import os
import re
import sys
import csv
import json
import time
import yaml
import logging
import subprocess

from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from netmiko import ConnectHandler

BASE = "/home"
INVENTORY = BASE + "/inventory.yaml"
DESIRED = BASE + "/desired_state.yaml"
PLAYBOOK = BASE + "/deploy_golden.yaml"

CSV_FILE = BASE + "/monitoring_log_074.csv"
REPORT_FILE = BASE + "/incident_report_074.md"
LOG_FILE = BASE + "/guardian_074.log"

DEVICES = ["CORE", "R1", "S1", "S2", "S3", "S4", "S5"]

USERNAME = os.getenv("GUARDIAN_USERNAME", "alan")
PASSWORD = os.getenv("GUARDIAN_PASSWORD", "123")
SECRET = os.getenv("GUARDIAN_SECRET", PASSWORD)

TIMEOUT = 10
VERIFY_DELAY = 3

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

incidents = {}
incident_number = 0


def load_yaml(path):
    with open(path, "r") as f:
        return yaml.safe_load(f) or {}


def load_inventory():
    result = subprocess.run(
        ["ansible-inventory", "-i", INVENTORY, "--list"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        universal_newlines=True
    )

    if result.returncode != 0:
        raise RuntimeError(result.stderr)

    data = json.loads(result.stdout)
    return data["_meta"]["hostvars"]


def device_params(name, hostvars):
    variables = hostvars.get(name, {})

    host = variables.get("ansible_host")
    if not host:
        raise ValueError("IP not found for " + name)

    return {
        "device_type": "cisco_ios",
        "host": host,
        "username": variables.get("ansible_user", USERNAME),
        "password": variables.get("ansible_password", PASSWORD),
        "secret": variables.get("ansible_become_password", SECRET),
        "port": int(variables.get("ansible_port", 22)),
        "timeout": TIMEOUT,
        "fast_cli": False
    }


def connect_device(name, hostvars):
    conn = ConnectHandler(**device_params(name, hostvars))
    try:
        conn.enable()
    except Exception:
        pass
    return conn


def command(conn, cmd):
    return conn.send_command(cmd)


def check_hostname(conn, name, state):
    expected = name + "-" + str(state["npm_xyz"])
    output = command(conn, "show running-config | include ^hostname")
    match = re.search(r"^hostname\s+(\S+)", output, re.M)
    actual = match.group(1) if match else ""
    return actual == expected, actual, expected


def check_syslog(conn, state):
    expected = state["syslog_server"]
    output = command(conn, "show running-config | include logging host")
    ok = expected in output
    return ok, output.strip(), expected


def check_loopback(conn, state):
    policy = state["router_policy"]["loopback"]
    output = command(
        conn,
        "show running-config interface " + policy["name"]
    )

    ip_ok = bool(re.search(
        r"ip address\s+" + re.escape(policy["ip"]) +
        r"\s+" + re.escape(policy["mask"]),
        output
    ))

    desc_ok = policy["description"] in output

    return ip_ok and desc_ok, output.strip(), policy["ip"]


def check_vlan(conn, state):
    policy = state["switch_policy"]["critical_vlan"]
    output = command(conn, "show vlan brief")

    valid = False
    for line in output.splitlines():
        parts = line.split()
        if len(parts) >= 2:
            if parts[0] == str(policy["id"]) and parts[1] == policy["name"]:
                valid = True
                break

    return valid, output.strip(), policy["name"]


def check_device(name, hostvars, state):
    results = []
    conn = None

    try:
        conn = connect_device(name, hostvars)

        ok, actual, expected = check_hostname(conn, name, state)
        results.append({
            "device": name,
            "test": "GS-01 hostname",
            "ok": ok,
            "actual": actual,
            "expected": expected
        })

        ok, actual, expected = check_syslog(conn, state)
        results.append({
            "device": name,
            "test": "GS-02 syslog",
            "ok": ok,
            "actual": actual,
            "expected": expected
        })

        if name == "R1":
            ok, actual, expected = check_loopback(conn, state)
            results.append({
                "device": name,
                "test": "GS-03 Loopback74",
                "ok": ok,
                "actual": actual,
                "expected": expected
            })
        else:
            ok, actual, expected = check_vlan(conn, state)
            results.append({
                "device": name,
                "test": "GS-04 VLAN 574",
                "ok": ok,
                "actual": actual,
                "expected": expected
            })

    except Exception as error:
        results.append({
            "device": name,
            "test": "CONNECTION",
            "ok": False,
            "actual": str(error),
            "expected": "SSH successful"
        })

    finally:
        if conn:
            try:
                conn.disconnect()
            except Exception:
                pass

    return results


def save_csv(results):
    exists = os.path.exists(CSV_FILE)

    with open(CSV_FILE, "a", newline="") as f:
        writer = csv.writer(f)

        if not exists:
            writer.writerow([
                "timestamp", "device", "test",
                "status", "actual", "expected"
            ])

        now = datetime.now().isoformat()

        for item in results:
            writer.writerow([
                now,
                item["device"],
                item["test"],
                "OK" if item["ok"] else "FAILED",
                item["actual"],
                item["expected"]
            ])


def log_incident(message):
    with open(REPORT_FILE, "a") as f:
        f.write(message + "\n")


def heal_device(name):
    print("[HEAL] Remediating " + name)

    result = subprocess.run(
        [
            "ansible-playbook",
            "-i", INVENTORY,
            PLAYBOOK,
            "--limit", name
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        universal_newlines=True,
        env=dict(os.environ, ANSIBLE_HOST_KEY_CHECKING="False")
    )

    logging.info("HEAL %s return code %s", name, result.returncode)

    if result.stdout:
        print(result.stdout)

    return result.returncode == 0


def process_incident(name, failed, hostvars, state):
    global incident_number

    if name not in incidents:
        incident_number += 1
        incidents[name] = {
            "id": incident_number,
            "attempts": 0,
            "start": time.time()
        }

        print("[INCIDENT] Opened #" + str(incident_number) + " " + name)
        log_incident("\n## Incident #" + str(incident_number) + " " + name)

    incident = incidents[name]
    max_attempts = int(state["guardian"]["max_heal_attempts"])

    if incident["attempts"] >= max_attempts:
        print("[ESCALATE] " + name + " maximum attempts reached")
        log_incident("- ESCALATED: " + name)
        return

    incident["attempts"] += 1

    print("[DRIFT] " + name)

    for item in failed:
        print("[FAILED] " + item["test"])

    if not heal_device(name):
        print("[HEAL FAILED] " + name)
        return

    time.sleep(VERIFY_DELAY)

    verification = check_device(name, hostvars, state)
    save_csv(verification)

    remaining = [x for x in verification if not x["ok"]]

    if not remaining:
        elapsed = int(time.time() - incident["start"])

        print(
            "[RECOVERED] incident #" +
            str(incident["id"]) +
            " closed, recovery " + str(elapsed) +
            "s after " + str(incident["attempts"]) +
            " attempt(s)"
        )

        log_incident("- RECOVERED in " + str(elapsed) + " seconds")
        del incidents[name]
    else:
        print("[VERIFY FAILED] " + name)


def main():
    state = load_yaml(DESIRED)
    interval = int(state["guardian"]["poll_interval"])

    print(
        "[GUARDIAN-074] monitoring " +
        str(len(DEVICES)) +
        " devices every " + str(interval) + "s"
    )

    cycle_number = 0

    while True:
        cycle_number += 1
        start = time.time()
        print("\n[" + datetime.now().isoformat(timespec="seconds") + "] === cycle " + str(cycle_number) + " ===")

        try:
            hostvars = load_inventory()
            results = []

            with ThreadPoolExecutor(max_workers=7) as executor:
                futures = {
                    executor.submit(
                        check_device, name, hostvars, state
                    ): name
                    for name in DEVICES
                }

                for future in as_completed(futures):
                    name = futures[future]
                    try:
                        results.extend(future.result())
                    except Exception as error:
                        print("[ERROR] " + name + ": " + str(error))

            save_csv(results)

            failed_devices = {}

            for item in results:
                if item["ok"]:
                    print("[OK] " + item["device"] + " " + item["test"])
                else:
                    print("[FAILED] " + item["device"] + " " +
                          item["test"] + ": " + item["actual"])

                    failed_devices.setdefault(item["device"], []).append(item)

            for name, failed in failed_devices.items():
                process_incident(name, failed, hostvars, state)

            elapsed = time.time() - start
            print(
                "polled 7 devices in " +
                "{:.2f}s".format(elapsed)
            )

        except Exception as error:
            print("[GUARDIAN ERROR] " + str(error))
            logging.exception("Monitoring error")

        elapsed = time.time() - start
        time.sleep(max(1, interval - elapsed))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[GUARDIAN] stopped by user")
        sys.exit(0)
