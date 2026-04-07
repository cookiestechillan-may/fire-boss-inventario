import streamlit as st

st.set_page_config(
    page_title="Clientes | Fire Boss",
    page_icon="🔥",
    layout="wide"
)

from auth import require_login, render_sidebar_user
require_login()
render_sidebar_user()

import pandas as pd
from database import get_connection

# ===== ESTADO =====
if "pagina_clientes" not in st.session_state:
    st.session_state.pagina_clientes = 1

if "pagina_clientes_inactivos" not in st.session_state:
    st.session_state.pagina_clientes_inactivos = 1

if "clientes_busqueda_previa" not in st.session_state:
    st.session_state.clientes_busqueda_previa = ""

if "cliente_gestion_select" not in st.session_state:
    st.session_state.cliente_gestion_select = "Selecciona un cliente..."

if "cliente_reactivar_select" not in st.session_state:
    st.session_state.cliente_reactivar_select = "Selecciona un cliente..."

if "reset_cliente_gestion" not in st.session_state:
    st.session_state.reset_cliente_gestion = False

if "reset_cliente_reactivar" not in st.session_state:
    st.session_state.reset_cliente_reactivar = False


def pedir_reset_cliente_gestion():
    st.session_state.reset_cliente_gestion = True


def pedir_reset_cliente_reactivar():
    st.session_state.reset_cliente_reactivar = True


if st.session_state.reset_cliente_gestion:
    st.session_state.cliente_gestion_select = "Selecciona un cliente..."
    st.session_state.reset_cliente_gestion = False

