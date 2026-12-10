"""Muted blush / warm ivory SUBLY visual design."""
import streamlit as st


CSS = """
<style>
@import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard/dist/web/static/pretendard.css');
:root {
    --rose: #A46C7D;
    --rose-dark: #815364;
    --rose-soft: #E9DADD;
    --paper: #F8F4F1;
    --ink: #493F43;
    --muted: #796C73;
}
.stApp, [data-testid="stAppViewContainer"] { background: #F8F4F1; color: #493F43; }
[data-testid="stSidebar"] { background: #EEE3E3 !important; border-right: 1px solid #E2D3D4; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: #5C4E55; }
[data-testid="stSidebar"] [role="radiogroup"] label { border-radius: 11px; margin-bottom: 5px; padding: 8px 8px; }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) { background: #DBC7CC; }
[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 2rem; max-width: 1250px; padding-bottom: 4rem; }
h1, h2, h3, h4 { color: #493F43; letter-spacing: -.035em; }
[data-testid="stMetric"] { background: #FFFFFF; border: 1px solid #EDE0E2; border-radius: 19px;
    padding: 18px 20px; box-shadow: 0 4px 18px rgba(103,73,82,.035); }
[data-testid="stMetricLabel"] { color: #84717A; }
[data-testid="stMetricValue"] { color: #765264; }
[data-testid="stVerticalBlockBorderWrapper"] { border-color: #E9DCDD !important; border-radius: 19px !important; }
.stButton button[kind="primary"], button[data-testid="stFormSubmitButton"]:hover { background: #A46C7D; border-color: #A46C7D; }
.stButton button, [data-testid="stFormSubmitButton"] button { border-radius: 10px; }
button:focus { box-shadow: 0 0 0 2px #E2C7D1 !important; }
[data-testid="stDataFrame"] { border-radius: 15px; overflow: hidden; }
.soft-note { color:#796C73; font-size:.93rem; margin-bottom: 1rem; }
.hero { border-radius: 22px; padding: 24px 30px; background: linear-gradient(125deg,#E7D6D9,#F5ECE9 74%);
    border:1px solid #E6D6D9; margin-bottom: 24px; }
.hero .mini { font-size:.78rem; letter-spacing:.15em; font-weight:750; color:#9B6678; }
.hero h2 { font-size:1.65rem; margin:9px 0 3px; font-weight:750; }
.hero p { color:#795F69; margin:0; font-size:.95rem; }
.brand { font-weight:850; letter-spacing:-.065em; font-size:1.75rem; color:#855668; line-height:1.2; }
.brand-caption { font-size:.65rem; letter-spacing:.16em; color:#9B7B86; margin:7px 0 20px; }
.cal-day { min-height:82px; background:#fffaf9; border:1px solid #EBDDE0; border-radius:11px;
    padding:8px; font-size:.79rem; color:#6B5962; overflow-wrap:anywhere; }
.cal-day .date { font-weight:730; font-size:.9rem; }
.cal-day .due { background:#E8D4D9; padding:3px 4px; border-radius:7px; margin-top:5px; font-size:.69rem; color:#704859; }
.cal-day.out { background:#F3EEEE; color:#BAABB0; }
.cal-head { text-align:center; font-size:.8rem; color:#8B747F; padding-bottom:5px; }
.small-rule { font-size:.83rem; color:#9A7D88; }

/* SUBLY 2.0 - soft blush refinements; retain all original app functions */
/* Apply the Korean typeface ONLY to text UI; never override Streamlit icon glyphs.
   In particular, ".stApp *" breaks Material Symbols and reveals English icon names. */
html, body, .stApp, [data-testid="stSidebar"],
.stMarkdown, .stMarkdown p, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3,
[data-testid="stMetricLabel"], [data-testid="stMetricValue"],
button, input, textarea, select {
    font-family: "Pretendard", "Apple SD Gothic Neo", "Noto Sans KR", "Malgun Gothic", sans-serif !important;
}
/* Restore Streamlit's built-in Material icon font (sidebar arrow, toolbar icons). */
[data-testid="stIconMaterial"],
[data-testid="stIconMaterial"] *,
.material-symbols-rounded,
.material-symbols-outlined,
.material-icons,
[class*="material-symbols"] {
    font-family: "Material Symbols Rounded", "Material Icons" !important;
    font-style: normal !important;
    font-weight: normal !important;
    font-feature-settings: "liga" !important;
    -webkit-font-feature-settings: "liga" !important;
}
/* Keep the sidebar expand / collapse controls visible on hover and click. */
[data-testid="stSidebarCollapseButton"],
[data-testid="stSidebarCollapsedControl"] {
    opacity: 1 !important;
    visibility: visible !important;
}

.stApp { background: linear-gradient(180deg, #F9F5F2 0%, #F6EFF1 100%); }
.stApp, .stApp p { color: #55474D; }
[data-testid="stSidebar"] {
    background: #F0E5E5 !important;
    border-right: 1px solid #E2D2D8;
}
[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
    padding-top: 1.6rem;
}
[data-testid="stSidebar"] [role="radiogroup"] {
    gap: 0.45rem;
}
/* Streamlit radio choices become clean, selectable menu cards. */
[data-testid="stSidebar"] [role="radiogroup"] label[data-baseweb="radio"] {
    width: 100%;
    padding: 0.77rem 0.85rem !important;
    border: 1px solid transparent;
    border-radius: 14px;
    background: transparent;
    transition: background-color .16s ease, box-shadow .16s ease;
    cursor: pointer;
    margin: 0;
}
/* Hide the visible radio marker, but retain its checked input for keyboard access. */
[data-testid="stSidebar"] [role="radiogroup"] label[data-baseweb="radio"] > div:first-child {
    position: absolute !important;
    opacity: 0 !important;
    width: 1px !important;
    height: 1px !important;
    overflow: hidden !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label[data-baseweb="radio"]:hover {
    background: #F9F2F2;
}
[data-testid="stSidebar"] [role="radiogroup"] label[data-baseweb="radio"]:has(input:checked) {
    background: #DEC8CF !important;
    border-color: #D7BDC6;
    box-shadow: 0 3px 12px rgba(115, 73, 90, .08);
}
[data-testid="stSidebar"] [role="radiogroup"] label[data-baseweb="radio"] p {
    font-size: .96rem !important;
    font-weight: 540;
    letter-spacing: -.02em;
    margin: 0;
    color: #65525A !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label[data-baseweb="radio"]:has(input:checked) p {
    font-weight: 720;
    color: #593E4A !important;
}
[data-testid="stMetric"] {
    background: rgba(255,255,255,.82);
    border: 1px solid #EBDEE1;
    border-radius: 20px;
    box-shadow: 0 5px 22px rgba(102, 73, 83, .045);
}
[data-testid="stMetricValue"] {
    font-weight: 750 !important;
    letter-spacing: -.035em;
    color: #69515D !important;
}
h1, h2, h3, h4 { font-weight: 720; letter-spacing: -.04em; }
[data-testid="stForm"] {
    background: rgba(255,255,255,.62);
    border-radius: 18px;
    border-color: #EADDE0;
}
.stButton > button, [data-testid="stFormSubmitButton"] button {
    border-radius: 12px;
    font-weight: 650;
}


/* SUBLY STUDIO / editorial pastel dashboard redesign */
:root { --subly-ink:#4D4248; --subly-rose:#9D7381; --subly-dust:#D9BBC5; --subly-sand:#E5D7CB; }
.stApp, [data-testid="stAppViewContainer"] {
    background:linear-gradient(140deg,#F9F5F3 0%,#F7F0F0 58%,#F6F3F0 100%) !important;
}
.block-container { max-width:1380px !important; padding:1.7rem 2.1rem 5rem !important; }
[data-testid="stSidebar"] {background:#EEE4E4 !important; min-width:265px; border-right:1px solid #E2D3D8 !important;}
[data-testid="stSidebarContent"] {padding:1.9rem 1.05rem 1rem !important;}
.sidebar-logo {font-size:3.15rem;font-weight:850;color:#745561;letter-spacing:-.09em;line-height:1.13;margin:0 0 8px 6px;text-shadow:0 1px 0 rgba(255,255,255,.55);}
.sidebar-logo span{color:#BC929F;}
.sidebar-logo .logo-dot{color:#C19CA8;}
.sidebar-tag{color:#9F7F8A;letter-spacing:.145em;font-size:.68rem;font-weight:760;margin:0 0 2.6rem 7px;}
.sidebar-mini-title{color:#B59AA1;font-size:.69rem;letter-spacing:.15em;font-weight:700;margin:0 0 .8rem 9px;}
.sidebar-bottom {margin:2.5rem .55rem .3rem;padding-top:1rem;border-top:1px solid #DBCAD0;font-size:.66rem;line-height:2;letter-spacing:.08em;color:#A38590;font-weight:650;}
.sidebar-bottom span {font-size:.7rem;letter-spacing:0;font-weight:400;color:#907D83;}
[data-testid="stSidebar"] [role="radiogroup"] {gap:.37rem !important;}
[data-testid="stSidebar"] [role="radiogroup"] label[data-baseweb="radio"] {
    padding:.86rem 1rem !important; border-radius:13px !important; border:1px solid transparent !important;
    background:transparent !important; margin:0 !important; transition:background .15s,transform .15s !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label[data-baseweb="radio"] p { font-family:"Pretendard","Segoe UI Emoji","Apple Color Emoji",sans-serif !important;font-size:1.08rem !important;line-height:1.38 !important;letter-spacing:-.02em;}
[data-testid="stSidebar"] [role="radiogroup"] label[data-baseweb="radio"]:has(input:checked) {
    background:#DCC8CE !important; border-color:#D2B9C1 !important; box-shadow:0 5px 14px #93758319 !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label[data-baseweb="radio"]:hover {background:#F8F1F0 !important;}
[data-testid="stSidebar"] [role="radiogroup"] label[data-baseweb="radio"]:has(input:checked):hover {background:#DCC8CE !important;}
/* Quiet hierarchy, large typography for data, compact labels */
.eyebrow {color:#B38D99;font-size:.72rem;letter-spacing:.16em;font-weight:750;margin:7px 0 10px;}
.page-greeting {font-size:clamp(1.52rem,2.3vw,2.05rem);font-weight:760;color:#4F4449;letter-spacing:-.055em;line-height:1.25;}
.page-deck {color:#99828B;font-size:.91rem;margin-top:.53rem;letter-spacing:-.01em;}
.today-chip {margin-left:auto;max-width:195px;text-align:center;background:#EEE2E3;border:1px solid #E5D3D8;color:#866A76;border-radius:30px;padding:.7rem .9rem;font-size:.72rem;font-weight:750;letter-spacing:.045em;}
.stat-card {border-radius:20px;padding:1.15rem 1.28rem;min-height:142px;box-shadow:0 7px 19px rgba(98,69,85,.035);border:1px solid #E9DBDF;box-sizing:border-box;margin:0 0 .4rem;}
.stat-rose {background:#E6D5D9;}
.stat-ivory {background:#FDFBFA;}
.stat-sand {background:#F1E7E2;}
.stat-plum {background:#E1CFD5;}
.stat-top{display:flex;justify-content:space-between;align-items:center;font-size:.77rem;font-weight:600;color:#856A75;gap:4px;}
.stat-icon{color:#A37C8A;font-size:.9rem;opacity:.75;}
.stat-value {font-size:clamp(1.37rem,2.1vw,1.9rem);color:#4E4049;font-weight:770;line-height:1.28;letter-spacing:-.055em;margin-top:18px;white-space:nowrap;}
.stat-detail{margin-top:8px;color:#9A818A;font-size:.73rem;}
/* Streamlit bordered containers are true content cards */
[data-testid="stVerticalBlockBorderWrapper"] > div[data-testid="stVerticalBlock"] {
    border-radius:18px;
}
div[data-testid="stVerticalBlockBorderWrapper"]:has(> div[data-testid="stVerticalBlock"]) {border-color:#E9DCE0;}
[data-testid="stVerticalBlockBorderWrapper"]:has(> div[data-testid="stVerticalBlock"]) {
    box-shadow:0 8px 22px rgba(100,70,90,.035);background:rgba(255,255,255,.67);
}
.panel-heading {display:flex;justify-content:space-between;align-items:baseline;gap:10px;margin:1px 0 2px;}
.panel-heading-title{color:#54444C;font-weight:760;font-size:1.06rem;letter-spacing:-.04em;}
.panel-heading-note{color:#B59BA3;letter-spacing:.09em;font-size:.62rem;font-weight:720;text-align:right;}
.panel-caption{color:#9B8991 !important;font-size:.8rem !important;margin:0 0 .85rem !important;}
.category-row{display:flex;align-items:center;justify-content:space-between;gap:10px;margin:15px 0 8px;color:#79636B;font-size:.87rem;}
.category-row strong{color:#5A4650;font-weight:680;}
.category-track,.budget-track{height:8px;width:100%;border-radius:20px;background:#F2E6E9;overflow:hidden;}
.category-fill,.budget-fill{height:100%;border-radius:20px;background:linear-gradient(90deg,#BF9BA6,#A77E8D);}
.upcoming-row{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:12px 0;border-bottom:1px solid #F0E5E8;}
.upcoming-row:last-of-type{border-bottom:0;}
.upcoming-info{display:flex;flex-direction:column;gap:6px;min-width:0;}
.upcoming-name{font-size:.89rem;font-weight:730;color:#624D57;overflow-wrap:anywhere;}
.upcoming-info small{font-size:.72rem;color:#A48C95;}
.upcoming-money{display:flex;flex-direction:column;gap:5px;align-items:flex-end;flex-shrink:0;}
.upcoming-money strong{font-size:.82rem;color:#604B55;white-space:nowrap;}
.d-day{color:#AC788B;background:#F5E8EC;border-radius:14px;padding:2px 8px;font-size:.67rem;font-weight:730;}
.budget-big{font-weight:750;font-size:1.27rem;color:#765763;margin:6px 0 12px;letter-spacing:-.045em;}
.budget-big span{font-size:.8rem;color:#B19CA4;font-weight:450;letter-spacing:0;}
.budget-foot{margin-top:9px;font-size:.81rem;color:#947682;}
.budget-empty{padding:10px 0;font-size:.91rem;color:#9C8490;line-height:1.8;}
.budget-empty strong{color:#6F5963;}
.check-note{background:#F5ECEE;border-radius:12px;padding:12px 13px;color:#826874;font-size:.82rem;line-height:1.6;}
.footer-note {font-size:.74rem !important;color:#B3A3A7 !important;margin-top:17px !important;}
/* Slightly refined charts/forms and safe icon fonts */
[data-testid="stMetric"]{background:#FCF9F9 !important;}
[data-testid="stForm"]{background:rgba(255,255,255,.86)!important;}
[data-testid="stAppViewContainer"] h1{font-size:1.7rem !important;}
[data-testid="stAppViewContainer"] h3{font-size:1.07rem !important;}
[data-testid="stIconMaterial"], [data-testid="stIconMaterial"] *,
.material-symbols-rounded,.material-symbols-outlined,[class*="material-symbols"]{
  font-family:"Material Symbols Rounded","Material Icons" !important;font-feature-settings:"liga" !important;
}
@media(max-width:900px){.block-container{padding:1.5rem .95rem 3rem !important;}.stat-card{min-height:120px;padding:1rem;}.stat-value{font-size:1.32rem;}}

/* SUBLY 3.1: larger colorful emoji navigation and recognizable wordmark */
[data-testid="stSidebar"] [role="radiogroup"] label[data-baseweb="radio"] {
    padding:.87rem 1.05rem !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label[data-baseweb="radio"] p {
    white-space:nowrap !important;
}
@media(max-width:600px){.sidebar-logo{font-size:2.8rem;}}

</style>
"""


def apply_styles():
    st.markdown(CSS, unsafe_allow_html=True)


def hero(title: str, subtitle: str, eyebrow: str = "YOUR MONEY, YOUR CONTROL") -> None:
    import html
    st.markdown(
        f'<div class="hero"><div class="mini">{html.escape(eyebrow)}</div>'
        f'<h2>{html.escape(title)}</h2><p>{html.escape(subtitle)}</p></div>',
        unsafe_allow_html=True,
    )
