"""CSV import, validation, and automatic category mapping."""
from __future__ import annotations

from io import BytesIO
import re

import pandas as pd

from analysis import CATEGORIES, categorize_service

PAYMENT_ALIASES = {
    "payment_date": ["payment_date", "date", "결제일", "날짜", "이용일", "거래일"],
    "service_name": ["service_name", "service", "서비스", "서비스명", "가맹점", "상호명", "사용처"],
    "amount": ["amount", "금액", "결제금액", "결제 금액", "지출", "가격"],
    "category": ["category", "카테고리", "분류", "유형"],
    "description": ["description", "내역", "설명", "메모", "비고"],
}
SUB_ALIASES = {
    "service_name": PAYMENT_ALIASES["service_name"],
    "category": PAYMENT_ALIASES["category"],
    "amount": PAYMENT_ALIASES["amount"],
    "billing_cycle": ["billing_cycle", "결제주기", "결제 주기", "주기"],
    "next_payment_date": ["next_payment_date", "다음결제일", "다음 결제일", "갱신일"],
}


def read_csv(file_bytes: bytes) -> pd.DataFrame:
    for encoding in ("utf-8-sig", "cp949", "euc-kr"):
        try:
            return pd.read_csv(BytesIO(file_bytes), encoding=encoding, dtype=str, keep_default_na=False)
        except UnicodeDecodeError:
            pass
    raise ValueError("CSV 인코딩을 읽을 수 없습니다. UTF-8 또는 CP949로 저장해 주세요.")


def _rename_columns(df: pd.DataFrame, aliases: dict) -> pd.DataFrame:
    result = df.copy()
    matches = {}
    normalized = {str(c).strip().lower(): c for c in result.columns}
    for target, options in aliases.items():
        for option in options:
            key = option.strip().lower()
            if key in normalized:
                matches[normalized[key]] = target
                break
    return result.rename(columns=matches)


def _amount(raw) -> int:
    s = str(raw).strip().replace(",", "").replace("₩", "").replace("원", "").replace(" ", "")
    if not re.fullmatch(r"\+?\d+(?:\.0+)?", s):
        raise ValueError("금액이 유효한 양의 정수가 아닙니다")
    n = int(float(s))
    if n <= 0:
        raise ValueError("금액은 0원보다 커야 합니다")
    return n


def _date(raw) -> str:
    parsed = pd.to_datetime(str(raw).strip(), errors="coerce")
    if pd.isna(parsed):
        raise ValueError("날짜 형식이 잘못되었습니다")
    return parsed.strftime("%Y-%m-%d")


def _category(raw, service_name, description="") -> str:
    value = str(raw).strip()
    if value in CATEGORIES:
        return value
    return categorize_service(service_name, description)


def normalize_payments(df: pd.DataFrame) -> tuple[list[dict], list[str]]:
    data = _rename_columns(df, PAYMENT_ALIASES)
    missing = set(["payment_date", "service_name", "amount"]) - set(data.columns)
    if missing:
        raise ValueError("필수 열이 없습니다: " + ", ".join(sorted(missing)))
    valid, errors = [], []
    for i, row in data.iterrows():
        try:
            name = str(row["service_name"]).strip()
            if not name:
                raise ValueError("서비스 이름이 비어 있습니다")
            desc = str(row.get("description", "")).strip()
            valid.append({
                "payment_date": _date(row["payment_date"]),
                "service_name": name,
                "category": _category(row.get("category", ""), name, desc),
                "amount": _amount(row["amount"]),
                "description": desc,
            })
        except (ValueError, OverflowError) as e:
            errors.append(f"{i + 2}행: {e}")
    return valid, errors


def normalize_subscriptions(df: pd.DataFrame) -> tuple[list[dict], list[str]]:
    data = _rename_columns(df, SUB_ALIASES)
    missing = set(["service_name", "amount", "billing_cycle", "next_payment_date"]) - set(data.columns)
    if missing:
        raise ValueError("필수 열이 없습니다: " + ", ".join(sorted(missing)))
    valid, errors = [], []
    for i, row in data.iterrows():
        try:
            name = str(row["service_name"]).strip()
            if not name:
                raise ValueError("서비스 이름이 비어 있습니다")
            cycle = str(row["billing_cycle"]).strip().lower()
            if cycle in ("month", "monthly", "매월", "월", "월간"):
                cycle = "월간"
            elif cycle in ("year", "yearly", "annual", "매년", "년", "연간"):
                cycle = "연간"
            else:
                raise ValueError("결제 주기는 '월간' 또는 '연간'이어야 합니다")
            valid.append({
                "service_name": name,
                "category": _category(row.get("category", ""), name),
                "amount": _amount(row["amount"]),
                "billing_cycle": cycle,
                "next_payment_date": _date(row["next_payment_date"]),
                "is_active": 1,
            })
        except (ValueError, OverflowError) as e:
            errors.append(f"{i + 2}행: {e}")
    return valid, errors


def to_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8-sig")
