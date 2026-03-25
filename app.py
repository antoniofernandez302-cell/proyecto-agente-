"""
Mercado Insight — Home: Daily Briefing.
Ticker en vivo · Briefing diario del mercado con un clic · Acceso a módulos.
Ejecutar con: streamlit run app.py
"""

import re
import base64
from pathlib import Path
import yfinance as yf
import streamlit as st
import pandas as pd
from datetime import date

from services.db import (
    init_db, save_briefing, get_briefing, get_briefing_with_meta,
    get_portfolio, get_recent_reports, get_chat_sessions,
)
from services.report_data import get_macro_data, get_sector_data, get_stocks_data
from services.report_generator import stream_report, report_to_pdf
from services.market import get_current_prices
from services.sidebar import render_sidebar, GLOBAL_CSS

st.set_page_config(
    page_title="Mercado Insight",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_db()
render_sidebar("Briefing Diario")

# Usuario opcional — la home es pública (briefing visible sin login)
_user    = st.session_state.get("_auth_user")
_user_id = _user["id"] if _user else None

# Botón de login arriba a la derecha (solo si no hay sesión activa)
if not _user:
    _, _col_login = st.columns([7, 1])
    with _col_login:
        st.page_link("pages/9_Login.py", label="Login", icon="🔑")

# ══════════════════════════════════════════════════════════════════════════
# CSS
# ══════════════════════════════════════════════════════════════════════════

st.markdown("""
<style>
/* ── Ticker tape ──────────────────────────────────────────────────────── */
.ticker-outer {
    background: #0b2545;
    overflow: hidden;
    padding: 8px 0;
    border-radius: 3px;
    margin-bottom: 16px;
    border-bottom: 1px solid rgba(226,185,111,0.2);
}
.ticker-inner {
    display: inline-flex;
    gap: 36px;
    animation: marquee 55s linear infinite;
    white-space: nowrap;
}
.ticker-outer:hover .ticker-inner { animation-play-state: paused; }
@keyframes marquee {
    0%   { transform: translateX(0); }
    100% { transform: translateX(-50%); }
}
.ti      { display: inline-flex; align-items: center; gap: 6px; padding: 0 4px;
           font-size: 0.78rem; font-family: 'Inter', sans-serif; }
.ti-sep  { color: rgba(255,255,255,0.15); }
.ti-name { color: #e2b96f; font-weight: 600; letter-spacing: 0.3px; }
.ti-price{ color: rgba(255,255,255,0.9); font-weight: 500; }
.ti-up   { color: #4ade80; font-weight: 600; }
.ti-down { color: #f87171; font-weight: 600; }

/* ── Hero banner ──────────────────────────────────────────────────────── */
.hero-banner {
    position: relative;
    border-radius: 6px;
    overflow: hidden;
    margin-bottom: 0;
    height: 200px;
    display: flex;
    align-items: center;
    justify-content: center;
}
.hero-bg {
    position: absolute;
    inset: 0;
    background-size: cover;
    background-position: center 35%;
    filter: brightness(0.55);
}
.hero-content {
    position: relative;
    z-index: 1;
    text-align: center;
    padding: 0 20px;
}
.hero-title {
    font-size: 2.2rem !important;
    font-weight: 800 !important;
    color: white !important;
    letter-spacing: -0.8px;
    margin: 0 0 4px 0 !important;
    border: none !important;
    text-shadow: 0 2px 8px rgba(0,0,0,0.5);
}
.hero-date {
    color: #e2b96f;
    font-size: 0.82rem;
    font-weight: 500;
    letter-spacing: 2px;
    text-transform: uppercase;
    text-shadow: 0 1px 4px rgba(0,0,0,0.5);
}
.hero-question {
    color: rgba(255,255,255,0.88);
    font-size: 1.05rem;
    font-weight: 400;
    margin-top: 6px;
    text-shadow: 0 1px 4px rgba(0,0,0,0.5);
}

/* ── Briefing box ─────────────────────────────────────────────────────── */
.briefing-box {
    background: #f8fafc;
    border-left: 3px solid #e2b96f;
    border-radius: 0 4px 4px 0;
    padding: 20px 26px;
    margin: 16px 0;
    font-size: 0.93rem;
    line-height: 1.82;
    color: #1e293b;
}
.briefing-box h2, .briefing-box h3 { color: #0f3460; margin-top: 14px; }

/* ── Módulos label ────────────────────────────────────────────────────── */
.mod-label {
    font-size: 0.60rem;
    color: #94a3b8;
    letter-spacing: 1.8px;
    font-weight: 600;
    margin: 0 0 8px 0;
}

/* ── Login nav link (top right) ───────────────────────────────────────── */
[data-testid*="stPageLink"] a,
[data-testid*="stPageLink"] p {
    font-weight: 700 !important;
    font-size: 0.80rem !important;
    color: #0f172a !important;
    text-decoration: none !important;
    letter-spacing: 0.6px !important;
    text-transform: uppercase !important;
    margin: 0 !important;
}
[data-testid*="stPageLink"] {
    border-bottom: 2px solid #0f172a;
    padding-bottom: 3px;
    display: inline-block;
    line-height: 1.5;
}
[data-testid*="stPageLink"]:hover,
[data-testid*="stPageLink"]:hover a,
[data-testid*="stPageLink"]:hover p {
    color: #e2b96f !important;
    border-bottom-color: #e2b96f !important;
    background: transparent !important;
}

/* ── Sentiment card ───────────────────────────────────────────────────── */
.sentiment-bullish {
    text-align: center;
    font-size: 1.1rem;
    font-weight: 700;
    color: #27ae60;
    margin: 8px 0 4px;
    letter-spacing: -0.2px;
}
.sentiment-bearish {
    text-align: center;
    font-size: 1.1rem;
    font-weight: 700;
    color: #e74c3c;
    margin: 8px 0 4px;
    letter-spacing: -0.2px;
}
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════
# TICKER TAPE
# ══════════════════════════════════════════════════════════════════════════

TAPE_SYMBOLS = {
    "^IBEX":    "IBEX 35",
    "^GSPC":    "S&P 500",
    "^NDX":     "Nasdaq 100",
    "^DJI":     "Dow Jones",
    "BTC-USD":  "Bitcoin",
    "ETH-USD":  "Ethereum",
    "GC=F":     "Oro",
    "CL=F":     "Petróleo",
    "EURUSD=X": "EUR/USD",
    "^VIX":     "VIX",
}


@st.cache_data(ttl=300)
def get_tape_data() -> list[dict]:
    syms = list(TAPE_SYMBOLS.keys())
    out = []
    try:
        df = yf.download(syms, period="2d", auto_adjust=True, progress=False, threads=True)
        closes = df.get("Close", pd.DataFrame())
        if closes.empty:
            return out
        for sym in syms:
            try:
                col = closes[sym].dropna() if sym in closes.columns else pd.Series(dtype=float)
                if col.empty:
                    continue
                p    = float(col.iloc[-1])
                prev = float(col.iloc[-2]) if len(col) >= 2 else p
                chg  = (p / prev - 1) * 100 if prev else 0
                out.append({"sym": sym, "name": TAPE_SYMBOLS[sym], "price": p, "change": chg})
            except Exception:
                pass
    except Exception:
        pass
    return out


def build_tape_html(data: list[dict]) -> str:
    if not data:
        return ""
    items = ""
    for d in data:
        cls   = "ti-up" if d["change"] >= 0 else "ti-down"
        arrow = "▲" if d["change"] >= 0 else "▼"
        sign  = "+" if d["change"] >= 0 else ""
        p, sym = d["price"], d["sym"]
        if sym == "EURUSD=X":
            ps = f"{p:.4f}"
        elif p > 10000:
            ps = f"{p:,.0f}"
        elif p > 100:
            ps = f"{p:,.2f}"
        else:
            ps = f"{p:.4f}"
        items += (
            f'<span class="ti">'
            f'<span class="ti-name">{d["name"]}</span>'
            f'<span class="ti-price">{ps}</span>'
            f'<span class="{cls}">{arrow} {sign}{d["change"]:.2f}%</span>'
            f'</span>'
            f'<span class="ti-sep"> │ </span>'
        )
    return (
        f'<div class="ticker-outer">'
        f'<div class="ticker-inner">{items * 2}</div>'
        f'</div>'
    )


tape_data = get_tape_data()
tape_html = build_tape_html(tape_data)
if tape_html:
    st.markdown(tape_html, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════
# HERO BANNER — Wall Street photo + título
# ══════════════════════════════════════════════════════════════════════════

DIAS_ES  = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
MESES_ES = ["enero", "febrero", "marzo", "abril", "mayo", "junio",
            "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
today    = date.today()
fecha_str = f"{DIAS_ES[today.weekday()]}, {today.day} de {MESES_ES[today.month - 1]} de {today.year}"

# Cargar imagen Wall Street como base64
_img_path = Path("imagenes/4697877.jpg")
if _img_path.exists():
    _img_b64 = base64.b64encode(_img_path.read_bytes()).decode()
    _img_src  = f"data:image/jpeg;base64,{_img_b64}"
else:
    _img_src  = ""

if _img_src:
    st.markdown(f"""
    <div class="hero-banner">
      <div class="hero-bg" style="background-image: url('{_img_src}');"></div>
      <div class="hero-content">
        <div class="hero-date">{fecha_str}</div>
        <h1 class="hero-title">Mercado Insight</h1>
        <div class="hero-question">¿Qué ha pasado hoy en los mercados?</div>
      </div>
    </div>
    """, unsafe_allow_html=True)
else:
    st.markdown(f'<h1 style="text-align:center; font-size:2rem; font-weight:800; color:#0f172a;">Mercado Insight</h1>', unsafe_allow_html=True)
    st.markdown(f'<p style="text-align:center; color:#94a3b8; font-size:0.82rem;">{fecha_str}</p>', unsafe_allow_html=True)
    st.markdown('<p style="text-align:center; font-size:1.2rem; font-weight:700; color:#0f172a;">¿Qué ha pasado hoy en los mercados?</p>', unsafe_allow_html=True)

st.markdown("")

# ══════════════════════════════════════════════════════════════════════════
# MÉTRICAS RÁPIDAS — desde tape data (sin llamada extra)
# ══════════════════════════════════════════════════════════════════════════

if tape_data:
    tape_dict = {d["sym"]: d for d in tape_data}
    WATCH = [("^GSPC","S&P 500"), ("^IBEX","IBEX 35"), ("^NDX","Nasdaq 100"),
             ("^VIX","VIX"), ("GC=F","Oro"), ("CL=F","Petróleo")]
    available = [(s, n) for s, n in WATCH if s in tape_dict]
    if available:
        cols_m = st.columns(len(available))
        for i, (sym, label) in enumerate(available):
            d = tape_dict[sym]
            delta_color = "inverse" if sym == "^VIX" else "normal"
            cols_m[i].metric(
                label,
                f"{d['price']:,.2f}" if d["price"] > 1 else f"{d['price']:.4f}",
                delta=f"{d['change']:+.2f}%",
                delta_color=delta_color,
            )
        st.markdown("")

# ══════════════════════════════════════════════════════════════════════════
# DAILY BRIEFING
# ══════════════════════════════════════════════════════════════════════════

today_str  = today.isoformat()
_bc        = st.session_state.get("briefing_cache", {})

# Si no hay briefing en session_state, intentar cargarlo desde SQLite
if _bc.get("date") != today_str:
    _saved = get_briefing(today_str)
    if _saved:
        _bc = {"date": today_str, "report_text": _saved, "macro": {}}
        st.session_state["briefing_cache"] = _bc

_has_brief = _bc.get("date") == today_str and "report_text" in _bc

BRIEFING_TICKERS = ["NVDA", "AAPL", "MSFT", "SAN.MC", "ASML"]

BRIEFING_CONTEXT = (
    "TIPO DE INFORME: Briefing diario de mercados — equivalente al Morning Note de un banco de inversión.\n"
    "El analista necesita en 2 minutos: ¿qué ha pasado hoy en los mercados globales? "
    "¿cuáles son los drivers macro que mueven los mercados? ¿qué sectores lideran o flaquean y por qué? "
    "¿qué tesis concretas se derivan para la cartera del inversor?\n"
    "\n"
    "VALORES ANALIZADOS — son líderes de sus respectivos temas de inversión:\n"
    "- NVDA (NVIDIA): líder del superciclo de IA generativa y chips de alto rendimiento\n"
    "- AAPL (Apple): bellwether del consumo tecnológico global y ecosistema premium\n"
    "- MSFT (Microsoft): plataforma cloud enterprise + integración OpenAI/Copilot\n"
    "- SAN.MC (Santander): banco europeo/IBEX 35, proxy del sector financiero europeo y emergentes\n"
    "- ASML (ASML Holding): monopolio de litografía EUV, cuello de botella de la cadena de semiconductores global\n"
    "\n"
    "El resumen ejecutivo debe ser el más impactante y accionable posible — "
    "que un inversor pueda leerlo en 30 segundos y saber exactamente cómo posicionarse hoy."
)

st.caption("Genera un briefing completo del estado global del mercado en un clic — macro, sectores e ideas tácticas.")

_, col_btn, col_ref, _ = st.columns([1, 3, 1, 1])
with col_btn:
    generar = st.button(
        "▶  Generar Briefing del Día",
        type="primary",
        use_container_width=True,
        disabled=_has_brief,
    )
with col_ref:
    actualizar = st.button(
        "🔄 Actualizar",
        use_container_width=True,
        disabled=not _has_brief,
        help="Regenerar el briefing con datos actualizados",
    )

if generar or actualizar:
    # Recopilar datos primero (con status box)
    with st.status("Preparando briefing...", expanded=True) as s:
        st.write("Recopilando datos macroeconómicos...")
        macro   = get_macro_data()
        st.write("Analizando sectores...")
        sectors = get_sector_data()
        st.write("Analizando valores (NVDA, AAPL, MSFT, Santander, ASML)...")
        stocks  = get_stocks_data(BRIEFING_TICKERS)
        s.update(label="Generando con IA...", state="running", expanded=False)

    # Streaming del briefing en tiempo real
    st.markdown("**Generando análisis...**")
    report = st.write_stream(stream_report(macro, sectors, stocks, BRIEFING_CONTEXT))

    # Detectar si es un error
    if "__ERROR__:" in report:
        code = re.search(r"__ERROR__:(\w+)", report)
        code = code.group(1) if code else "UNKNOWN"
        st.error(f"Error al generar el briefing: {code}")
        st.stop()

    # Guardar en SQLite (persiste entre sesiones) y en session_state
    save_briefing(today_str, report)
    st.session_state["briefing_cache"] = {
        "date": today_str, "report_text": report, "macro": macro,
    }
    st.rerun()

# ── Mostrar briefing desde caché ──────────────────────────────────────────
if _has_brief:
    report_text = _bc["report_text"]

    if "__ERROR__:" in report_text:
        code = re.search(r"__ERROR__:(\w+)", report_text)
        code = code.group(1) if code else "UNKNOWN"
        msgs = {
            "NO_KEY":      "No hay API key de Groq configurada en `.env`.",
            "PLACEHOLDER": "La API key en `.env` es el valor de ejemplo (empieza por gsk_).",
            "AUTH":        "API key de Groq inválida. Revisa tu clave.",
            "RATE_LIMIT":  "Límite de peticiones alcanzado. Espera unos minutos.",
        }
        st.warning(f"⚠️ {msgs.get(code, 'Error inesperado.')}")
        st.info(
            "Configura tu API key de Groq en `.env`: `GROQ_API_KEY=gsk_...`  \n"
            "Obtén tu clave gratuita en [console.groq.com/keys](https://console.groq.com/keys)"
        )
    else:
        # ── Resumen ejecutivo ──────────────────────────────────────────────
        exec_match = re.search(r"(## Resumen Ejecutivo.*?)(?=## 1\.)", report_text, re.DOTALL)
        if exec_match:
            st.markdown(
                f'<div class="briefing-box">\n\n{exec_match.group(1)}\n\n</div>',
                unsafe_allow_html=True,
            )
        else:
            # Si no hay secciones, mostrar todo
            st.markdown(f'<div class="briefing-box">\n\n{report_text[:2000]}\n\n</div>',
                        unsafe_allow_html=True)

        # ── VIX y sentimiento de mercado ───────────────────────────────────
        macro_c  = _bc.get("macro", {})
        vix      = (macro_c.get("volatilidad", {}).get("^VIX") or {}).get("precio")
        sp500_1m = ((macro_c.get("indices", {}).get("^GSPC") or {})
                    .get("retornos", {}) or {}).get("1m")

        # Fallback: usar datos del ticker tape cuando el briefing viene de SQLite
        if vix is None and tape_data:
            _td = {d["sym"]: d for d in tape_data}
            if "^VIX" in _td:
                vix = _td["^VIX"]["price"]
            if "^GSPC" in _td and sp500_1m is None:
                sp500_1m = _td["^GSPC"]["change"]  # cambio diario como proxy

        if vix is not None:
            if vix > 25 or (sp500_1m is not None and sp500_1m < -3):
                sentiment = "bearish"
            elif vix < 18 and (sp500_1m is None or sp500_1m > 0.5):
                sentiment = "bullish"
            else:
                sentiment = "neutral"
        else:
            sentiment = "neutral"

        # ── Toro / Oso ─────────────────────────────────────────────────────
        img_bull = Path("imagenes/toro alcista.png")
        img_bear = Path("imagenes/oso bajista.jpg")

        if sentiment == "bullish" and img_bull.exists():
            _, col_anim, _ = st.columns([1, 2, 1])
            with col_anim:
                st.image(str(img_bull), use_container_width=True)
                st.markdown(
                    '<div class="sentiment-bullish">🐂 Mercado ALCISTA — El toro domina Wall Street</div>',
                    unsafe_allow_html=True,
                )
        elif sentiment == "bearish" and img_bear.exists():
            _, col_anim, _ = st.columns([1, 2, 1])
            with col_anim:
                st.image(str(img_bear), use_container_width=True)
                st.markdown(
                    '<div class="sentiment-bearish">🐻 Mercado BAJISTA — El oso toma posiciones</div>',
                    unsafe_allow_html=True,
                )

        # ── Informe completo en expander ───────────────────────────────────
        with st.expander("📄 Ver informe completo del día", expanded=False):
            st.markdown(report_text)

        # ── Indicador de frescura ──────────────────────────────────────────
        _meta = get_briefing_with_meta(today_str)
        if _meta and _meta.get("creado"):
            _ts = _meta["creado"][:16].replace("T", " ")
            st.markdown(
                f'<div class="briefing-meta">'
                f'<span class="bm-dot"></span>'
                f'Generado el {_ts} · Llama 3.3 70B (Groq)'
                f'</div>',
                unsafe_allow_html=True,
            )

        st.markdown("")
        _, col_pdf, col_inf, _ = st.columns([1, 1, 2, 1])
        with col_pdf:
            try:
                pdf_bytes = report_to_pdf(report_text, tape_data=tape_data)
                filename  = f"briefing_mercadoinsight_{today_str}.pdf"
                st.download_button(
                    label="⬇️ Descargar PDF",
                    data=pdf_bytes,
                    file_name=filename,
                    mime="application/pdf",
                    use_container_width=True,
                )
            except Exception as e:
                st.button("⬇️ PDF no disponible", disabled=True,
                          use_container_width=True, help=str(e))
        with col_inf:
            if st.button(
                "📋 Generar informe personalizado →",
                use_container_width=True,
            ):
                st.switch_page("pages/0_Informes.py")

# ══════════════════════════════════════════════════════════════════════════
# ALERTAS DE CARTERA — movimientos diarios > 3 %
# ══════════════════════════════════════════════════════════════════════════

@st.cache_data(ttl=300, show_spinner=False)
def _portfolio_daily_changes(tickers: tuple) -> dict:
    """Cambio % diario para cada ticker del portfolio."""
    result = {}
    for t in tickers:
        try:
            fi   = yf.Ticker(t).fast_info
            prev = getattr(fi, "previous_close", None)
            last = getattr(fi, "last_price", None)
            if prev and last and prev > 0:
                result[t] = (last / prev - 1) * 100
        except Exception:
            pass
    return result

_portfolio = get_portfolio(_user_id) if _user_id else []
if _portfolio:
    _port_tickers = tuple({p["ticker"] for p in _portfolio})
    _tape_dict    = {d["sym"]: d["change"] for d in tape_data} if tape_data else {}
    # Prefer tape_data (already loaded) for major indices; yf for individual stocks
    _missing = tuple(t for t in _port_tickers if t not in _tape_dict)
    _yf_chgs = _portfolio_daily_changes(_missing) if _missing else {}
    _all_chgs = {**_tape_dict, **_yf_chgs}

    _alertas_port = [
        (p["ticker"], p["nombre"], _all_chgs[p["ticker"]])
        for p in _portfolio
        if abs(_all_chgs.get(p["ticker"], 0)) >= 3
    ]
    if _alertas_port:
        st.markdown("### ⚡ Alertas de tu cartera")
        for tick, nombre, chg in _alertas_port:
            color  = "#d4edda" if chg > 0 else "#f8d7da"
            border = "#27ae60" if chg > 0 else "#e74c3c"
            emoji  = "🟢" if chg > 0 else "🔴"
            st.markdown(
                f'<div style="background:{color}; border-left:4px solid {border}; '
                f'padding:8px 14px; border-radius:3px; margin-bottom:6px; font-size:0.87rem;">'
                f'{emoji} <strong>{tick}</strong> ({nombre}) — {chg:+.2f}% hoy</div>',
                unsafe_allow_html=True,
            )
        st.markdown("")

# ══════════════════════════════════════════════════════════════════════════
# MÓDULOS — QUICK ACCESS GRID (solo usuarios autenticados)
# ══════════════════════════════════════════════════════════════════════════

st.markdown("---")

if _user:
    # ── Dashboard personal: resumen de cartera ────────────────────────────
    if _portfolio:
        _port_tickers_list = list({p["ticker"] for p in _portfolio})
        with st.spinner(""):
            _port_prices = get_current_prices(_port_tickers_list)
        _total_coste  = sum(p["acciones"] * p["precio_compra"] for p in _portfolio)
        _total_actual = sum(
            p["acciones"] * (_port_prices.get(p["ticker"]) or p["precio_compra"])
            for p in _portfolio
        )
        _rentab_port = (_total_actual / _total_coste - 1) * 100 if _total_coste > 0 else 0
        _ganancias   = _total_actual - _total_coste
        _n_reports   = len(get_recent_reports(_user_id, n=999))

        _sign        = "▲" if _rentab_port >= 0 else "▼"
        _g_cls       = "dm-green" if _ganancias >= 0 else "dm-red"
        _r_cls       = "dm-green" if _rentab_port >= 0 else "dm-red"

        st.markdown(f"""
<div class="dash-card">
  <div class="dash-card-header">TU CARTERA HOY</div>
  <div class="dash-metrics">
    <div>
      <div class="dm-label">Valor cartera</div>
      <div class="dm-value">{_total_actual:,.2f} €</div>
      <div class="dm-delta {_g_cls}">{_ganancias:+,.2f} € vs. compra</div>
    </div>
    <div>
      <div class="dm-label">Rentabilidad total</div>
      <div class="dm-value">{_rentab_port:+.2f}%</div>
      <div class="dm-delta {_r_cls}">{_sign} acumulado</div>
    </div>
    <div>
      <div class="dm-label">Posiciones</div>
      <div class="dm-value">{len(_portfolio)}</div>
      <div class="dm-delta dm-muted">en cartera</div>
    </div>
    <div>
      <div class="dm-label">Informes generados</div>
      <div class="dm-value">{_n_reports}</div>
      <div class="dm-delta dm-muted">análisis con IA</div>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

    # ── Onboarding: solo si cartera vacía y sin historial de chat ─────────
    elif not st.session_state.get("_onboarding_dismissed"):
        _n_chats = len(get_chat_sessions(_user_id))
        if _n_chats == 0:
            st.markdown("""
<div class="onboarding-banner">
  <div style="font-size:0.95rem; font-weight:700; color:#0f3460; margin-bottom:4px;">
    Bienvenido a Mercado Insight
  </div>
  <div style="font-size:0.80rem; color:#64748b; margin-bottom:6px;">
    Tres pasos para empezar:
  </div>
  <div class="onboarding-steps">
    <div class="onboarding-step">
      <div class="step-num">1</div>
      <div>
        <div class="step-title">Mi Cartera</div>
        <div class="step-desc">Añade tus primeras posiciones para hacer seguimiento</div>
      </div>
    </div>
    <div class="onboarding-step">
      <div class="step-num">2</div>
      <div>
        <div class="step-title">Generador de Informes</div>
        <div class="step-desc">Análisis top-down de cualquier empresa con IA</div>
      </div>
    </div>
    <div class="onboarding-step">
      <div class="step-num">3</div>
      <div>
        <div class="step-title">Agente IA</div>
        <div class="step-desc">Chat financiero con contexto de tu cartera</div>
      </div>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)
            _col_dis, _ = st.columns([1, 5])
            if _col_dis.button("Entendido ✓", key="dismiss_onboarding"):
                st.session_state["_onboarding_dismissed"] = True
                st.rerun()

    st.markdown('<div class="mod-label">MÓDULOS</div>', unsafe_allow_html=True)

    MODULES = [
        ("📋", "Generador de Informes",   "Analiza valores, sectores o eventos con IA",   "pages/0_Informes.py"),
        ("📊", "Pantalla de Mercado",     "Precios en tiempo real y análisis técnico",     "pages/1_Mercados.py"),
        ("💼", "Universo de Cobertura",   "Gestiona y sigue tu cartera de valores",        "pages/2_Mi_Cartera.py"),
        ("📐", "Modelos de Valoración",   "DCF, Graham, Buffett Scorecard, Screener",      "pages/3_Value_Investing.py"),
        ("🤖", "Asistente Research",      "Chat financiero con memoria persistente",       "pages/4_Agente_IA.py"),
        ("📰", "Noticias",                "RSS financiero y alertas de tu cartera",        "pages/5_Noticias.py"),
        ("⚖️", "Análisis Comparables",    "Compara valores por múltiplos y técnico",       "pages/6_Comparador.py"),
        ("📈", "Simulaciones",            "Interés compuesto y Monte Carlo",               "pages/7_Simulaciones.py"),
        ("🌐", "Comunidad",               "Comparte tesis y perspectivas con otros usuarios", "pages/10_Comunidad.py"),
        ("👤", "Mi Perfil",               "Estadísticas, cambio de contraseña y datos de cuenta", "pages/12_Perfil.py"),
    ]
    if _user.get("is_admin"):
        MODULES.append(("⚡", "Panel de Admin", "Estadísticas, usuarios y moderación", "pages/11_Admin.py"))

    cols = st.columns(4)
    for i, (icon, title, desc, path) in enumerate(MODULES):
        with cols[i % 4]:
            if st.button(f"{icon}  {title}", use_container_width=True, key=f"mod_{i}"):
                st.switch_page(path)
            st.caption(desc)
            if i == 3:
                st.markdown("")  # gap between rows

    # ── Pregunta rápida al Agente IA ──────────────────────────────────────
    st.markdown("---")
    st.markdown(
        '<div class="mod-label">PREGUNTA AL AGENTE IA</div>',
        unsafe_allow_html=True,
    )
    _quick_q = st.text_input(
        "pregunta_rapida",
        placeholder="Ej: ¿Está cara Apple ahora mismo? · ¿Qué ETF europeo me recomiendas? · Analiza el sector bancario…",
        label_visibility="collapsed",
        key="home_quick_question",
    )
    _, _qa_col, _ = st.columns([3, 2, 3])
    with _qa_col:
        if st.button("Preguntar al Agente IA →", use_container_width=True, disabled=not _quick_q.strip()):
            st.session_state["agent_prefill"] = _quick_q.strip()
            st.switch_page("pages/4_Agente_IA.py")

else:
    # CTA para usuarios no autenticados
    st.markdown(
        '<div style="text-align:center; padding:32px 20px;">'
        '<div style="font-size:1.5rem; margin-bottom:8px;">🔒</div>'
        '<div style="font-size:1.05rem; font-weight:700; color:#0f172a; margin-bottom:6px;">'
        'Accede a todos los módulos</div>'
        '<div style="font-size:0.88rem; color:#64748b; margin-bottom:20px;">'
        'Inicia sesión para usar el generador de informes, cartera, asistente IA, '
        'modelos de valoración, comparador y más.</div>'
        '</div>',
        unsafe_allow_html=True,
    )
    _, _col_cta, _ = st.columns([2, 2, 2])
    with _col_cta:
        if st.button("🔑 Iniciar sesión / Registrarse", type="primary", use_container_width=True, key="cta_login"):
            st.switch_page("pages/9_Login.py")

st.markdown(
    "<div style='text-align:center; margin-top:24px; font-size:0.72rem; color:#cbd5e1;'>"
    "Mercado Insight · Herramienta educativa · No es asesoramiento financiero regulado."
    "</div>",
    unsafe_allow_html=True,
)
