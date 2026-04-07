import streamlit as st
import pandas as pd
from database import get_connection
from auth import require_login, render_sidebar_user, is_admin, hash_password, normalizar_usuario

require_login()
render_sidebar_user()

st.set_page_config(
    page_title="Usuarios | Fire Boss",
    page_icon="🔥",
    layout="wide"
)

if not is_admin():
    st.error("No tienes permisos para acceder a esta sección.")
    st.stop()

# ===== ESTADO =====
if "pagina_usuarios" not in st.session_state:
    st.session_state.pagina_usuarios = 1

if "usuarios_select" not in st.session_state:
    st.session_state.usuarios_select = "Selecciona un usuario..."

if "reset_usuarios_select" not in st.session_state:
    st.session_state.reset_usuarios_select = False


def pedir_reset_usuarios():
    st.session_state.reset_usuarios_select = True


if st.session_state.reset_usuarios_select:
    st.session_state.usuarios_select = "Selecciona un usuario..."
    st.session_state.reset_usuarios_select = False

# ===== ESTILOS =====
st.markdown("""
<style>
/* ===== FONDO GENERAL ===== */
.stApp {
    background:
        radial-gradient(circle at top left, rgba(59,130,246,0.10), transparent 22%),
        radial-gradient(circle at top right, rgba(168,85,247,0.08), transparent 18%),
        linear-gradient(180deg, #070b14 0%, #0b1120 45%, #0e1526 100%);
}

/* ===== SIDEBAR ===== */
section[data-testid="stSidebar"] {
    width: 320px !important;
    min-width: 320px !important;
    border-right: 1px solid rgba(255,255,255,0.06);
    background:
        radial-gradient(circle at top left, rgba(59,130,246,0.18), transparent 28%),
        radial-gradient(circle at bottom left, rgba(34,211,238,0.10), transparent 25%),
        linear-gradient(180deg, #09111f 0%, #0d1424 50%, #101827 100%);
}

/* ===== ANIMACIONES ===== */
@keyframes fadeUp {
    from {
        opacity: 0;
        transform: translateY(16px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

/* ===== HERO ===== */
.page-hero {
    padding: 1.6rem 1.8rem;
    border-radius: 24px;
    background:
        radial-gradient(circle at top right, rgba(34,211,238,0.16), transparent 22%),
        radial-gradient(circle at bottom left, rgba(168,85,247,0.12), transparent 28%),
        linear-gradient(135deg, rgba(8,15,28,0.96) 0%, rgba(15,23,42,0.96) 55%, rgba(17,24,39,0.96) 100%);
    border: 1px solid rgba(255,255,255,0.08);
    box-shadow: 0 12px 34px rgba(0,0,0,0.24);
    margin-bottom: 1.2rem;
    animation: fadeUp 0.6s ease-out;
}

.page-title {
    font-size: 2.3rem;
    font-weight: 800;
    margin-bottom: 0.3rem;
    background: linear-gradient(90deg, #ffffff 0%, #c4b5fd 45%, #67e8f9 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.page-subtitle {
    color: #dbe4f0;
    opacity: 0.88;
    font-size: 1rem;
}

/* ===== KPIs ===== */
.kpi-box {
    padding: 1rem;
    border-radius: 18px;
    background: rgba(255,255,255,0.028);
    border: 1px solid rgba(255,255,255,0.07);
    min-height: 115px;
    box-shadow: 0 8px 18px rgba(0,0,0,0.12);
    transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;
    margin-bottom: 0.8rem;
}

.kpi-box:hover {
    transform: translateY(-6px);
    border-color: rgba(34,211,238,0.28);
    box-shadow: 0 16px 28px rgba(0,0,0,0.20), 0 0 20px rgba(34,211,238,0.08);
}

.kpi-title {
    font-size: 0.88rem;
    opacity: 0.75;
    margin-bottom: 0.35rem;
    color: #cbd5e1;
}

.kpi-value {
    font-size: 1.8rem;
    font-weight: 800;
    color: #f8fafc;
}

/* ===== BLOQUES DESTACADOS ===== */
.form-highlight,
.list-highlight,
.manage-highlight {
    display: flex;
    align-items: center;
    gap: 14px;
    padding: 1rem 1.2rem;
    border-radius: 18px;
    border: 1px solid rgba(255,255,255,0.07);
    margin-top: 1.5rem;
    margin-bottom: 0.8rem;
}

.form-highlight {
    background:
        radial-gradient(circle at top right, rgba(34,211,238,0.12), transparent 30%),
        radial-gradient(circle at bottom left, rgba(168,85,247,0.10), transparent 30%),
        linear-gradient(135deg, rgba(15,23,42,0.85) 0%, rgba(17,24,39,0.95) 100%);
    box-shadow: 0 10px 28px rgba(0,0,0,0.25);
}

.list-highlight {
    background:
        radial-gradient(circle at top right, rgba(34,211,238,0.08), transparent 28%),
        radial-gradient(circle at bottom left, rgba(168,85,247,0.08), transparent 28%),
        linear-gradient(135deg, rgba(10,18,32,0.82), rgba(15,23,42,0.92));
}

.manage-highlight {
    background:
        radial-gradient(circle at top right, rgba(168,85,247,0.10), transparent 28%),
        radial-gradient(circle at bottom left, rgba(34,211,238,0.08), transparent 28%),
        linear-gradient(135deg, rgba(10,18,32,0.84), rgba(15,23,42,0.94));
}

.form-icon,
.list-icon,
.manage-icon {
    font-size: 1.8rem;
}

.form-title,
.list-title,
.manage-title {
    font-size: 1.3rem;
    font-weight: 800;
    color: #f8fafc;
    margin-bottom: 0.1rem;
}

.form-subtitle,
.list-subtitle,
.manage-subtitle {
    font-size: 0.9rem;
    color: #cbd5e1;
    opacity: 0.82;
}

/* ===== EXPANDER ===== */
div[data-testid="stExpander"] {
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 18px !important;
    background: rgba(255,255,255,0.025) !important;
    overflow: hidden;
    margin-bottom: 1rem;
}

details {
    background: rgba(255,255,255,0.025) !important;
    border-radius: 18px !important;
}

details summary {
    background:
        linear-gradient(135deg, rgba(10,18,32,0.92), rgba(15,23,42,0.96)) !important;
    color: #f8fafc !important;
    border-radius: 18px 18px 0 0 !important;
    padding: 0.95rem 1rem !important;
    font-weight: 800 !important;
    font-size: 1.05rem !important;
    border-bottom: 1px solid rgba(255,255,255,0.06) !important;
}

div[data-testid="stExpanderDetails"] {
    background: transparent !important;
    color: #f8fafc !important;
}

div[data-testid="stExpanderDetails"] * {
    color: inherit;
}

/* ===== INPUTS ===== */
div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div,
div[data-baseweb="textarea"] > div,
[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input {
    background-color: rgba(255,255,255,0.04) !important;
    color: #f8fafc !important;
    border-radius: 12px !important;
}

/* ===== BOTONES ===== */
.stButton > button,
.stForm button {
    border-radius: 12px !important;
    font-weight: 700 !important;
}

/* ===== TABLAS ===== */
[data-testid="stDataFrame"] {
    border-radius: 14px;
    overflow: hidden;
}
</style>
""", unsafe_allow_html=True)

