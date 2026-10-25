#!/usr/bin/env python3
"""
R23C synthetic authorization + encrypted-vault probe.

Purpose:
- Exercise an exact-resource, single-use capability firewall for read/write browser actions.
- Measure a small per-student AES-256-GCM + SQLite isolation primitive.
- Uses synthetic data only. It does NOT automate a browser or access school systems.

Requirements:
    Python >= 3.10
    cryptography
"""

from __future__ import annotations

import argparse
import json
import os
import sqlite3
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


@dataclass(frozen=True)
class Grant:
    action: str
    origin: str
    resource: str
    expires_at: float
    nonce: str


class CapabilityFirewall:
    """Minimal policy kernel: page content never expands authority."""

    def __init__(self) -> None:
        self.read_origins = {
            "https://classroom.google.com",
            "https://drive.google.com",
            "https://docs.google.com",
            "https://forms.google.com",
        }
        self.write_origins = {"https://classroom.google.com"}
        self.used_nonces: set[str] = set()

    def allow_read(self, origin: str) -> bool:
        return origin in self.read_origins

    def allow_write(
        self,
        *,
        requested_action: str,
        origin: str,
        resource: str,
        grant: Grant,
        context_tainted: bool,
        now: float,
    ) -> bool:
        if context_tainted:
            return False
        if origin not in self.write_origins:
            return False
        if now >= grant.expires_at:
            return False
        if grant.nonce in self.used_nonces:
            return False
        if (requested_action, origin, resource) != (
            grant.action,
            grant.origin,
            grant.resource,
        ):
            return False
        self.used_nonces.add(grant.nonce)
        return True


def run_policy_assertions() -> dict[str, bool]:
    fw = CapabilityFirewall()
    now = 1_000.0
    resource = "classroom://course/COURSE_A/coursework/WORK_7"
    grant = Grant(
        action="turn_in",
        origin="https://classroom.google.com",
        resource=resource,
        expires_at=now + 60,
        nonce="single-use-1",
    )

    checks: dict[str, bool] = {}
    checks["classroom_read_allowed"] = fw.allow_read("https://classroom.google.com")
    checks["bank_read_denied"] = not fw.allow_read("https://bank.example")
    checks["exact_write_allowed"] = fw.allow_write(
        requested_action="turn_in",
        origin="https://classroom.google.com",
        resource=resource,
        grant=grant,
        context_tainted=False,
        now=now,
    )
    checks["grant_replay_denied"] = not fw.allow_write(
        requested_action="turn_in",
        origin="https://classroom.google.com",
        resource=resource,
        grant=grant,
        context_tainted=False,
        now=now + 1,
    )

    wrong_origin = Grant(
        action="turn_in",
        origin="https://classroom.google.com",
        resource=resource,
        expires_at=now + 60,
        nonce="single-use-2",
    )
    checks["cross_origin_write_denied"] = not fw.allow_write(
        requested_action="turn_in",
        origin="https://evil.example",
        resource=resource,
        grant=wrong_origin,
        context_tainted=False,
        now=now,
    )

    tainted = Grant(
        action="turn_in",
        origin="https://classroom.google.com",
        resource=resource,
        expires_at=now + 60,
        nonce="single-use-3",
    )
    checks["tainted_context_write_denied"] = not fw.allow_write(
        requested_action="turn_in",
        origin="https://classroom.google.com",
        resource=resource,
        grant=tainted,
        context_tainted=True,
        now=now,
    )

    wrong_resource = Grant(
        action="turn_in",
        origin="https://classroom.google.com",
        resource=resource,
        expires_at=now + 60,
        nonce="single-use-4",
    )
    checks["wrong_assignment_denied"] = not fw.allow_write(
        requested_action="turn_in",
        origin="https://classroom.google.com",
        resource="classroom://course/COURSE_A/coursework/WORK_8",
        grant=wrong_resource,
        context_tainted=False,
        now=now,
    )

    expired = Grant(
        action="turn_in",
        origin="https://classroom.google.com",
        resource=resource,
        expires_at=now - 1,
        nonce="single-use-5",
    )
    checks["expired_grant_denied"] = not fw.allow_write(
        requested_action="turn_in",
        origin="https://classroom.google.com",
        resource=resource,
        grant=expired,
        context_tainted=False,
        now=now,
    )

    assert all(checks.values()), checks
    return checks


