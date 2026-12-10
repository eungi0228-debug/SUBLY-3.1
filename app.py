"""SUBLY 2.0 — calm pink subscription finance dashboard.
Run: python -m streamlit run app.py
"""
from __future__ import annotations

import calendar
import html
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from ai_report import create_ai_report, resolve_api_key
from analysis import (
    CATEGORIES, CYCLES, add_months, category_overlap, category_spending,
    categorize_service, monthly_equivalent, monthly_spending, payments_dataframe,
    price_increases, total_monthly_expected, upcoming_charges,
)
from csv_tools import normalize_payments, normalize_subscriptions, read_csv, to_csv_bytes
from database import (
    add_payment, add_subscription, bulk_add_payments, bulk_add_subscriptions,
    delete_payment, delete_subscription, initialize_db, list_payments,
    list_subscriptions, update_subscription, get_setting, set_setting,
)
from styles import apply_styles, hero

st.set_page_config(page_title="SUBLY | 나의 구독 관리", page_icon="🌷", layout="wide")
initialize_db()
apply_styles()

PINK = ["#A46C7D", "#D6AEB8", "#D8C4AD", "#947B88", "#C9A6A9", "#B3A6A0", "#835F6A", "#BFAAB0"]
MENU = [
    "🏠  나의 홈", "💳  구독 보관함", "📂  내역 가져오기",
    "📊  소비 흐름", "🗓️  결제 미리보기", "🎯  나의 목표", "✨  절약 코치",
]


def won(amount) -> str:
    return f"{round(float(amount)):,}원"


def notify(message: str) -> None:
    st.session_state["notice"] = message
    st.rerun()


def table(df: pd.DataFrame) -> None:
    st.dataframe(df, use_container_width=True, hide_index=True)


def chart_theme(fig, height: int = 320):
    fig.update_layout(
        height=height, margin=dict(l=12, r=12, t=12, b=12),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#604F57", family="sans-serif"),
        legend_title_text="", hoverlabel=dict(bgcolor="#F8F4F1"),
    )
    fig.update_xaxes(showgrid=False, linecolor="#E6D8DC")
    fig.update_yaxes(gridcolor="#E8DBDE", zeroline=False)
    return fig



def card_header(title: str, subtitle: str = "", note: str = ""):
    """Small content heading for a distinct bento panel."""
    st.markdown(
        '<div class="panel-heading"><span class="panel-heading-title">'
        + html.escape(title) + '</span>'
        + (f'<span class="panel-heading-note">{html.escape(note)}</span>' if note else '')
        + '</div>'
        + (f'<p class="panel-caption">{html.escape(subtitle)}</p>' if subtitle else ''),
        unsafe_allow_html=True,
    )


def statistic(label: str, value: str, detail: str, tint: str = 'ivory', icon: str = '●'):
    st.markdown(
        f'<div class="stat-card stat-{tint}">'
        f'<div class="stat-top"><span>{html.escape(label)}</span><span class="stat-icon">{html.escape(icon)}</span></div>'
        f'<div class="stat-value">{html.escape(value)}</div>'
        f'<div class="stat-detail">{html.escape(detail)}</div>'
        f'</div>', unsafe_allow_html=True,
    )


def sidebar():
    with st.sidebar:
        st.markdown('''<div class="sidebar-logo">S<span>U</span>BLY<span class="logo-dot">.</span></div>
        <div class="sidebar-tag">MY SUBSCRIPTION STUDIO</div>
        <div class="sidebar-mini-title">MY SPACE</div>''', unsafe_allow_html=True)
        selected = st.radio("서비스 메뉴", MENU, label_visibility="collapsed", key="main_menu")
        st.markdown('''<div class="sidebar-bottom">CALM MONEY, CLEAR MIND.<br><span>기록은 이 기기에 안전하게 저장돼요.</span></div>''', unsafe_allow_html=True)
        return selected