# ===== HERO =====
st.markdown("""
<div class="page-hero">
    <div class="page-title">👤 Usuarios</div>
    <div class="page-subtitle">Administra los usuarios del sistema, asigna roles y controla el acceso.</div>
</div>
""", unsafe_allow_html=True)

conn = get_connection()

# ---------- KPIS ----------
total_usuarios = conn.execute("""
    SELECT COUNT(*) AS total FROM usuarios
""").fetchone()["total"]

usuarios_activos = conn.execute("""
    SELECT COUNT(*) AS total FROM usuarios WHERE activo = 1
""").fetchone()["total"]

usuarios_inactivos = conn.execute("""
    SELECT COUNT(*) AS total FROM usuarios WHERE activo = 0
""").fetchone()["total"]

admins = conn.execute("""
    SELECT COUNT(*) AS total FROM usuarios WHERE rol = 'ADMIN' AND activo = 1
""").fetchone()["total"]

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">TOTAL USUARIOS</div>
        <div class="kpi-value">{total_usuarios}</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">USUARIOS ACTIVOS</div>
        <div class="kpi-value">{usuarios_activos}</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">USUARIOS INACTIVOS</div>
        <div class="kpi-value">{usuarios_inactivos}</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">ADMINISTRADORES</div>
        <div class="kpi-value">{admins}</div>
    </div>
    """, unsafe_allow_html=True)

# ---------- CREAR USUARIO ----------
st.markdown("""
<div class="form-highlight">
    <div class="form-icon">➕</div>
    <div>
        <div class="form-title">Crear usuario</div>
        <div class="form-subtitle">Ingresa los datos del nuevo usuario y asígnale un rol.</div>
    </div>
</div>
""", unsafe_allow_html=True)

with st.expander("➕ Crear usuario", expanded=False):
    with st.form("form_usuario", clear_on_submit=True):
        nombre = st.text_input("Nombre completo")
        usuario = st.text_input("Usuario")
        password = st.text_input("Contraseña", type="password")
        rol = st.selectbox("Rol", ["ADMIN", "VENDEDOR"])
        guardar = st.form_submit_button("Guardar usuario", use_container_width=True)

        if guardar:
            nombre_limpio = nombre.strip().upper()
            usuario_limpio = normalizar_usuario(usuario)

            if not nombre_limpio or not usuario_limpio or not password.strip():
                st.error("Todos los campos son obligatorios.")
            else:
                existe = conn.execute("""
                    SELECT id FROM usuarios
                    WHERE usuario = ?
                """, (usuario_limpio,)).fetchone()

                if existe:
                    st.warning("Ese usuario ya existe.")
                else:
                    conn.execute("""
                        INSERT INTO usuarios (nombre, usuario, password_hash, rol, activo)
                        VALUES (?, ?, ?, ?, 1)
                    """, (
                        nombre_limpio,
                        usuario_limpio,
                        hash_password(password),
                        rol
                    ))
                    conn.commit()
                    st.success("Usuario creado correctamente.")
                    st.rerun()

# ---------- LISTA DE USUARIOS ----------
st.markdown("""
<div class="list-highlight">
    <div class="list-icon">📄</div>
    <div>
        <div class="list-title">Lista de usuarios</div>
        <div class="list-subtitle">Todos los usuarios registrados en el sistema.</div>
    </div>
