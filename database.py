"""SUBLY SQLite persistence. Compatible with the initial classroom schema."""
from __future__ import annotations

import csv
import sqlite3
from datetime import date
from pathlib import Path
from typing import Iterable

DB_PATH = Path(__file__).resolve().parent / "subly.db"


def connect_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_db() -> None:
    with connect_db() as conn:
        # The existing user's SUBLY table must continue working unchanged.
        conn.execute("""
            CREATE TABLE IF NOT EXISTS subscriptions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                service_name TEXT NOT NULL,
                category TEXT NOT NULL,
                amount INTEGER NOT NULL,
                billing_cycle TEXT NOT NULL,
                next_payment_date TEXT,
                is_active INTEGER NOT NULL DEFAULT 1
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                payment_date TEXT NOT NULL,
                service_name TEXT NOT NULL,
                category TEXT NOT NULL,
                amount INTEGER NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                source TEXT NOT NULL DEFAULT 'manual',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS app_settings (
                setting_key TEXT PRIMARY KEY,
                setting_value TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS idx_payment_no_duplicates
            ON payments(payment_date, service_name, category, amount, description)
        """)

        # 새 배포 환경에서만 발표용 예시를 한 번 채웁니다.
        _restore_demo_data_once(conn)



def _restore_demo_data_once(conn: sqlite3.Connection) -> None:
    """Seed *illustrative* records once per fresh database.

    Existing subscriptions/payments are never replaced or amended. Separate
    app_settings markers prevent the demo from reappearing if a user deletes
    everything intentionally; after Cloud loses the DB, markers disappear too
    and examples are restored on the next startup.

    This is a presentation fallback, NOT a backup of user-created records.
    """
    subscription_marker = "demo_subscriptions_initialized_v1"
    payment_marker = "demo_payments_initialized_v1"

    if conn.execute(
        "SELECT 1 FROM app_settings WHERE setting_key=?", (subscription_marker,)
    ).fetchone() is None:
        count = conn.execute("SELECT COUNT(*) FROM subscriptions").fetchone()[0]
        if count == 0:
            # Apple Music and Laftel payment dates were not provided.
            conn.executemany("""
                INSERT INTO subscriptions
                (service_name, category, amount, billing_cycle, next_payment_date, is_active)
                VALUES (?, ?, ?, ?, ?, 1)
            """, [
                ("넷플릭스", "OTT", 17000, "월간", "2026-12-15"),
                ("애플뮤직", "음악", 990, "월간", None),
                ("라프텔", "OTT", 3500, "월간", None),
            ])
        conn.execute(
            "INSERT INTO app_settings(setting_key, setting_value) VALUES (?, ?)",
            (subscription_marker, "1"),
        )

    if conn.execute(
        "SELECT 1 FROM app_settings WHERE setting_key=?", (payment_marker,)
    ).fetchone() is None:
        count = conn.execute("SELECT COUNT(*) FROM payments").fetchone()[0]
        sample_file = Path(__file__).resolve().parent / "samples" / "sample_payments.csv"
        if count == 0 and sample_file.is_file():
            categories = {
                "넷플릭스": "OTT", "유튜브 프리미엄": "OTT",
                "iCloud+": "클라우드", "쿠팡 와우": "쇼핑",
            }
            with sample_file.open("r", encoding="utf-8-sig", newline="") as handle:
                reader = csv.DictReader(handle)
                demo_rows = []
                for row in reader:
                    payment_date = str(row.get("payment_date", "")).strip()
                    # A payment scheduled after today is not a past payment.
                    if not payment_date or payment_date > date.today().isoformat():
                        continue
                    name = str(row.get("service_name", "")).strip()
                    try:
                        amount = int(str(row.get("amount", "")).replace(",", ""))
                    except ValueError:
                        continue
                    if not name or amount <= 0:
                        continue
                    demo_rows.append((
                        payment_date, name, categories.get(name, "기타"), amount,
                        str(row.get("description", "발표 예시 결제")).strip(),
                        "demo",
                    ))
            conn.executemany("""
                INSERT OR IGNORE INTO payments
                (payment_date, service_name, category, amount, description, source)
                VALUES (?, ?, ?, ?, ?, ?)
            """, demo_rows)
        # If the sample file was temporarily omitted, allow a later restart
        # to load it; otherwise mark the dataset as initialized.
        if sample_file.is_file() or count > 0:
            conn.execute(
                "INSERT INTO app_settings(setting_key, setting_value) VALUES (?, ?)",
                (payment_marker, "1"),
            )

