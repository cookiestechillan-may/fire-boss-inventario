import os
import hmac
import hashlib
import binascii
import streamlit as st
from database import get_connection
from datetime import datetime

ITERATIONS = 200_000

def normalizar_usuario(usuario: str) -> str:
    return usuario.strip().upper()

def hash_password(password: str, salt_hex: str | None = None) -> str:
    if salt_hex is None:
        salt = os.urandom(16)
    else:
        salt = bytes.fromhex(salt_hex)

    dk = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        ITERATIONS
    )
    return f"{salt.hex()}${binascii.hexlify(dk).decode()}"

def verify_password(password: str, stored_value: str) -> bool:
    try:
        salt_hex, stored_hash = stored_value.split("$", 1)
        new_value = hash_password(password, salt_hex)
        _, new_hash = new_value.split("$", 1)
        return hmac.compare_digest(new_hash, stored_hash)
    except Exception:
        return False

def login_user(usuario: str, password: str) -> bool:
    usuario_limpio = normalizar_usuario(usuario)

    conn = get_connection()
    user = conn.execute("""
        SELECT id, nombre, usuario, password_hash, rol, activo
        FROM usuarios
        WHERE usuario = ?
    """, (usuario_limpio,)).fetchone()
    conn.close()

    if not user:
        return False

    if user["activo"] != 1:
        return False

    if not verify_password(password, user["password_hash"]):
        return False

    st.session_state.authenticated = True
    st.session_state.user_id = user["id"]
    st.session_state.user_name = user["nombre"]
    st.session_state.username = user["usuario"]
    st.session_state.user_role = user["rol"]
    return True

def logout_user():
    keys = [
        "authenticated",
        "user_id",
        "user_name",
        "username",
        "user_role"
    ]
    for key in keys:
        if key in st.session_state:
            del st.session_state[key]
    st.rerun()

def is_authenticated() -> bool:
    return st.session_state.get("authenticated", False)

def is_admin() -> bool:
    return st.session_state.get("user_role", "").upper() == "ADMIN"

def require_login():
    if not is_authenticated():
        try:
            st.switch_page("app.py")
        except Exception:
            st.error("Debes iniciar sesión para acceder.")
            st.stop()