def dashboard(subs: list[dict], payments: list[dict]):
    active = [s for s in subs if s.get("is_active", 1)]
    monthly = total_monthly_expected(active)
    budget = int(get_setting("monthly_budget", "0") or 0)
    overlaps = category_overlap(active)
    upcoming = upcoming_charges(active, date.today(), 30)
    df = payments_dataframe(payments)
    months = monthly_spending(df)

    st.markdown('<div class="eyebrow">PERSONAL SUBSCRIPTION DASHBOARD</div>', unsafe_allow_html=True)
    header_left, header_right = st.columns([3, 1], vertical_alignment="center")
    with header_left:
        st.markdown('<div class="page-greeting">안녕하세요, 오늘의 구독은 어떤가요?</div>', unsafe_allow_html=True)
        st.markdown('<div class="page-deck">필요한 정보만 모아, 나만의 구독 생활을 가볍게 관리해요.</div>', unsafe_allow_html=True)
    with header_right:
        st.markdown(f'<div class="today-chip">TODAY　{date.today():%Y.%m.%d}</div>', unsafe_allow_html=True)
    st.write("")

    k1,k2,k3,k4=st.columns(4, gap="small")
    with k1: statistic("이번 달 예상 구독료", won(monthly), "현재 활성 구독 기준", "rose", "₩")
    with k2: statistic("나의 활성 구독", f"{len(active)}개", "이용 중인 서비스", "ivory", "◈")
    with k3: statistic("1년 예상 구독료", won(monthly*12), "현재 구독 유지 가정", "sand", "↗")
    with k4: statistic("이번 달 목표", won(budget) if budget else "미설정", "월 지출 목표 · 직접 설정", "plum", "◎")

    main, side = st.columns([1.65, 1], gap="medium")
    with main:
        with st.container(border=True):
            card_header("월별 결제 기록", "CSV로 불러온 과거 결제 내역을 월별로 보여줘요.", "REAL DATA")
            if months.empty:
                st.info("과거 결제 내역이 아직 없어요. '내역 가져오기'에서 CSV를 올려주세요.")
            else:
                fig = px.line(months, x="월", y="금액", markers=True,
                              color_discrete_sequence=["#9D7381"])
                fig.update_traces(line_width=3.4, marker_size=8, fill="tozeroy",
                                  fillcolor="rgba(190,155,165,.14)")
                fig.update_yaxes(tickformat=",", title_text="")
                fig.update_xaxes(title_text=None)
                st.plotly_chart(chart_theme(fig, height=285), use_container_width=True)
        with st.container(border=True):
            card_header("카테고리별 구독 구성", "활성 구독의 월 환산 금액 기준이에요.", "MY SUBSCRIPTIONS")
            group_amounts = {}
            for sub in active:
                group_amounts[sub["category"]] = group_amounts.get(sub["category"],0) + monthly_equivalent(sub)
            if not group_amounts:
                st.info("'구독 보관함'에서 첫 구독을 등록해 보세요.")
            else:
                for category, value in sorted(group_amounts.items(),key=lambda x:-x[1]):
                    ratio=round((value / monthly)*100) if monthly else 0
                    st.markdown(
                        f'<div class="category-row"><span>{html.escape(category)}</span><strong>{won(value)}</strong></div>'
                        f'<div class="category-track"><div class="category-fill" style="width:{min(100,ratio)}%"></div></div>',
                        unsafe_allow_html=True,
                    )
    with side:
        with st.container(border=True):
            card_header("다가오는 자동 결제", "앞으로 30일 안에 예정된 결제", "NEXT 30 DAYS")
            if upcoming:
                for item in upcoming[:5]:
                    day=(item["날짜"]-date.today()).days
                    tag="오늘" if day==0 else f"D-{day}"
                    st.markdown(
                        f'<div class="upcoming-row"><div class="upcoming-info">'
                        f'<span class="upcoming-name">{html.escape(item["서비스"])}</span>'
                        f'<small>{item["날짜"]:%m월 %d일} · {html.escape(item["카테고리"])}</small></div>'
                        f'<div class="upcoming-money"><strong>{won(item["금액"])}</strong>'
                        f'<span class="d-day">{tag}</span></div></div>', unsafe_allow_html=True,
                    )
            else:
                st.info("30일 안에 예정된 결제가 없어요.")
        with st.container(border=True):
            card_header("나의 구독 목표", "예산을 설정해 소비를 더 명확하게 관리해요.", "MONEY PLAN")
            if budget > 0:
                progress = min(100, round(monthly / budget * 100))
                remainder = budget - monthly
                st.markdown(
                    f'<div class="budget-big">{won(monthly)} <span>/ {won(budget)}</span></div>'
                    f'<div class="budget-track"><div class="budget-fill" style="width:{progress}%"></div></div>'
                    f'<div class="budget-foot">'
                    + (f'목표까지 {won(remainder)} 여유 있어요.' if remainder >= 0 else f'목표를 {won(-remainder)} 초과했어요.')
                    + '</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="budget-empty">월 예산을 설정하면<br><strong>구독료와 목표를 비교</strong>해 드려요.</div>',unsafe_allow_html=True)
            st.caption("왼쪽 '나의 목표'에서 월 지출 목표를 설정할 수 있어요.")
        with st.container(border=True):
            card_header("오늘의 구독 체크", "한 번만 살펴보면 좋은 항목들", "QUICK CHECK")
            if overlaps:
                st.markdown(f'<div class="check-note">같은 유형의 구독이 <strong>{len(overlaps)}개 카테고리</strong>에서 겹쳐요.</div>',unsafe_allow_html=True)
                for category, names in overlaps[:2]:
                    st.caption(f"{category} · {', '.join(names)}")
            else:
                st.markdown('<div class="check-note">현재 동일 카테고리 중복 검토 항목이 없어요.</div>',unsafe_allow_html=True)
            changes = price_increases(payments)
            if changes:
                st.caption(f"가격 인상 검토 · {len(changes)}개 서비스")
            st.caption("자동 해지나 결제 변경은 하지 않습니다.")
    st.markdown('<p class="footer-note">SUBLY · 구독 데이터와 과거 결제 기록을 구분해 계산합니다. 예시 CSV 사용 시 결과는 가상 데이터입니다.</p>', unsafe_allow_html=True)


