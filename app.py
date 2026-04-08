import streamlit as st
from init_db import init_db
from database import get_connection
from datetime import datetime
from auth import login_user, is_authenticated, render_sidebar_user

#  PRIMERO crear/verificar la base
init_db()

#  DESPUÉS configurar la app
st.set_page_config(
    page_title="Fire Boss Inventario",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get Help": None,
        "Report a bug": None,
        "About": "Sistema de Inventario y Ventas para Fire Boss"
    }
)

def obtener_resumen():
    conn = get_connection()

    productos = conn.execute("""
        SELECT COUNT(*) AS total
        FROM productos
        WHERE activo = 1
    """).fetchone()["total"]

    clientes = conn.execute("""
        SELECT COUNT(*) AS total
        FROM clientes
    """).fetchone()["total"]

    ventas = conn.execute("""
        SELECT COALESCE(SUM(total), 0) AS total_ventas
        FROM ventas
    """).fetchone()["total_ventas"]

    por_cobrar = conn.execute("""
        SELECT COALESCE(SUM(saldo), 0) AS total_saldo
        FROM ventas
    """).fetchone()["total_saldo"]

    conn.close()
    return productos, clientes, ventas, por_cobrar

def formato_clp(valor):
    return f"${valor:,.0f}".replace(",", ".")

productos, clientes, ventas, por_cobrar = obtener_resumen()

# ---------- ESTILOS LOGIN ----------
if not is_authenticated():
    st.markdown("""
    <style>
    .stApp {
        background:
            radial-gradient(circle at top left, rgba(59,130,246,0.14), transparent 25%),
            radial-gradient(circle at top right, rgba(168,85,247,0.10), transparent 22%),
            linear-gradient(180deg, #070b14 0%, #0b1120 45%, #0e1526 100%);
    }

    section[data-testid="stSidebar"] {
        display: none !important;
    }

    [data-testid="collapsedControl"] {
        display: none !important;
    }

    header[data-testid="stHeader"] {
        display: none !important;
    }

    [data-testid="stToolbar"] {
        display: none !important;
    }

    .main > div {
        padding-top: 0 !important;
    }

    .block-container {
        padding-top: 0 !important;
        padding-bottom: 0 !important;
    }

    .login-wrapper {
        display: flex;
        justify-content: center;
        margin-top: 8vh;
    }

    .login-card {
        width: 100%;
        max-width: 520px;
        padding: 2rem;
        border-radius: 24px;
        background:
            radial-gradient(circle at top right, rgba(34,211,238,0.16), transparent 22%),
            radial-gradient(circle at bottom left, rgba(168,85,247,0.12), transparent 28%),
            linear-gradient(135deg, rgba(8,15,28,0.96) 0%, rgba(15,23,42,0.96) 55%, rgba(17,24,39,0.96) 100%);
        border: 1px solid rgba(255,255,255,0.08);
        box-shadow: 0 12px 34px rgba(0,0,0,0.28);
        margin-bottom: 2rem;
    }

    .login-eyebrow {
        font-size: 0.82rem;
        color: #94a3b8;
        letter-spacing: 0.08em;
        margin-bottom: 0.8rem;
    }

    .login-title {
        font-size: 2.2rem;
        font-weight: 800;
        margin-bottom: 0.45rem;
        background: linear-gradient(90deg, #ffffff 0%, #c4b5fd 45%, #67e8f9 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .login-subtitle {
        color: #dbe4f0;
        margin-bottom: 1.2rem;
    }
    </style>
    """, unsafe_allow_html=True)