def render_sidebar_user():
    if not is_authenticated():
        return

    rol = st.session_state.get("user_role", "")
    badge_color = "#22d3ee" if rol == "ADMIN" else "#a855f7"
    badge_bg = "rgba(34,211,238,0.10)" if rol == "ADMIN" else "rgba(168,85,247,0.10)"
    badge_border = "rgba(34,211,238,0.30)" if rol == "ADMIN" else "rgba(168,85,247,0.30)"

    st.sidebar.markdown(f"""
    <style>
    @keyframes pulse-border {{
        0%   {{ box-shadow: 0 0 0px rgba(34,211,238,0); }}
        50%  {{ box-shadow: 0 0 14px rgba(34,211,238,0.18); }}
        100% {{ box-shadow: 0 0 0px rgba(34,211,238,0); }}
    }}
    @keyframes blink {{
        0%, 100% {{ opacity: 1; }}
        50%       {{ opacity: 0.2; }}
    }}

    /* ── LOGO ── */
    .sidebar-logo {{
        display: flex;
        align-items: center;
        gap: 0.75rem;
        padding: 1.1rem 0.9rem 1rem 0.9rem;
        margin-bottom: 0.5rem;
        border-bottom: 1px solid rgba(255,255,255,0.07);
    }}

    .logo-icon {{
        font-size: 2.4rem;
        line-height: 1;
        filter: drop-shadow(0 0 10px rgba(251,146,60,0.5));
    }}

    .logo-text {{
        display: flex;
        flex-direction: column;
    }}

    .logo-name {{
        font-size: 1.35rem;
        font-weight: 900;
        color: #f8fafc;
        letter-spacing: 0.04em;
        line-height: 1.1;
        background: linear-gradient(90deg, #f8fafc 0%, #fb923c 80%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }}

    .logo-sub {{
        font-size: 0.72rem;
        color: #475569;
        letter-spacing: 0.08em;
        margin-top: 0.1rem;
    }}

    .logo-date {{
        font-size: 0.68rem;
        color: #334155;
        font-family: monospace;
        margin-top: 0.15rem;
    }}

    /* ── USER CARD ── */
    .sidebar-divider {{
        height: 1px;
        background: rgba(255,255,255,0.06);
        margin: 0.6rem 0 0.9rem 0;
    }}

    .user-card {{
        padding: 1rem 0.9rem 0.5rem 0.9rem;
        margin-bottom: 0.6rem;
        border-radius: 18px;
        background:
            radial-gradient(circle at top right, rgba(34,211,238,0.10), transparent 55%),
            linear-gradient(135deg, rgba(15,23,42,0.95) 0%, rgba(9,17,31,0.95) 100%);
        border: 1px solid rgba(255,255,255,0.09);
        animation: pulse-border 4s ease-in-out infinite;
    }}

    .user-eyebrow {{
        font-size: 0.68rem;
        letter-spacing: 0.12em;
        color: #475569;
        margin-bottom: 0.5rem;
        display: flex;
        align-items: center;
        gap: 0.4rem;
    }}

    .user-dot {{
        width: 6px;
        height: 6px;
        border-radius: 50%;
        background: #22d3ee;
        display: inline-block;
        box-shadow: 0 0 6px #22d3ee;
        animation: blink 1.6s ease-in-out infinite;
    }}

    .user-name {{
        font-size: 1.05rem;
        font-weight: 800;
        color: #f8fafc;
        margin-bottom: 0.2rem;
        letter-spacing: 0.01em;
    }}

    .user-meta {{
        font-size: 0.8rem;
        color: #94a3b8;
        font-family: monospace;
        letter-spacing: 0.03em;
        margin-bottom: 0.1rem;
    }}

    .user-badge {{
        display: inline-block;
        margin-top: 0.45rem;
        margin-bottom: 0.75rem;
        padding: 0.18rem 0.6rem;
        border-radius: 999px;
        font-size: 0.7rem;
        font-weight: 700;
        letter-spacing: 0.10em;
        color: {badge_color};
        background: {badge_bg};
        border: 1px solid {badge_border};
    }}

    /* ── BOTÓN CERRAR SESIÓN ── */
    div[data-testid="stSidebar"] .stButton > button {{
        width: 100%;
        background: linear-gradient(135deg, rgba(239,68,68,0.12) 0%, rgba(220,38,38,0.08) 100%);
        border: 1px solid rgba(239,68,68,0.28);
        color: #fca5a5;
        border-radius: 12px;
        font-size: 0.82rem;
        font-weight: 700;
        letter-spacing: 0.07em;
        padding: 0.5rem 0;
        transition: all 0.25s ease;
        font-family: monospace;
        margin-top: 0.1rem;
    }}

    div[data-testid="stSidebar"] .stButton > button:hover {{
        background: linear-gradient(135deg, rgba(239,68,68,0.26) 0%, rgba(220,38,38,0.18) 100%);
        border-color: rgba(239,68,68,0.60);
        color: #ffffff;
        box-shadow: 0 0 18px rgba(239,68,68,0.22);
        transform: translateY(-1px);
    }}
    </style>

    <!-- LOGO ARRIBA -->
    <div class="sidebar-logo">
        <div class="logo-icon">🔥</div>
        <div class="logo-text">
            <div class="logo-name">FIRE BOSS</div>
            <div class="logo-sub">ARTÍCULOS BOMBERILES</div>
            <div class="logo-date">{datetime.now().strftime("%d · %m · %Y")}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # — navegación de Streamlit va aquí automáticamente —

    st.sidebar.markdown(f"""
    <div class="sidebar-divider"></div>
    <div class="user-card">
        <div class="user-eyebrow">
            <span class="user-dot"></span> SESIÓN ACTIVA
        </div>
        <div style="display:flex; align-items:center; gap:0.75rem; margin-bottom:0.25rem;">
            <svg width="42" height="42" viewBox="0 0 42 42" fill="none" xmlns="http://www.w3.org/2000/svg">
                <defs>
                    <radialGradient id="avatarBg" cx="50%" cy="50%" r="50%">
                        <stop offset="0%" stop-color="rgba(34,211,238,0.22)"/>
                        <stop offset="100%" stop-color="rgba(15,23,42,0.95)"/>
                    </radialGradient>
                    <linearGradient id="avatarFigure" x1="0%" y1="0%" x2="100%" y2="100%">
                        <stop offset="0%" stop-color="#22d3ee"/>
                        <stop offset="100%" stop-color="#fb923c"/>
                    </linearGradient>
                    <filter id="glow">
                        <feGaussianBlur stdDeviation="1.5" result="blur"/>
                        <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
                    </filter>
                </defs>
                <!-- Fondo circular -->
                <circle cx="21" cy="21" r="20" fill="url(#avatarBg)" stroke="rgba(34,211,238,0.35)" stroke-width="1.2"/>
                <!-- Cabeza -->
                <circle cx="21" cy="16" r="6" fill="url(#avatarFigure)" filter="url(#glow)"/>
                <!-- Cuerpo -->
                <path d="M8 36 Q8 27 21 27 Q34 27 34 36" fill="url(#avatarFigure)" filter="url(#glow)"/>
                <!-- Brillo superior -->
                <circle cx="21" cy="21" r="20" fill="none" stroke="rgba(251,146,60,0.15)" stroke-width="6" stroke-dasharray="30 100" stroke-dashoffset="-10"/>
            </svg>
            <div>
                <div class="user-name">{st.session_state.get("user_name", "")}</div>
                <div class="user-meta">@ {st.session_state.get("username", "")}</div>
            </div>
        </div>
        <div class="user-badge">⚡ {rol}</div>
    </div>
    """, unsafe_allow_html=True)

    if st.sidebar.button("⏻  CERRAR SESIÓN", use_container_width=True):
        logout_user()