</div>
""", unsafe_allow_html=True)

usuarios = conn.execute("""
    SELECT id, nombre, usuario, rol, activo
    FROM usuarios
    ORDER BY id DESC
""").fetchall()

with st.expander("📄 Lista de usuarios", expanded=True):
    df = pd.DataFrame(usuarios, columns=["ID", "Nombre", "Usuario", "Rol", "Activo"])
    df["Activo"] = df["Activo"].map({1: "SÍ", 0: "NO"})

    if not df.empty:
        registros_por_pagina = 15
        total_registros = len(df)
        total_paginas = max(1, (total_registros + registros_por_pagina - 1) // registros_por_pagina)

        if st.session_state.pagina_usuarios > total_paginas:
            st.session_state.pagina_usuarios = total_paginas

        if st.session_state.pagina_usuarios < 1:
            st.session_state.pagina_usuarios = 1

        inicio = (st.session_state.pagina_usuarios - 1) * registros_por_pagina
        fin = inicio + registros_por_pagina

        df_pagina = df.iloc[inicio:fin]

        st.caption(
            f"Mostrando {len(df_pagina)} de {total_registros} usuario(s) · "
            f"Página {st.session_state.pagina_usuarios} de {total_paginas}"
        )

        st.dataframe(df_pagina, use_container_width=True, hide_index=True)

        col_pag1, col_pag2, col_pag3 = st.columns([1, 2, 1])

        with col_pag1:
            if st.button("⬅️ Anterior", key="usuarios_anterior", use_container_width=True):
                if st.session_state.pagina_usuarios > 1:
                    st.session_state.pagina_usuarios -= 1
                    st.rerun()

        with col_pag2:
            st.markdown(
                f"<div style='text-align:center; padding-top:0.45rem; color:#cbd5e1;'>"
                f"Página <strong>{st.session_state.pagina_usuarios}</strong> de <strong>{total_paginas}</strong>"
                f"</div>",
                unsafe_allow_html=True
            )

        with col_pag3:
            if st.button("Siguiente ➡️", key="usuarios_siguiente", use_container_width=True):
                if st.session_state.pagina_usuarios < total_paginas:
                    st.session_state.pagina_usuarios += 1
                    st.rerun()
    else:
        st.info("No hay usuarios registrados.")

# ---------- ACTIVAR / DESACTIVAR ----------
st.markdown("""
<div class="manage-highlight">
    <div class="manage-icon">🛠️</div>
    <div>
        <div class="manage-title">Activar o desactivar usuario</div>
        <div class="manage-subtitle">Controla el acceso de cada usuario al sistema.</div>
    </div>
</div>
""", unsafe_allow_html=True)

with st.expander("🛠️ Activar o desactivar usuario", expanded=False):
    if usuarios:
        opciones = {"Selecciona un usuario...": None}
        opciones.update({f"{u['id']} - {u['usuario']} ({u['rol']})": u for u in usuarios})

        seleccion = st.selectbox(
            "Selecciona un usuario",
            list(opciones.keys()),
            key="usuarios_select"
        )

        usuario_sel = opciones[seleccion]

        st.button(
            "Limpiar selección",
            key="limpiar_usuario_select",
            on_click=pedir_reset_usuarios,
            use_container_width=True
        )

        if usuario_sel is None:
            st.info("Selecciona un usuario para gestionar su acceso.")
        else:
            col_btn1, col_btn2 = st.columns(2)

            with col_btn1:
                if st.button("✅ Activar usuario", key="activar_usuario_btn", use_container_width=True):
                    conn.execute("""
                        UPDATE usuarios SET activo = 1 WHERE id = ?
                    """, (usuario_sel["id"],))
                    conn.commit()
                    pedir_reset_usuarios()
                    st.success("Usuario activado correctamente.")
                    st.rerun()

            with col_btn2:
                if st.button("🚫 Desactivar usuario", key="desactivar_usuario_btn", use_container_width=True):
                    conn.execute("""
                        UPDATE usuarios SET activo = 0 WHERE id = ?
                    """, (usuario_sel["id"],))
                    conn.commit()
                    pedir_reset_usuarios()
                    st.success("Usuario desactivado correctamente.")
                    st.rerun()
    else:
        st.info("No hay usuarios registrados para gestionar.")

conn.close()