def list_subscriptions(active_only: bool = False) -> list[dict]:
    query = "SELECT * FROM subscriptions"
    if active_only:
        query += " WHERE is_active = 1"
    query += " ORDER BY is_active DESC, service_name COLLATE NOCASE, id"
    with connect_db() as conn:
        return [dict(r) for r in conn.execute(query).fetchall()]


def add_subscription(service_name: str, category: str, amount: int,
                     billing_cycle: str, next_payment_date: str,
                     is_active: bool = True) -> int:
    if not service_name.strip() or int(amount) <= 0:
        raise ValueError("서비스명과 0원보다 큰 금액이 필요합니다.")
    with connect_db() as conn:
        cur = conn.execute("""
            INSERT INTO subscriptions
            (service_name, category, amount, billing_cycle, next_payment_date, is_active)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (service_name.strip(), category, int(amount), billing_cycle,
              next_payment_date, int(is_active)))
        return int(cur.lastrowid)


def update_subscription(subscription_id: int, service_name: str, category: str,
                        amount: int, billing_cycle: str, next_payment_date: str,
                        is_active: bool) -> None:
    if not service_name.strip() or int(amount) <= 0:
        raise ValueError("서비스명과 0원보다 큰 금액이 필요합니다.")
    with connect_db() as conn:
        conn.execute("""
            UPDATE subscriptions SET service_name=?, category=?, amount=?,
            billing_cycle=?, next_payment_date=?, is_active=? WHERE id=?
        """, (service_name.strip(), category, int(amount), billing_cycle,
              next_payment_date, int(is_active), int(subscription_id)))


def delete_subscription(subscription_id: int) -> None:
    # Payment history is intentionally preserved, even if subscription is deleted.
    with connect_db() as conn:
        conn.execute("DELETE FROM subscriptions WHERE id=?", (int(subscription_id),))


def list_payments() -> list[dict]:
    with connect_db() as conn:
        return [dict(r) for r in conn.execute(
            "SELECT * FROM payments ORDER BY payment_date DESC, id DESC"
        ).fetchall()]


def add_payment(payment_date: str, service_name: str, category: str,
                amount: int, description: str = "", source: str = "manual") -> bool:
    if not service_name.strip() or int(amount) <= 0:
        raise ValueError("서비스명과 0원보다 큰 금액이 필요합니다.")
    with connect_db() as conn:
        cur = conn.execute("""
            INSERT OR IGNORE INTO payments
            (payment_date, service_name, category, amount, description, source)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (payment_date, service_name.strip(), category, int(amount),
              description.strip(), source))
        return cur.rowcount == 1


def delete_payment(payment_id: int) -> None:
    with connect_db() as conn:
        conn.execute("DELETE FROM payments WHERE id=?", (int(payment_id),))


def bulk_add_payments(rows: Iterable[dict]) -> int:
    entries = [(
        r["payment_date"], r["service_name"], r["category"],
        int(r["amount"]), r.get("description", ""), "csv"
    ) for r in rows]
    with connect_db() as conn:
        before = conn.total_changes
        conn.executemany("""
            INSERT OR IGNORE INTO payments
            (payment_date, service_name, category, amount, description, source)
            VALUES (?, ?, ?, ?, ?, ?)
        """, entries)
        return conn.total_changes - before


def bulk_add_subscriptions(rows: Iterable[dict]) -> int:
    added = 0
    with connect_db() as conn:
        for r in rows:
            exists = conn.execute("""
                SELECT 1 FROM subscriptions
                WHERE LOWER(service_name)=LOWER(?) AND category=? AND amount=?
                  AND billing_cycle=? AND next_payment_date=?
                LIMIT 1
            """, (r["service_name"], r["category"], int(r["amount"]),
                  r["billing_cycle"], r["next_payment_date"])).fetchone()
            if exists:
                continue
            conn.execute("""
                INSERT INTO subscriptions
                (service_name, category, amount, billing_cycle, next_payment_date, is_active)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (r["service_name"], r["category"], int(r["amount"]),
                  r["billing_cycle"], r["next_payment_date"],
                  int(r.get("is_active", 1))))
            added += 1
    return added


def get_setting(key: str, default: str = "") -> str:
    with connect_db() as conn:
        row = conn.execute("SELECT setting_value FROM app_settings WHERE setting_key=?", (key,)).fetchone()
        return str(row["setting_value"]) if row else default


def set_setting(key: str, value: str) -> None:
    with connect_db() as conn:
        conn.execute("""
            INSERT INTO app_settings(setting_key, setting_value)
            VALUES (?, ?)
            ON CONFLICT(setting_key) DO UPDATE SET setting_value=excluded.setting_value
        """, (key, str(value)))