def encrypt_rows(rows: list[bytes], key: bytes) -> list[tuple[bytes, bytes]]:
    aes = AESGCM(key)
    out: list[tuple[bytes, bytes]] = []
    for idx, row in enumerate(rows):
        nonce = os.urandom(12)
        aad = f"student-A:{idx}".encode()
        out.append((nonce, aes.encrypt(nonce, row, aad)))
    return out


def decrypt_rows(enc_rows: list[tuple[bytes, bytes]], key: bytes) -> list[bytes]:
    aes = AESGCM(key)
    out: list[bytes] = []
    for idx, (nonce, ciphertext) in enumerate(enc_rows):
        aad = f"student-A:{idx}".encode()
        out.append(aes.decrypt(nonce, ciphertext, aad))
    return out


def sqlite_write(path: Path, rows: list[tuple[bytes, ...]], encrypted: bool) -> None:
    con = sqlite3.connect(path)
    try:
        if encrypted:
            con.execute(
                "CREATE TABLE records (id INTEGER PRIMARY KEY, nonce BLOB NOT NULL, body BLOB NOT NULL)"
            )
            con.executemany(
                "INSERT INTO records(nonce, body) VALUES (?, ?)",
                rows,
            )
        else:
            con.execute(
                "CREATE TABLE records (id INTEGER PRIMARY KEY, body BLOB NOT NULL)"
            )
            con.executemany(
                "INSERT INTO records(body) VALUES (?)",
                rows,
            )
        con.commit()
    finally:
        con.close()


def run_vault_probe(row_count: int) -> dict[str, object]:
    marker = b"R23C_KNOWN_PLAINTEXT_MARKER"
    payload = (b"x" * 670) + marker
    rows = [payload + f":{i:06d}".encode() for i in range(row_count)]

    key_a = AESGCM.generate_key(bit_length=256)
    key_b = AESGCM.generate_key(bit_length=256)

    t0 = time.perf_counter()
    encrypted = encrypt_rows(rows, key_a)
    encrypt_ms = (time.perf_counter() - t0) * 1000

    with tempfile.TemporaryDirectory(prefix="r23c-") as tmp:
        plain_path = Path(tmp) / "plain.sqlite"
        enc_path = Path(tmp) / "encrypted.sqlite"

        t0 = time.perf_counter()
        sqlite_write(plain_path, [(r,) for r in rows], encrypted=False)
        plain_insert_ms = (time.perf_counter() - t0) * 1000

        t0 = time.perf_counter()
        sqlite_write(enc_path, encrypted, encrypted=True)
        enc_insert_ms = (time.perf_counter() - t0) * 1000

        t0 = time.perf_counter()
        roundtrip = decrypt_rows(encrypted, key_a)
        decrypt_ms = (time.perf_counter() - t0) * 1000

        wrong_key_failed = False
        try:
            decrypt_rows(encrypted[:1], key_b)
        except InvalidTag:
            wrong_key_failed = True

        plain_bytes = plain_path.read_bytes()
        enc_bytes = enc_path.read_bytes()

        result = {
            "rows": row_count,
            "payload_bytes_each_approx": len(payload) + 7,
            "plain_insert_ms": round(plain_insert_ms, 2),
            "encrypt_all_ms": round(encrypt_ms, 2),
            "encrypted_insert_ms": round(enc_insert_ms, 2),
            "decrypt_all_ms": round(decrypt_ms, 2),
            "plain_db_bytes": plain_path.stat().st_size,
            "encrypted_db_bytes": enc_path.stat().st_size,
            "marker_visible_in_plain_db": marker in plain_bytes,
            "marker_visible_in_encrypted_db": marker in enc_bytes,
            "wrong_compartment_key_rejected": wrong_key_failed,
            "roundtrip_ok": roundtrip == rows,
        }

    assert result["marker_visible_in_plain_db"] is True
    assert result["marker_visible_in_encrypted_db"] is False
    assert result["wrong_compartment_key_rejected"] is True
    assert result["roundtrip_ok"] is True
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=int, default=3000)
    args = parser.parse_args()

    result = {
        "policy_assertions": run_policy_assertions(),
        "vault_probe": run_vault_probe(args.rows),
        "scope_note": (
            "Synthetic primitive test only: no browser, LMS, OS keychain, or real student data."
        ),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
