from auth import require_login, render_sidebar_user
require_login()
render_sidebar_user()

import streamlit as st
import pandas as pd
from database import get_connection
from datetime import datetime

st.set_page_config(
    page_title="Stock | Fire Boss",
    page_icon="🔥",
    layout="wide"
)

# ===== ESTADO =====
if "pagina_stock" not in st.session_state:
    st.session_state.pagina_stock = 1

if "stock_producto_select" not in st.session_state:
    st.session_state.stock_producto_select = "Selecciona un producto..."

if "stock_cantidad_agregar" not in st.session_state:
    st.session_state.stock_cantidad_agregar = 1

if "reset_stock_form" not in st.session_state:
    st.session_state.reset_stock_form = False


def pedir_reset_stock():
    st.session_state.reset_stock_form = True


# aplicar reset antes de renderizar widgets
if st.session_state.reset_stock_form:
    st.session_state.stock_producto_select = "Selecciona un producto..."
    st.session_state.stock_cantidad_agregar = 1
    st.session_state.reset_stock_form = False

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
.list-highlight {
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

.form-icon,
.list-icon {
    font-size: 1.8rem;
}

.form-title,
.list-title {
    font-size: 1.3rem;
    font-weight: 800;
    color: #f8fafc;
    margin-bottom: 0.1rem;
}

.form-subtitle,
.list-subtitle {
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
.stButton > button {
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
    <div class="page-title">📦 Stock</div>
    <div class="page-subtitle">Controla entradas de inventario y revisa el historial de reposición.</div>
</div>
""", unsafe_allow_html=True)

conn = get_connection()

# ---------- KPIS ----------
productos_activos = conn.execute("""
    SELECT COUNT(*) AS total
    FROM productos
    WHERE activo = 1
""").fetchone()["total"]

stock_total = conn.execute("""
    SELECT COALESCE(SUM(stock), 0) AS total
    FROM productos
    WHERE activo = 1
""").fetchone()["total"]

movimientos_entrada = conn.execute("""
    SELECT COUNT(*) AS total
    FROM movimientos_stock
    WHERE UPPER(tipo) = 'ENTRADA'
""").fetchone()["total"]

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">PRODUCTOS ACTIVOS</div>
        <div class="kpi-value">{productos_activos}</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">UNIDADES EN STOCK</div>
        <div class="kpi-value">{stock_total}</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">REPOSICIONES REGISTRADAS</div>
        <div class="kpi-value">{movimientos_entrada}</div>
    </div>
    """, unsafe_allow_html=True)

# ---------- PRODUCTOS ----------
productos = conn.execute("""
    SELECT *
    FROM productos
    WHERE activo = 1
    ORDER BY nombre
""").fetchall()

if not productos:
    conn.close()
    st.warning("No hay productos activos registrados.")
    st.stop()

# ---------- REGISTRAR REPOSICIÓN ----------
st.markdown("""
<div class="form-highlight">
    <div class="form-icon">🚀</div>
    <div>
        <div class="form-title">Registrar reposición de stock</div>
        <div class="form-subtitle">Selecciona un producto y agrega unidades al inventario.</div>
    </div>
</div>
""", unsafe_allow_html=True)

with st.expander("🚀 Registrar reposición de stock", expanded=False):
    opciones_productos = {"Selecciona un producto...": None}

    for p in productos:
        opciones_productos[f"{p['nombre']} (Stock actual: {p['stock']})"] = p

    seleccion = st.selectbox(
        "Producto",
        list(opciones_productos.keys()),
        key="stock_producto_select"
    )

    producto = opciones_productos[seleccion]

    cantidad_agregar = st.number_input(
        "Cantidad a agregar",
        min_value=1,
        step=1,
        key="stock_cantidad_agregar"
    )

    if st.button("Agregar stock", key="agregar_stock_btn", use_container_width=True):
        if producto is None:
            st.error("Primero debes seleccionar un producto.")
        else:
            nuevo_stock = producto["stock"] + cantidad_agregar

            conn.execute("""
                UPDATE productos
                SET stock = ?
                WHERE id = ?
            """, (nuevo_stock, producto["id"]))

            conn.execute("""
                INSERT INTO movimientos_stock (producto_id, tipo, cantidad, fecha)
                VALUES (?, ?, ?, ?)
            """, (
                producto["id"],
                "ENTRADA",
                cantidad_agregar,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ))

            conn.commit()
            pedir_reset_stock()
            st.success(
                f"Se agregaron {cantidad_agregar} unidades a {producto['nombre']}. "
                f"Stock actual: {nuevo_stock}."
            )
            st.rerun()

# ---------- HISTORIAL ----------
st.markdown("""
<div class="list-highlight">
    <div class="list-icon">📄</div>
    <div>
        <div class="list-title">Historial de reposición</div>
        <div class="list-subtitle">Revisa los movimientos de entrada registrados en el sistema.</div>
    </div>
</div>
""", unsafe_allow_html=True)

with st.expander("📄 Historial de reposición", expanded=False):
    movimientos = conn.execute("""
        SELECT
            m.id,
            p.nombre AS producto,
            UPPER(m.tipo) AS tipo,
            m.cantidad,
            p.stock AS stock_actual,
            m.fecha
        FROM movimientos_stock m
        JOIN productos p ON m.producto_id = p.id
        ORDER BY m.id DESC
    """).fetchall()

    df_movimientos = pd.DataFrame(movimientos, columns=[
        "ID", "Producto", "Tipo", "Cantidad", "Stock actual", "Fecha"
    ])

    if not df_movimientos.empty:
        df_movimientos["Producto"] = df_movimientos["Producto"].astype(str).str.upper()
        df_movimientos["Tipo"] = df_movimientos["Tipo"].astype(str).str.upper()

        registros_por_pagina = 15
        total_registros = len(df_movimientos)
        total_paginas = max(1, (total_registros + registros_por_pagina - 1) // registros_por_pagina)

        if st.session_state.pagina_stock > total_paginas:
            st.session_state.pagina_stock = total_paginas

        if st.session_state.pagina_stock < 1:
            st.session_state.pagina_stock = 1

        inicio = (st.session_state.pagina_stock - 1) * registros_por_pagina
        fin = inicio + registros_por_pagina

        df_pagina = df_movimientos.iloc[inicio:fin]

        st.caption(
            f"Mostrando {len(df_pagina)} de {total_registros} movimiento(s) · "
            f"Página {st.session_state.pagina_stock} de {total_paginas}"
        )

        st.dataframe(df_pagina, use_container_width=True, hide_index=True)

        col_pag1, col_pag2, col_pag3 = st.columns([1, 2, 1])

        with col_pag1:
            if st.button("⬅️ Anterior", key="stock_anterior", use_container_width=True):
                if st.session_state.pagina_stock > 1:
                    st.session_state.pagina_stock -= 1
                    st.rerun()

        with col_pag2:
            st.markdown(
                f"<div style='text-align:center; padding-top:0.45rem; color:#cbd5e1;'>"
                f"Página <strong>{st.session_state.pagina_stock}</strong> de <strong>{total_paginas}</strong>"
                f"</div>",
                unsafe_allow_html=True
            )

        with col_pag3:
            if st.button("Siguiente ➡️", key="stock_siguiente", use_container_width=True):
                if st.session_state.pagina_stock < total_paginas:
                    st.session_state.pagina_stock += 1
                    st.rerun()
    else:
        st.info("Aún no hay reposiciones registradas.")

conn.close()