else:
    st.markdown("""
    <style>
    .stApp {
        background:
            radial-gradient(circle at top left, rgba(59,130,246,0.14), transparent 25%),
            radial-gradient(circle at top right, rgba(168,85,247,0.10), transparent 22%),
            linear-gradient(180deg, #070b14 0%, #0b1120 45%, #0e1526 100%);
    }

    section[data-testid="stSidebar"] {
        width: 300px !important;
        min-width: 300px !important;
        border-right: 1px solid rgba(255,255,255,0.06);
        background:
            radial-gradient(circle at top left, rgba(59,130,246,0.20), transparent 30%),
            radial-gradient(circle at bottom left, rgba(34,211,238,0.12), transparent 25%),
            linear-gradient(180deg, #09111f 0%, #0d1424 45%, #101827 100%);
        box-shadow: inset -1px 0 0 rgba(255,255,255,0.04);
    }

    section[data-testid="stSidebar"] > div {
        padding-top: 1rem;
    }

    button[kind="header"] {
        background: transparent !important;
    }

    .main > div {
        padding-top: 2rem;
    }

    @keyframes fadeUp {
        from {
            opacity: 0;
            transform: translateY(18px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    @keyframes pulseGlow {
        0% {
            box-shadow: 0 0 0 rgba(34,211,238,0);
        }
        50% {
            box-shadow: 0 0 38px rgba(34,211,238,0.10);
        }
        100% {
            box-shadow: 0 0 0 rgba(34,211,238,0);
        }
    }

    /* ── HERO ── */
    .hero-box {
        padding: 1.8rem 2.2rem;
        border-radius: 24px;
        background:
            radial-gradient(circle at top right, rgba(34,211,238,0.16), transparent 40%),
            radial-gradient(circle at bottom left, rgba(251,146,60,0.08), transparent 40%),
            linear-gradient(135deg, rgba(8,15,28,0.97) 0%, rgba(15,23,42,0.97) 100%);
        border: 1px solid rgba(255,255,255,0.08);
        margin-bottom: 1.2rem;
        box-shadow: 0 8px 28px rgba(0,0,0,0.28);
        animation: fadeUp 0.6s ease-out, pulseGlow 5s ease-in-out infinite;
    }

    .hero-eyebrow {
        font-size: 0.68rem;
        letter-spacing: 0.16em;
        color: #22d3ee;
        margin-bottom: 0.45rem;
        font-weight: 600;
        opacity: 0.8;
    }

    .hero-title {
        font-size: 2.3rem;
        font-weight: 900;
        line-height: 1.1;
        margin-bottom: 0;
        letter-spacing: -0.03em;
        background: linear-gradient(90deg, #ffffff 0%, #c4b5fd 50%, #67e8f9 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    /* ── KPI ── */
    .kpi-card {
        padding: 1.3rem 1.4rem;
        border-radius: 20px;
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(255,255,255,0.07);
        box-shadow: 0 4px 20px rgba(0,0,0,0.18);
        transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
        animation: fadeUp 0.65s ease-out;
        cursor: default;
    }

    .kpi-card:hover {
        transform: translateY(-5px);
        border-color: rgba(34,211,238,0.28);
        box-shadow: 0 12px 28px rgba(0,0,0,0.24), 0 0 20px rgba(34,211,238,0.08);
        background: rgba(255,255,255,0.05);
    }

    .kpi-icon {
        font-size: 1.4rem;
        margin-bottom: 0.6rem;
    }

    .kpi-title {
        font-size: 0.68rem;
        letter-spacing: 0.12em;
        color: #64748b;
        margin-bottom: 0.3rem;
        font-weight: 600;
    }

    .kpi-value {
        font-size: 1.9rem;
        font-weight: 800;
        color: #f8fafc;
        line-height: 1;
    }

    /* ── ACCESOS RÁPIDOS ── */
    .section-label {
        font-size: 0.68rem;
        letter-spacing: 0.16em;
        color: #475569;
        margin-top: 1.4rem;
        margin-bottom: 0.7rem;
        font-weight: 600;
    }

    .quick-card {
        padding: 0.95rem 1rem;
        border-radius: 14px;
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(255,255,255,0.07);
        display: flex;
        align-items: center;
        gap: 0.6rem;
        font-weight: 600;
        color: #e2e8f0;
        transition: all 0.2s ease;
        cursor: pointer;
        box-shadow: 0 4px 16px rgba(0,0,0,0.12);
        animation: fadeUp 0.75s ease-out;
        min-height: 62px;
    }

    .quick-card:hover {
        transform: translateY(-3px);
        border-color: rgba(168,85,247,0.35);
        box-shadow: 0 10px 22px rgba(0,0,0,0.18), 0 0 16px rgba(168,85,247,0.08);
        background: rgba(255,255,255,0.05);
    }

    .quick-card a,
    .quick-card p,
    .quick-card span,
    .quick-card div {
        color: #e2e8f0 !important;
        text-decoration: none !important;
    }

    .quick-icon {
        font-size: 1.15rem;
    }

    div[data-testid="stPageLink"] a {
        text-decoration: none !important;
    }

    div[data-testid="stPageLink"] p {
        color: #e2e8f0 !important;
        font-weight: 600 !important;
        margin: 0 !important;
    }
    </style>
    """, unsafe_allow_html=True)

# ---------- LOGIN ----------
if not is_authenticated():
    left, center, right = st.columns([1, 2, 1])

    with center:
        st.markdown("""
        <div class="login-wrapper">
            <div class="login-card">
                <div class="login-eyebrow">ACCESO SEGURO</div>
                <div class="login-title">🔐 Iniciar sesión</div>
                <div class="login-subtitle">Ingresa tus credenciales para acceder al sistema.</div>
        """, unsafe_allow_html=True)

        with st.form("login_form"):
            usuario = st.text_input("Usuario")
            password = st.text_input("Contraseña", type="password")
            entrar = st.form_submit_button("Ingresar", use_container_width=True)

            if entrar:
                if login_user(usuario, password):
                    st.success("Sesión iniciada correctamente.")
                    st.rerun()
                else:
                    st.error("Usuario o contraseña incorrectos.")

        st.info("Usuario inicial: ADMIN | Contraseña inicial: Admin1234")

        st.markdown("""
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.stop()

# ---------- SIDEBAR ----------
render_sidebar_user()

# ---------- DASHBOARD ----------
st.markdown("""
<div class="hero-box">
    <div class="hero-eyebrow">FIRE BOSS · PANEL PRINCIPAL</div>
    <div class="hero-title">Sistema de Inventario</div>
</div>
""", unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-icon">📦</div>
        <div class="kpi-title">PRODUCTOS</div>
        <div class="kpi-value">{productos}</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-icon">👥</div>
        <div class="kpi-title">CLIENTES</div>
        <div class="kpi-value">{clientes}</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-icon">💰</div>
        <div class="kpi-title">VENTAS</div>
        <div class="kpi-value">{formato_clp(ventas)}</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-icon">⏳</div>
        <div class="kpi-title">POR COBRAR</div>
        <div class="kpi-value">{formato_clp(por_cobrar)}</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown('<div class="section-label">ACCESOS RÁPIDOS</div>', unsafe_allow_html=True)

q1, q2, q3, q4, q5 = st.columns(5)

with q1:
    st.page_link(
        "pages/1_Productos.py",
        label="📦 Productos",
        use_container_width=True
    )

with q2:
    st.page_link(
        "pages/2_Ventas.py",
        label="🛒 Ventas",
        use_container_width=True
    )

with q3:
    st.page_link(
        "pages/6_Deudas.py",
        label="💳 Deudas",
        use_container_width=True
    )

with q4:
    st.page_link(
        "pages/7_Abonos.py",
        label="💰 Abonos",
        use_container_width=True
    )

with q5:
    st.page_link(
        "pages/4_Resumen.py",
        label="📊 Resumen",
        use_container_width=True
    )