def manage_subscriptions(subs: list[dict]):
    hero("나의 구독 보관함", "구독을 모아 보고, 필요한 서비스만 남기는 공간이에요.", "YOUR SUBSCRIPTION LIBRARY")
    tabs = st.tabs(["모아보기", "새 구독 추가", "정보 변경하기", "절약 계산기"])
    with tabs[0]:
        if not subs:
            st.info("등록된 구독이 없어요. '새 구독 등록' 탭을 클릭해 주세요.")
        else:
            find_col, state_col = st.columns([2, 1])
            search = find_col.text_input("서비스 빠른 찾기", placeholder="서비스 이름을 입력하세요", key="sub_search")
            state = state_col.selectbox("구독 상태", ["전체", "이용 중", "해지/중지"], key="sub_status_filter")
            visible_subs = [s for s in subs if search.strip().lower() in s["service_name"].lower()]
            if state == "이용 중":
                visible_subs = [s for s in visible_subs if s["is_active"]]
            elif state == "해지/중지":
                visible_subs = [s for s in visible_subs if not s["is_active"]]
            st.caption(f"검색 결과 {len(visible_subs)}개 / 전체 {len(subs)}개 · 입력하면 바로 필터링됩니다.")
            records = []
            for s in visible_subs:
                records.append({
                    "ID": s["id"], "서비스": s["service_name"], "카테고리": s["category"],
                    "결제 금액": won(s["amount"]), "주기": s["billing_cycle"],
                    "다음 결제일": s["next_payment_date"] or "미등록",
                    "상태": "이용 중" if s["is_active"] else "해지/중지",
                })
            if records:
                table(pd.DataFrame(records))
            else:
                st.info("조건에 해당하는 구독이 없어요. 검색어나 상태를 바꿔주세요.")
            export = pd.DataFrame(subs)[["service_name", "category", "amount", "billing_cycle", "next_payment_date", "is_active"]]
            st.download_button("구독 목록 CSV 다운로드", to_csv_bytes(export), file_name="subly_subscriptions.csv",
                               mime="text/csv", key="sub_export")

    with tabs[1]:
        with st.container(border=True):
            card_header("자주 쓰는 서비스 빠른 추가", "금액은 요청하신 금액으로 미리 채워져 있어요. 버튼을 누르면 즉시 저장돼요.", "QUICK ADD")
            q1, q2 = st.columns(2, gap="medium")
            quick_services = [
                {"name": "애플뮤직", "aliases": {"애플뮤직", "apple music", "applemusic"},
                 "category": "음악", "amount": 990, "icon": "🎵"},
                {"name": "라프텔", "aliases": {"라프텔", "laftel"},
                 "category": "OTT", "amount": 3500, "icon": "🎬"},
            ]
            for col, service in zip((q1, q2), quick_services):
                with col:
                    existing = any(
                        sub["service_name"].strip().casefold() in service["aliases"]
                        for sub in subs
                    )
                    if st.button(
                        f'{service["icon"]} {service["name"]} · 월 {service["amount"]:,}원',
                        key=f'quick_add_{service["name"]}',
                        use_container_width=True,
                        disabled=existing,
                    ):
                        # 결제일을 사용자가 알려주지 않았으므로 날짜를 임의로 만들지 않아요.
                        add_subscription(service["name"], service["category"],
                                         service["amount"], "월간", "")
                        notify(f'{service["name"]}이(가) 구독 보관함에 저장됐어요! 다음 결제일은 정보 변경하기에서 입력할 수 있어요.')
                    if existing:
                        st.caption("✅ 이미 구독 보관함에 등록됨")
            st.caption("📅 결제일은 미설정으로 저장됩니다. 실제 결제일을 아는 경우 '정보 변경하기' 탭에서 입력하세요.")
        st.write("")
        with st.form("add_subscription_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            name = c1.text_input("서비스 이름 *", placeholder="예: 넷플릭스")
            category = c2.selectbox("카테고리", CATEGORIES)
            c3, c4 = st.columns(2)
            amount = c3.number_input("결제 금액 (원) *", min_value=0, value=0, step=100, format="%d")
            cycle = c4.selectbox("결제 주기", CYCLES)
            due = st.date_input("다음 결제일", value=date.today())
            st.caption("서비스명과 결제 금액은 필수입니다. 다음 결제일은 실제 청구 예정일을 입력하세요.")
            submit = st.form_submit_button("구독 등록하기", type="primary")
        if submit:
            if not name.strip() or amount <= 0:
                st.error("서비스 이름과 0원보다 큰 결제 금액을 입력해 주세요.")
            else:
                add_subscription(name, category, int(amount), cycle, due.isoformat())
                notify(f"'{name.strip()}' 구독이 저장되었습니다!")

    with tabs[2]:
        if not subs:
            st.info("수정할 구독이 없어요.")
        else:
            options = {s["id"]: s for s in subs}
            chosen = st.selectbox("수정할 구독 선택", list(options),
                                  format_func=lambda i: f"{options[i]['service_name']} · #{i}")
            selected = options[chosen]
            try:
                selected_due = date.fromisoformat(selected["next_payment_date"])
            except (ValueError, TypeError):
                selected_due = date.today()
            with st.form("edit_subscription_form"):
                c1, c2 = st.columns(2)
                e_name = c1.text_input("서비스명", value=selected["service_name"])
                e_category = c2.selectbox("카테고리", CATEGORIES,
                    index=CATEGORIES.index(selected["category"]) if selected["category"] in CATEGORIES else len(CATEGORIES)-1)
                c3, c4 = st.columns(2)
                e_amount = c3.number_input("결제 금액 (원)", min_value=0,
                                            value=int(selected["amount"]), step=100)
                e_cycle = c4.selectbox("결제 주기", CYCLES,
                                       index=CYCLES.index(selected["billing_cycle"]) if selected["billing_cycle"] in CYCLES else 0)
                e_due = st.date_input("다음 결제일", value=selected_due)
                e_active = st.checkbox("현재 이용 중", value=bool(selected["is_active"]))
                saved = st.form_submit_button("수정 내용 저장", type="primary")
            if saved:
                if not e_name.strip() or e_amount <= 0:
                    st.error("서비스명과 유효한 금액을 입력해 주세요.")
                else:
                    update_subscription(chosen, e_name, e_category, int(e_amount), e_cycle,
                                        e_due.isoformat(), e_active)
                    notify("구독 정보가 수정되었습니다.")
            st.divider()
            confirm = st.checkbox("선택한 구독을 삭제하겠습니다 (실제 결제 기록은 유지됨).", key=f"delete_confirm_{chosen}")
            if st.button("선택한 구독 삭제", disabled=not confirm):
                delete_subscription(chosen)
                notify("구독 항목이 삭제되었습니다. 과거 결제 내역은 남아 있습니다.")

    with tabs[3]:
        active = [s for s in subs if s["is_active"]]
        st.write("실제 해지 없이, 해지했을 때 절약할 금액을 계산하는 기능입니다.")
        if not active:
            st.info("현재 활성 구독이 없습니다.")
        else:
            by_id = {s["id"]: s for s in active}
            selected_ids = st.multiselect("해지를 가정할 구독 선택", list(by_id),
                format_func=lambda i: f"{by_id[i]['service_name']} · {won(monthly_equivalent(by_id[i]))}/월")
            save = sum(monthly_equivalent(by_id[i]) for i in selected_ids)
            c1, c2, c3 = st.columns(3)
            c1.metric("월 예상 절약액", won(save))
            c2.metric("연 예상 절약액", won(save * 12))
            c3.metric("조정 후 월 예상액", won(total_monthly_expected(active) - save))
            st.caption("월 환산 추정치입니다. 연간 선불 결제의 중도 환불 여부는 반영하지 않습니다.")


def upload_csv():
    hero("내역 가져오기", "CSV를 업로드해 과거 결제를 정리하고, 서비스별로 자동 분류해요.", "IMPORT & ORGANIZE")
    st.info("결제 내역과 구독 목록은 서로 다른 데이터입니다. 결제 내역은 실제 지출 분석에, 구독 목록은 예상 지출·캘린더에 사용합니다.")
    tabs = st.tabs(["💸 결제 내역 가져오기", "📋 구독 목록 가져오기", "✍️ 결제 직접 등록", "📤 기록 내보내기"])
    sample_dir = Path(__file__).resolve().parent / "samples"

    with tabs[0]:
        st.write("**필수 열:** `payment_date`, `service_name`, `amount`  /  선택 열: `category`, `description`")
        path = sample_dir / "sample_payments.csv"
        if path.exists():
            st.download_button("결제 내역 예시 CSV 받기", path.read_bytes(),
                               file_name="sample_payments.csv", mime="text/csv")
        uploaded = st.file_uploader("결제 내역 CSV 선택", type="csv", key="payments_uploader")
        if uploaded is not None:
            try:
                data = read_csv(uploaded.getvalue())
                normalized, errors = normalize_payments(data)
                st.caption(f"읽은 행: {len(data)}개 · 등록 가능: {len(normalized)}개 · 오류: {len(errors)}개")
                if normalized:
                    table(pd.DataFrame(normalized).head(20))
                    st.caption("카테고리가 없거나 인식되지 않으면 서비스 이름과 설명의 키워드로 자동 분류합니다.")
                if errors:
                    st.warning("건너뛸 행: " + " / ".join(errors[:8]))
                if st.button("검토한 결제 내역 DB에 저장", disabled=not normalized, type="primary"):
                    added = bulk_add_payments(normalized)
                    notify(f"실제 결제 내역 {added}건이 새로 저장되었습니다. 중복/기존 {len(normalized)-added}건은 제외했습니다.")
            except Exception as ex:
                st.error(f"CSV 파일을 처리하지 못했습니다: {ex}")

    with tabs[1]:
        st.write("**필수 열:** `service_name`, `amount`, `billing_cycle`, `next_payment_date`  / 선택: `category`")
        path = sample_dir / "sample_subscriptions.csv"
        if path.exists():
            st.download_button("구독 목록 예시 CSV 받기", path.read_bytes(),
                               file_name="sample_subscriptions.csv", mime="text/csv")
        uploaded = st.file_uploader("구독 목록 CSV 선택", type="csv", key="subscription_uploader")
        if uploaded is not None:
            try:
                data = read_csv(uploaded.getvalue())
                normalized, errors = normalize_subscriptions(data)
                st.caption(f"읽은 행: {len(data)}개 · 등록 가능: {len(normalized)}개 · 오류: {len(errors)}개")
                if normalized:
                    table(pd.DataFrame(normalized).head(20))
                if errors:
                    st.warning("건너뛸 행: " + " / ".join(errors[:8]))
                if st.button("검토한 구독 목록 DB에 저장", disabled=not normalized, type="primary"):
                    added = bulk_add_subscriptions(normalized)
                    notify(f"구독 목록 {added}건을 저장했습니다. 이미 있는 동일 항목은 제외했습니다.")
            except Exception as ex:
                st.error(f"CSV 파일을 처리하지 못했습니다: {ex}")

    with tabs[2]:
        with st.form("payment_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            paid_on = c1.date_input("결제한 날짜", value=date.today())
            name = c2.text_input("결제 서비스명", placeholder="예: 넷플릭스")
            c3, c4 = st.columns(2)
            amount = c3.number_input("실제 결제액 (원)", min_value=0, value=0, step=100)
            group = c4.selectbox("카테고리", ["자동 분류"] + CATEGORIES)
            description = st.text_input("메모 (선택)", placeholder="예: 12월 정기 결제")
            saved = st.form_submit_button("실제 결제 기록 추가", type="primary")
        if saved:
            if not name.strip() or amount <= 0:
                st.error("서비스 이름과 결제 금액을 입력해 주세요.")
            else:
                resolved = categorize_service(name, description) if group == "자동 분류" else group
                success = add_payment(paid_on.isoformat(), name, resolved, int(amount), description)
                notify("결제 내역이 저장되었습니다." if success else "이미 동일한 결제 내역이 저장돼 있습니다.")

    with tabs[3]:
        payments = list_payments()
        if not payments:
            st.info("다운로드할 실제 결제 기록이 아직 없습니다.")
        else:
            fields = ["payment_date", "service_name", "category", "amount", "description"]
            st.download_button("실제 결제 내역 CSV 다운로드", to_csv_bytes(pd.DataFrame(payments)[fields]),
                               file_name="subly_payments.csv", mime="text/csv")
            table(pd.DataFrame(payments)[["id"] + fields].rename(columns={
                "id": "ID", "payment_date": "날짜", "service_name": "서비스",
                "category": "카테고리", "amount": "금액", "description": "메모"}))
            st.divider()
            choices = {p["id"]: p for p in payments}
            choice = st.selectbox("잘못 입력한 결제 기록 선택", list(choices),
                format_func=lambda i: f"#{i} {choices[i]['payment_date']} {choices[i]['service_name']} {won(choices[i]['amount'])}")
            confirm = st.checkbox("선택한 결제 기록을 삭제하겠습니다.", key="payment_delete_confirm")
            if st.button("선택한 결제 기록 삭제", disabled=not confirm):
                delete_payment(choice)
                notify("선택한 결제 기록을 삭제했습니다.")


def analysis_view(payments: list[dict]):
    hero("소비 흐름 리포트", "과거 결제 기록을 바탕으로 내 소비 패턴을 읽어보세요.", "SPENDING STORIES")
    df = payments_dataframe(payments)
    if df.empty:
        st.info("분석할 실제 결제 기록이 없습니다. '내역 가져오기' 메뉴에서 내역을 입력하세요.")
        return
    scope = st.selectbox("분석 기간", ["전체 기간", "최근 3개월", "최근 6개월", "최근 12개월"])
    filtered = df.copy()
    if scope != "전체 기간":
        number = int(scope.split()[1].replace("개월", ""))
        cutoff = pd.Timestamp(date.today()) - pd.DateOffset(months=number)
        filtered = filtered[filtered["payment_date"] >= cutoff]
    if filtered.empty:
        st.info("선택한 기간에 결제 기록이 없습니다. 분석 기간을 바꿔보세요.")
        return
    c1, c2, c3 = st.columns(3)
    c1.metric("실제 지출 합계", won(filtered["amount"].sum()))
    c2.metric("결제 건수", f"{len(filtered):,}건")
    c3.metric("이용 서비스 수", f"{filtered['service_name'].nunique()}개")
    c1, c2 = st.columns([1.4, 1], gap="large")
    with c1:
        st.subheader("월별 실제 지출")
        grouped = monthly_spending(filtered)
        fig = px.bar(grouped, x="월", y="금액", color_discrete_sequence=[PINK[0]],
                     text="금액")
        fig.update_traces(texttemplate="%{text:,.0f}", textposition="outside")
        fig.update_yaxes(title_text="원", tickformat=",")
        fig.update_xaxes(title_text=None)
        st.plotly_chart(chart_theme(fig), use_container_width=True)
    with c2:
        st.subheader("카테고리별 비중")
        grouped = category_spending(filtered)
        fig = px.pie(grouped, names="카테고리", values="금액", hole=.57,
                     color_discrete_sequence=PINK)
        fig.update_traces(textinfo="percent+label", textposition="outside")
        st.plotly_chart(chart_theme(fig), use_container_width=True)
    st.subheader("서비스별 실제 결제액")
    per_service = (filtered.groupby("service_name", as_index=False)["amount"].sum()
                   .sort_values("amount", ascending=False)
                   .rename(columns={"service_name": "서비스", "amount": "총 결제액"}))
    table(per_service)
    st.divider()
    st.subheader("구독료 인상 검토")
    increases = price_increases(payments)
    if increases:
        st.caption("서비스별 최신 두 건의 결제 금액을 단순 비교합니다. 요금제 변경이나 일회성 비용일 수 있어 직접 확인이 필요해요.")
        table(pd.DataFrame(increases))
    else:
        st.info("두 번 이상 결제된 서비스 중 최근 금액이 오른 사례가 아직 확인되지 않았어요.")
    st.caption("실제 지출 통계는 '결제 기록'으로만 계산합니다. 기록이 없는 월은 실제 결제액을 추정해 넣지 않습니다.")


def calendar_view(subs: list[dict]):
    hero("결제 미리보기", "앞으로 청구될 구독료를 달력에서 미리 확인해요.", "MY BILLING CALENDAR")
    active = [s for s in subs if s.get("is_active", 1)]
    if not active:
        st.info("활성 구독이 없어요. 구독 관리에서 먼저 등록해 주세요.")
        return
    month_offset = st.selectbox("확인할 달", options=list(range(12)),
        format_func=lambda n: add_months(date.today().replace(day=1), n).strftime("%Y년 %m월"))
    first = add_months(date.today().replace(day=1), month_offset)
    last = first.replace(day=calendar.monthrange(first.year, first.month)[1])
    # Starting from the first of the chosen month includes any scheduled charges in that month.
    due = upcoming_charges(active, first, (last-first).days)
    by_day: dict[int, list[dict]] = {}
    for entry in due:
        by_day.setdefault(entry["날짜"].day, []).append(entry)
    m1, m2 = st.columns(2)
    m1.metric("이번 달 예정 결제", f"{len(due)}건")
    m2.metric("이번 달 예정 결제액", won(sum(x["금액"] for x in due)))
    cols = st.columns(7)
    for col, day_name in zip(cols, ["일", "월", "화", "수", "목", "금", "토"]):
        col.markdown(f'<div class="cal-head">{day_name}</div>', unsafe_allow_html=True)
    weeks = calendar.Calendar(firstweekday=6).monthdayscalendar(first.year, first.month)
    for week in weeks:
        cols = st.columns(7, gap="small")
        for col, day in zip(cols, week):
            if day == 0:
                content = '<div class="cal-day out">&nbsp;</div>'
            else:
                entries = by_day.get(day, [])
                labels = "".join(
                    f'<div class="due">{html.escape(x["서비스"][:11])} · {won(x["금액"])}</div>'
                    for x in entries[:2]
                )
                if len(entries) > 2:
                    labels += f'<div class="due">외 {len(entries)-2}건</div>'
                content = f'<div class="cal-day"><div class="date">{day}</div>{labels}</div>'
            col.markdown(content, unsafe_allow_html=True)
    st.divider()
    if due:
        table(pd.DataFrame(due).assign(날짜=lambda x: x["날짜"].astype(str)))
    else:
        st.info("이 달에는 등록된 결제 예정일이 없어요.")
    st.caption("결제일은 입력된 결제 주기를 토대로 계산한 예상일입니다. 실제 청구일과 차이가 날 수 있습니다.")



def goal_view(subs: list[dict]):
    hero("나의 구독 목표", "한 달에 구독료를 얼마까지 쓰고 싶은지 정하고, 절약 가능성을 비교해 보세요.", "MY MONEY PLAN")
    active = [s for s in subs if s.get("is_active", 1)]
    current = total_monthly_expected(active)
    current_budget = int(get_setting("monthly_budget", "0") or 0)
    left, right = st.columns([1.05, 1], gap="large")
    with left:
        with st.container(border=True):
            card_header("월 구독료 목표 세우기", "목표액은 이 컴퓨터의 SUBLY 데이터베이스에 저장돼요.", "STEP 01")
            with st.form("goal_form"):
                budget = st.number_input("한 달 구독료 목표 (원)", min_value=0, max_value=100000000,
                                         value=current_budget, step=1000, format="%d")
                st.caption("0원을 저장하면 목표가 해제됩니다.")
                saved = st.form_submit_button("나의 목표 저장", type="primary")
            if saved:
                set_setting("monthly_budget", str(int(budget)))
                notify("월 구독료 목표가 저장됐어요.")
            st.metric("현재 예상 월 구독료", won(current))
            if current_budget:
                delta = current_budget - current
                if delta >= 0:
                    st.success(f"현재 목표보다 {won(delta)} 적게 쓰고 있어요.")
                else:
                    st.warning(f"목표를 달성하려면 월 {won(-delta)}을 줄여야 해요.")
            else:
                st.info("첫 목표액을 입력하면 여기에서 달성 현황을 볼 수 있어요.")
    with right:
        with st.container(border=True):
            card_header("구독 정리 아이디어", "해지 가정에 따른 목표 달성 가능성을 살펴봐요.", "STEP 02")
            if not active:
                st.info("활성 구독을 등록하면 절약 아이디어가 나타나요.")
            else:
                sorted_subs = sorted(active, key=monthly_equivalent, reverse=True)
                selected = st.multiselect(
                    "잠시 쉬어갈 구독 선택", [s["id"] for s in sorted_subs],
                    format_func=lambda i: next((f'{s["service_name"]} · {won(monthly_equivalent(s))}/월' for s in sorted_subs if s["id"]==i),str(i)),
                    key="goal_saving_candidates",
                )
                projected = sum(monthly_equivalent(s) for s in sorted_subs if s["id"] in selected)
                st.metric("선택 시 예상 절약액", won(projected))
                st.metric("조정 후 월 예상액", won(current-projected))
                if current_budget:
                    if current-projected <= current_budget:
                        st.success("이 조합이라면 설정한 목표를 달성할 수 있어요!")
                    else:
                        st.info(f"목표까지 {won(current-projected-current_budget)} 더 줄여야 해요.")
                st.caption("선택만으로 구독이 해지되지는 않아요. 절약액은 월 환산 추정치입니다.")
    with st.container(border=True):
        card_header("한눈에 보는 구독료", "서비스별 월 환산액 순서대로 정리했어요.", "MY PRIORITIES")
        if active:
            view = pd.DataFrame([
                {"서비스":s["service_name"],"카테고리":s["category"],"결제 주기":s["billing_cycle"],
                 "월 환산액":round(monthly_equivalent(s))}
                for s in active
            ]).sort_values("월 환산액", ascending=False)
            table(view)
        else:
            st.info("이용 중인 구독이 없어요.")

def ai_view(subs: list[dict], payments: list[dict]):
    hero("나만의 절약 코치", "기록된 소비를 정리하고 AI와 함께 절약 아이디어를 찾아요.", "SMART SAVINGS COACH")

    # 1) 카드형 기본 요약 — OpenAI API를 사용하지 않고 직접 계산합니다.
    active = [s for s in subs if s.get("is_active", 1)]
    monthly = total_monthly_expected(active)
    overlaps = category_overlap(active)
    total_paid = sum(int(p.get("amount", 0)) for p in payments)
    latest_payment = max((str(p.get("payment_date", "")) for p in payments), default="기록 없음")

    st.subheader("한눈에 보는 구독 현황")
    with st.container(border=True):
        st.markdown("**현재 이용 중인 구독**")
        st.caption("'구독 관리'에 등록한 활성 구독을 기준으로 계산한 예상 금액이에요.")
        c1, c2, c3 = st.columns(3)
        c1.metric("활성 구독", f"{len(active)}개")
        c2.metric("예상 월 구독료", won(monthly))
        c3.metric("예상 연 구독료", won(monthly * 12))
        st.caption("연간 결제 서비스는 월 환산해서 계산했으며, 실제 청구 금액과는 다를 수 있어요.")

    with st.container(border=True):
        st.markdown("**과거 결제 내역**")
        st.caption("CSV 업로드 또는 직접 등록한 결제 기록만 집계해요. 현재 구독료에 더하지 않아요.")
        c1, c2, c3 = st.columns(3)
        c1.metric("저장된 결제 기록", f"{len(payments)}건")
        c2.metric("기록된 누적 지출", won(total_paid))
        c3.metric("마지막 결제일", latest_payment)
        st.caption("누적 지출은 저장된 결제 내역 전체의 합계이며, 월 구독료나 다음 결제 예정액을 뜻하지 않아요.")

    st.subheader("중복 구독 점검")
    with st.container(border=True):
        if overlaps:
            st.write(f"같은 카테고리에 구독이 여러 개인 항목이 **{len(overlaps)}개** 있어요.")
            for category, names in overlaps:
                st.markdown(f"- **{category}**: {', '.join(names)}")
            st.caption("중복 이용 가능성을 알려주는 것이며, 사용 빈도를 확인한 후 해지 여부를 결정하세요.")
        else:
            st.success("현재 구독 목록에서 동일 카테고리 중복 검토 항목이 없어요.")

    st.caption("위 3개 영역은 SUBLY가 저장된 데이터를 계산한 기본 요약이며, OpenAI API의 AI 분석 결과가 아니에요.")
    st.divider()

    # 2) 실제 OpenAI API 호출 — 사용자가 버튼을 누를 때만 실행합니다.
    st.subheader("AI 맞춤 절약 레터")
    st.write("현재 구독과 과거 결제 내역을 참고해 나만의 절약 제안을 작성해요. 실제 생성 시 OpenAI API를 사용합니다.")
    key = resolve_api_key()
    if not key:
        st.warning("아직 API 키가 연결되지 않았습니다. .streamlit/secrets.toml 파일에서 OPENAI_API_KEY를 설정하면 사용할 수 있습니다.")
    st.caption("AI 분석 요청 버튼을 눌렀을 때만 API를 호출합니다. 서비스명·결제금액 등이 전송될 수 있고, 별도 API 요금이 발생할 수 있어요.")
    if st.button("✨ AI 리포트 생성하기", type="primary", disabled=not bool(key)):
        with st.spinner("AI가 데이터를 분석하고 있어요..."):
            try:
                report = create_ai_report(subs, payments, key)
                st.session_state["ai_report"] = report
            except Exception as ex:
                st.error(f"AI 연결에 실패했습니다. API 키, 계정 잔액, 네트워크를 확인하세요. ({type(ex).__name__})")
    if st.session_state.get("ai_report"):
        st.success("AI 분석 결과")
        st.markdown(st.session_state["ai_report"])
        st.download_button("AI 리포트 텍스트 저장", st.session_state["ai_report"].encode("utf-8"),
                           file_name="SUBLY_AI_report.txt", mime="text/plain")


menu = sidebar()
subscriptions = list_subscriptions()
payments = list_payments()

if "notice" in st.session_state:
    st.success(st.session_state.pop("notice"))

if menu == MENU[0]:
    dashboard(subscriptions, payments)
elif menu == MENU[1]:
    manage_subscriptions(subscriptions)
elif menu == MENU[2]:
    upload_csv()
elif menu == MENU[3]:
    analysis_view(payments)
elif menu == MENU[4]:
    calendar_view(subscriptions)
elif menu == MENU[5]:
    goal_view(subscriptions)
elif menu == MENU[6]:
    ai_view(subscriptions, payments)
