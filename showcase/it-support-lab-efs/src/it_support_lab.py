#!/usr/bin/env python3
"""Inventaire simulé et diagnostics réseau ponctuels, bibliothèque standard Python."""
import argparse
import csv
import json
import platform
import socket
from pathlib import Path


REQUIRED = {"asset_id", "hostname", "os", "site", "status"}


def audit_inventory(filename: str) -> dict:
    with Path(filename).open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or not REQUIRED.issubset(set(reader.fieldnames)):
            raise ValueError("CSV: colonnes manquantes : " + ", ".join(sorted(REQUIRED)))
        rows = list(reader)
    ids = [row["asset_id"].strip() for row in rows]
    invalid = [row["asset_id"] for row in rows if any(not row[key].strip() for key in REQUIRED)]
    duplicate_ids = sorted({i for i in ids if ids.count(i) > 1})
    by_os = {}
    for row in rows:
        os_name = row["os"].strip()
        by_os[os_name] = by_os.get(os_name, 0) + 1
    return {"devices": len(rows), "operating_systems": by_os,
            "duplicate_asset_ids": duplicate_ids, "incomplete_asset_ids": invalid}


def diagnose(hostname: str, port: int, timeout: float = 2.0) -> dict:
    """Contrôle DNS + TCP sur une cible explicitement demandée."""
    if not 1 <= port <= 65535:
        raise ValueError("Le port doit être compris entre 1 et 65535")
    result = {"host": hostname, "port": port, "local_os": platform.system()}
    try:
        addresses = sorted({info[4][0] for info in socket.getaddrinfo(hostname, port, type=socket.SOCK_STREAM)})
        result["resolved_addresses"] = addresses
        result["dns"] = "ok"
    except socket.gaierror as exc:
        result.update(dns="failed", tcp="not_tested", error=str(exc))
        return result
    try:
        with socket.create_connection((hostname, port), timeout=timeout):
            result["tcp"] = "ok"
    except OSError as exc:
        result.update(tcp="failed", error=str(exc))
    return result


def main():
    parser = argparse.ArgumentParser(description="IT Support Lab (démonstration)")
    subs = parser.add_subparsers(dest="command", required=True)
    invent = subs.add_parser("inventory")
    invent.add_argument("--file", required=True)
    diag = subs.add_parser("diagnose")
    diag.add_argument("--host", required=True)
    diag.add_argument("--port", type=int, required=True)
    args = parser.parse_args()
    output = audit_inventory(args.file) if args.command == "inventory" else diagnose(args.host, args.port)
    print(json.dumps(output, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
