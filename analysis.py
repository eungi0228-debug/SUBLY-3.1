"""Classification, real-transaction analysis and recurrence calculations."""
from __future__ import annotations

import calendar
from collections import defaultdict
from datetime import date, timedelta

import pandas as pd

CATEGORIES = ["OTT", "음악", "쇼핑", "클라우드", "생산성", "게임", "교육", "기타"]
CYCLES = ["월간", "연간"]

KEYWORDS = [
    ("음악", ("youtube music", "유튜브 뮤직", "spotify", "스포티파이", "멜론", "지니뮤직", "apple music", "애플뮤직", "flo")),
    ("OTT", ("netflix", "넷플릭스", "wavve", "웨이브", "tving", "티빙", "disney", "디즈니", "watcha", "왓챠", "coupang play", "쿠팡플레이", "youtube premium", "유튜브 프리미엄", "prime video")),
    ("쇼핑", ("coupang", "쿠팡", "네이버플러스", "naver plus", "컬리", "market kurly", "마켓컬리")),
    ("클라우드", ("icloud", "아이클라우드", "google one", "구글원", "onedrive", "원드라이브", "dropbox")),
    ("생산성", ("notion", "노션", "chatgpt", "챗지피티", "adobe", "어도비", "canva", "캔바", "microsoft 365", "office 365")),
    ("게임", ("xbox", "game pass", "playstation", "플레이스테이션", "닌텐도", "nintendo", "스팀", "steam")),
    ("교육", ("클래스101", "class101", "듀오링고", "duolingo", "인프런", "inflearn", "밀리의 서재")),
]


def categorize_service(name: str, description: str = "") -> str:
    value = f"{name} {description}".lower().replace("+", " plus ")
    for category, words in KEYWORDS:
        if any(w in value for w in words):
            return category
    return "기타"


def monthly_equivalent(subscription: dict) -> float:
    if not subscription.get("is_active", 1):
        return 0.0
    amount = float(subscription["amount"])
    return amount / 12 if subscription["billing_cycle"] == "연간" else amount


def total_monthly_expected(subscriptions: list[dict]) -> float:
    return sum(monthly_equivalent(s) for s in subscriptions)


def payments_dataframe(payments: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(payments)
    if df.empty:
        return pd.DataFrame(columns=["payment_date", "service_name", "category", "amount", "description", "month"])
    df["payment_date"] = pd.to_datetime(df["payment_date"], errors="coerce")
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    df = df.dropna(subset=["payment_date", "amount"])
    df["month"] = df["payment_date"].dt.strftime("%Y-%m")
    return df


def monthly_spending(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=["월", "금액"])
    data = df.groupby("month", as_index=False)["amount"].sum().sort_values("month")
    return data.rename(columns={"month": "월", "amount": "금액"})


def category_spending(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=["카테고리", "금액"])
    return (df.groupby("category", as_index=False)["amount"].sum()
            .sort_values("amount", ascending=False)
            .rename(columns={"category": "카테고리", "amount": "금액"}))


def category_overlap(subscriptions: list[dict]) -> list[tuple[str, list[str]]]:
    groups: dict[str, list[str]] = defaultdict(list)
    for s in subscriptions:
        if s.get("is_active", 1) and s["category"] != "기타":
            groups[s["category"]].append(s["service_name"])
    return [(k, v) for k, v in groups.items() if len(v) >= 2]


def price_increases(payments: list[dict]) -> list[dict]:
    records: dict[str, list[dict]] = defaultdict(list)
    for row in payments:
        records[row["service_name"].strip().lower()].append(row)
    increases = []
    for rows in records.values():
        rows.sort(key=lambda r: (r["payment_date"], r.get("id", 0)))
        if len(rows) < 2:
            continue
        old, latest = rows[-2], rows[-1]
        if int(latest["amount"]) > int(old["amount"]):
            increases.append({
                "서비스": latest["service_name"],
                "이전 결제액": int(old["amount"]),
                "최근 결제액": int(latest["amount"]),
                "증가액": int(latest["amount"]) - int(old["amount"]),
            })
    return increases


def add_months(value: date, count: int, anchor_day: int | None = None) -> date:
    month_index = value.year * 12 + value.month - 1 + count
    year, mo = divmod(month_index, 12)
    mo += 1
    day = min(anchor_day or value.day, calendar.monthrange(year, mo)[1])
    return date(year, mo, day)


def upcoming_charges(subscriptions: list[dict], start: date,
                     days: int = 60) -> list[dict]:
    end = start + timedelta(days=days)
    results = []
    for s in subscriptions:
        if not s.get("is_active", 1) or not s.get("next_payment_date"):
            continue
        try:
            base = date.fromisoformat(str(s["next_payment_date"])[:10])
        except ValueError:
            continue
        step = 12 if s["billing_cycle"] == "연간" else 1
        # Original billing day stays anchored even across shorter months.
        current = base
        offset = 0
        while current < start and offset < 1200:
            offset += step
            current = add_months(base, offset, base.day)
        while current <= end and len(results) < 2500:
            results.append({"날짜": current, "서비스": s["service_name"],
                            "금액": int(s["amount"]), "카테고리": s["category"]})
            offset += step
            current = add_months(base, offset, base.day)
    return sorted(results, key=lambda r: (r["날짜"], r["서비스"]))