if st.session_state.reset_cliente_reactivar:
    st.session_state.cliente_reactivar_select = "Selecciona un cliente..."
    st.session_state.reset_cliente_reactivar = False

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
.manage-highlight,
.inactive-highlight {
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

.inactive-highlight {
    background:
        radial-gradient(circle at top right, rgba(16,185,129,0.08), transparent 28%),
        radial-gradient(circle at bottom left, rgba(34,211,238,0.06), transparent 28%),
        linear-gradient(135deg, rgba(10,18,32,0.84), rgba(15,23,42,0.94));
}

.form-icon,
.list-icon,
.manage-icon,
.inactive-icon {
    font-size: 1.8rem;
}

.form-title,
.list-title,
.manage-title,
.inactive-title {
    font-size: 1.3rem;
    font-weight: 800;
    color: #f8fafc;
    margin-bottom: 0.1rem;
}

.form-subtitle,
.list-subtitle,
.manage-subtitle,
.inactive-subtitle {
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
[data-testid="stNumberInput"] input,
[data-testid="stTextInput"] input {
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
    <div class="page-title">👥 Clientes</div>
    <div class="page-subtitle">Administra clientes, mantén datos limpios y facilita el control comercial.</div>
</div>
""", unsafe_allow_html=True)

conn = get_connection()

# ===== MIGRACIÓN: agregar columna activo si no existe =====
columnas_clientes = [row["name"] for row in conn.execute("PRAGMA table_info(clientes)").fetchall()]
if "activo" not in columnas_clientes:
    conn.execute("ALTER TABLE clientes ADD COLUMN activo INTEGER NOT NULL DEFAULT 1")
    conn.commit()

# ---------- KPIS ----------
total_clientes_activos = conn.execute("""
    SELECT COUNT(*) AS total
    FROM clientes
    WHERE activo = 1
""").fetchone()["total"]

total_clientes_inactivos = conn.execute("""
    SELECT COUNT(*) AS total
    FROM clientes
    WHERE activo = 0
""").fetchone()["total"]

clientes_con_telefono = conn.execute("""
    SELECT COUNT(*) AS total
    FROM clientes
    WHERE activo = 1 AND telefono IS NOT NULL AND TRIM(telefono) <> ''
""").fetchone()["total"]

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">CLIENTES ACTIVOS</div>
        <div class="kpi-value">{total_clientes_activos}</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">CLIENTES INACTIVOS</div>
        <div class="kpi-value">{total_clientes_inactivos}</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">ACTIVOS CON TELÉFONO</div>
        <div class="kpi-value">{clientes_con_telefono}</div>
    </div>
    """, unsafe_allow_html=True)

# ---------- REGISTRAR CLIENTE ----------
st.markdown("""
<div class="form-highlight">
    <div class="form-icon">➕</div>
    <div>
        <div class="form-title">Registrar cliente</div>
        <div class="form-subtitle">Ingresa nuevos clientes al sistema.</div>
    </div>
</div>
""", unsafe_allow_html=True)

with st.expander("➕ Registrar cliente", expanded=False):
    with st.form("form_cliente", clear_on_submit=True):
        nombre = st.text_input("Nombre del cliente")
        telefono = st.text_input("Teléfono")
        guardar = st.form_submit_button("Guardar cliente", use_container_width=True)

        if guardar:
            nombre_limpio = nombre.strip().upper()
            telefono_limpio = telefono.strip()

            if nombre_limpio == "":
                st.error("El nombre no puede estar vacío.")
            else:
                cliente_existente_activo = conn.execute("""
                    SELECT * FROM clientes
                    WHERE nombre = ? AND activo = 1
                """, (nombre_limpio,)).fetchone()

                cliente_existente_inactivo = conn.execute("""
                    SELECT * FROM clientes
                    WHERE nombre = ? AND activo = 0
                """, (nombre_limpio,)).fetchone()

                if cliente_existente_activo:
                    st.warning("Ese cliente ya existe como activo.")
                elif cliente_existente_inactivo:
                    st.warning("Ese cliente existe como inactivo. Puedes reactivarlo abajo.")
                else:
                    conn.execute("""
                        INSERT INTO clientes (nombre, telefono, activo)
                        VALUES (?, ?, 1)
                    """, (nombre_limpio, telefono_limpio))
                    conn.commit()
                    st.success("Cliente guardado correctamente.")
                    st.rerun()

# ---------- BUSCAR CLIENTES ----------
st.markdown("""
<div class="manage-highlight">
    <div class="manage-icon">🔍</div>
    <div>
        <div class="manage-title">Buscar clientes</div>
        <div class="manage-subtitle">Filtra clientes activos por nombre y navega fácilmente por la lista.</div>
    </div>
</div>
""", unsafe_allow_html=True)

busqueda = st.text_input("Escribe el nombre del cliente", key="buscar_cliente_input")

busqueda_actual = busqueda.strip().upper()
if busqueda_actual != st.session_state.clientes_busqueda_previa:
    st.session_state.pagina_clientes = 1
    st.session_state.pagina_clientes_inactivos = 1
    st.session_state.clientes_busqueda_previa = busqueda_actual

# ---------- LISTA DE CLIENTES ACTIVOS ----------
if busqueda_actual:
    clientes_activos = conn.execute("""
        SELECT * FROM clientes
        WHERE activo = 1 AND nombre LIKE ?
        ORDER BY id DESC
    """, (f"%{busqueda_actual}%",)).fetchall()
else:
    clientes_activos = conn.execute("""
        SELECT * FROM clientes
        WHERE activo = 1
        ORDER BY id DESC
    """).fetchall()

st.markdown("""
<div class="list-highlight">
    <div class="list-icon">📄</div>
    <div>
        <div class="list-title">Lista de clientes</div>
        <div class="list-subtitle">Consulta y navega por los clientes activos registrados en el sistema.</div>
    </div>
</div>
""", unsafe_allow_html=True)

with st.expander("📄 Clientes activos", expanded=True):
    df_clientes = pd.DataFrame(clientes_activos, columns=["ID", "Nombre", "Teléfono", "Activo"])

    registros_por_pagina = 15

    if not df_clientes.empty:
        total_registros = len(df_clientes)
        total_paginas = max(1, (total_registros + registros_por_pagina - 1) // registros_por_pagina)

        if st.session_state.pagina_clientes > total_paginas:
            st.session_state.pagina_clientes = total_paginas

        if st.session_state.pagina_clientes < 1:
            st.session_state.pagina_clientes = 1

        inicio = (st.session_state.pagina_clientes - 1) * registros_por_pagina
        fin = inicio + registros_por_pagina
        df_pagina = df_clientes.iloc[inicio:fin].drop(columns=["Activo"])

        st.caption(
            f"Mostrando {len(df_pagina)} de {total_registros} cliente(s) activo(s) · "
            f"Página {st.session_state.pagina_clientes} de {total_paginas}"
        )

        st.dataframe(df_pagina, use_container_width=True, hide_index=True)

        col_pag1, col_pag2, col_pag3 = st.columns([1, 2, 1])

        with col_pag1:
            if st.button("⬅️ Anterior", key="clientes_anterior", use_container_width=True):
                if st.session_state.pagina_clientes > 1:
                    st.session_state.pagina_clientes -= 1
                    st.rerun()

        with col_pag2:
            st.markdown(
                f"<div style='text-align:center; padding-top:0.45rem; color:#cbd5e1;'>"
                f"Página <strong>{st.session_state.pagina_clientes}</strong> de <strong>{total_paginas}</strong>"
                f"</div>",
                unsafe_allow_html=True
            )

        with col_pag3:
            if st.button("Siguiente ➡️", key="clientes_siguiente", use_container_width=True):
                if st.session_state.pagina_clientes < total_paginas:
                    st.session_state.pagina_clientes += 1
                    st.rerun()
    else:
        st.info("No se encontraron clientes activos.")

# ---------- GESTIONAR CLIENTE ----------
st.markdown("""
<div class="manage-highlight">
    <div class="manage-icon">🛠️</div>
    <div>
        <div class="manage-title">Gestionar cliente</div>
        <div class="manage-subtitle">Edita datos del cliente o desactívalo sin perder su historial.</div>
    </div>
</div>
""", unsafe_allow_html=True)

with st.expander("🛠️ Gestionar cliente", expanded=False):
    clientes_gestion = conn.execute("""
        SELECT * FROM clientes
        WHERE activo = 1
        ORDER BY id DESC
    """).fetchall()

    if clientes_gestion:
        opciones = {"Selecciona un cliente...": None}
        opciones.update({f"{c['id']} - {c['nombre']}": c for c in clientes_gestion})

        seleccion = st.selectbox(
            "Selecciona un cliente",
            list(opciones.keys()),
            key="cliente_gestion_select"
        )

        cliente = opciones[seleccion]

        st.button(
            "Limpiar selección",
            key="limpiar_cliente_gestion",
            on_click=pedir_reset_cliente_gestion,
            use_container_width=True
        )

        if cliente is None:
            st.info("Selecciona un cliente para editar o desactivar.")
        else:
            nuevo_nombre = st.text_input("Nombre", value=cliente["nombre"])
            nuevo_telefono = st.text_input("Teléfono", value=cliente["telefono"] or "")

            col_btn1, col_btn2 = st.columns(2)

            with col_btn1:
                actualizar = st.button("Actualizar cliente", key="actualizar_cliente_btn", use_container_width=True)

            with col_btn2:
                desactivar = st.button("Desactivar cliente", key="desactivar_cliente_btn", use_container_width=True)

            if actualizar:
                nuevo_nombre_limpio = nuevo_nombre.strip().upper()
                nuevo_telefono_limpio = nuevo_telefono.strip()

                if nuevo_nombre_limpio == "":
                    st.error("El nombre no puede estar vacío.")
                else:
                    repetido = conn.execute("""
                        SELECT id FROM clientes
                        WHERE nombre = ? AND activo = 1 AND id <> ?
                    """, (nuevo_nombre_limpio, cliente["id"])).fetchone()

                    if repetido:
                        st.warning("Ya existe otro cliente activo con ese nombre.")
                    else:
                        conn.execute("""
                            UPDATE clientes
                            SET nombre = ?, telefono = ?
                            WHERE id = ?
                        """, (
                            nuevo_nombre_limpio,
                            nuevo_telefono_limpio,
                            cliente["id"]
                        ))
                        conn.commit()
                        pedir_reset_cliente_gestion()
                        st.success("Cliente actualizado correctamente.")
                        st.rerun()

            if desactivar:
                conn.execute("""
                    UPDATE clientes
                    SET activo = 0
                    WHERE id = ?
                """, (cliente["id"],))
                conn.commit()
                pedir_reset_cliente_gestion()
                st.success("Cliente desactivado correctamente.")
                st.rerun()
    else:
        st.info("No hay clientes activos para gestionar.")

# ---------- CLIENTES INACTIVOS ----------
if busqueda_actual:
    clientes_inactivos = conn.execute("""
        SELECT * FROM clientes
        WHERE activo = 0 AND nombre LIKE ?
        ORDER BY id DESC
    """, (f"%{busqueda_actual}%",)).fetchall()
else:
    clientes_inactivos = conn.execute("""
        SELECT * FROM clientes
        WHERE activo = 0
        ORDER BY id DESC
    """).fetchall()

st.markdown("""
<div class="inactive-highlight">
    <div class="inactive-icon">🗑️</div>
    <div>
        <div class="inactive-title">Clientes inactivos</div>
        <div class="inactive-subtitle">Revisa y reactiva clientes cuando vuelvan a necesitarse.</div>
    </div>
</div>
""", unsafe_allow_html=True)

with st.expander("🗑️ Clientes inactivos", expanded=False):
    df_inactivos = pd.DataFrame(clientes_inactivos, columns=["ID", "Nombre", "Teléfono", "Activo"])

    registros_por_pagina = 15

    if not df_inactivos.empty:
        total_registros = len(df_inactivos)
        total_paginas = max(1, (total_registros + registros_por_pagina - 1) // registros_por_pagina)

        if st.session_state.pagina_clientes_inactivos > total_paginas:
            st.session_state.pagina_clientes_inactivos = total_paginas

        if st.session_state.pagina_clientes_inactivos < 1:
            st.session_state.pagina_clientes_inactivos = 1

        inicio = (st.session_state.pagina_clientes_inactivos - 1) * registros_por_pagina
        fin = inicio + registros_por_pagina
        df_pagina = df_inactivos.iloc[inicio:fin].drop(columns=["Activo"])

        st.caption(
            f"Mostrando {len(df_pagina)} de {total_registros} cliente(s) inactivo(s) · "
            f"Página {st.session_state.pagina_clientes_inactivos} de {total_paginas}"
        )

        st.dataframe(df_pagina, use_container_width=True, hide_index=True)

        opciones_inactivos = {"Selecciona un cliente...": None}
        opciones_inactivos.update({
            f"{c['id']} - {c['nombre']}": c for c in clientes_inactivos
        })

        seleccion_inactivo = st.selectbox(
            "Selecciona un cliente inactivo para reactivar",
            list(opciones_inactivos.keys()),
            key="cliente_reactivar_select"
        )

        cliente_inactivo = opciones_inactivos[seleccion_inactivo]

        st.button(
            "Limpiar selección",
            key="limpiar_cliente_reactivar",
            on_click=pedir_reset_cliente_reactivar,
            use_container_width=True
        )

        if cliente_inactivo is not None:
            if st.button("Reactivar cliente", key="reactivar_cliente_btn", use_container_width=True):
                repetido = conn.execute("""
                    SELECT id FROM clientes
                    WHERE nombre = ? AND activo = 1
                """, (cliente_inactivo["nombre"],)).fetchone()

                if repetido:
                    st.warning("Ya existe un cliente activo con ese mismo nombre.")
                else:
                    conn.execute("""
                        UPDATE clientes
                        SET activo = 1
                        WHERE id = ?
                    """, (cliente_inactivo["id"],))
                    conn.commit()
                    pedir_reset_cliente_reactivar()
                    st.success("Cliente reactivado correctamente.")
                    st.rerun()
        else:
            st.info("Selecciona un cliente inactivo para reactivarlo.")

        col_pag1, col_pag2, col_pag3 = st.columns([1, 2, 1])

        with col_pag1:
            if st.button("⬅️ Anterior", key="clientes_inactivos_anterior", use_container_width=True):
                if st.session_state.pagina_clientes_inactivos > 1:
                    st.session_state.pagina_clientes_inactivos -= 1
                    st.rerun()

        with col_pag2:
            st.markdown(
                f"<div style='text-align:center; padding-top:0.45rem; color:#cbd5e1;'>"
                f"Página <strong>{st.session_state.pagina_clientes_inactivos}</strong> de <strong>{total_paginas}</strong>"
                f"</div>",
                unsafe_allow_html=True
            )

        with col_pag3:
            if st.button("Siguiente ➡️", key="clientes_inactivos_siguiente", use_container_width=True):
                if st.session_state.pagina_clientes_inactivos < total_paginas:
                    st.session_state.pagina_clientes_inactivos += 1
                    st.rerun()
    else:
        st.info("No hay clientes inactivos.")

conn.close()