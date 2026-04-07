from auth import require_login, render_sidebar_user
require_login()
render_sidebar_user()

import streamlit as st
import pandas as pd
from database import get_connection

st.set_page_config(
    page_title="Deudas | Fire Boss",
    page_icon="🔥",
    layout="wide"
)

# ===== ESTADO =====
if "deudas_reset_counter" not in st.session_state:
    st.session_state.deudas_reset_counter = 0

if "pagina_deudas" not in st.session_state:
    st.session_state.pagina_deudas = 1

if "pagina_detalle_deudas" not in st.session_state:
    st.session_state.pagina_detalle_deudas = 1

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

.list-icon,
.manage-icon {
    font-size: 1.8rem;
}

.list-title,
.manage-title {
    font-size: 1.3rem;
    font-weight: 800;
    color: #f8fafc;
    margin-bottom: 0.1rem;
}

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
div[data-baseweb="input"] > div,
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
    <div class="page-title">💳 Deudas</div>
    <div class="page-subtitle">Consulta saldos pendientes por cliente y controla el estado de cobro del negocio.</div>
</div>
""", unsafe_allow_html=True)

def formato_clp(valor):
    return f"${valor:,.0f}".replace(",", ".")

reset_id = st.session_state.deudas_reset_counter
conn = get_connection()

# ---------- FILTRO ----------
st.markdown("""
<div class="manage-highlight">
    <div class="manage-icon">🔎</div>
    <div>
        <div class="manage-title">Filtrar deudas</div>
        <div class="manage-subtitle">Busca por cliente y revisa tanto el resumen como el detalle de sus ventas pendientes.</div>
    </div>
</div>
""", unsafe_allow_html=True)

busqueda_cliente = st.text_input(
    "Buscar cliente",
    key=f"deuda_busqueda_cliente_{reset_id}"
)

filtro = busqueda_cliente.strip().upper()

col_btn_1, col_btn_2 = st.columns([1, 3])
with col_btn_1:
    if st.button("Limpiar filtros", use_container_width=True):
        st.session_state.deudas_reset_counter += 1
        st.session_state.pagina_deudas = 1
        st.session_state.pagina_detalle_deudas = 1
        st.rerun()

# ---------- RESUMEN POR CLIENTE ----------
query_resumen = """
    SELECT
        COALESCE(c.nombre, 'SIN CLIENTE') AS cliente,
        COALESCE(c.telefono, '-') AS telefono,
        SUM(v.total) AS total_comprado,
        SUM(v.abonado) AS total_abonado,
        SUM(v.saldo) AS total_deuda
    FROM ventas v
    LEFT JOIN clientes c ON v.cliente_id = c.id
    WHERE COALESCE(v.saldo, 0) > 0
"""
params_resumen = []

if filtro:
    query_resumen += " AND COALESCE(c.nombre, 'SIN CLIENTE') LIKE ?"
    params_resumen.append(f"%{filtro}%")

query_resumen += """
    GROUP BY c.id, c.nombre, c.telefono
    ORDER BY total_deuda DESC
"""

deudas_resumen = conn.execute(query_resumen, params_resumen).fetchall()

# ---------- DETALLE POR VENTA ----------
query_detalle = """
    SELECT
        v.id,
        COALESCE(c.nombre, 'SIN CLIENTE') AS cliente,
        COALESCE(c.telefono, '-') AS telefono,
        p.nombre AS producto,
        v.cantidad,
        v.total,
        COALESCE(v.abonado, 0) AS abonado,
        COALESCE(v.saldo, 0) AS saldo,
        v.fecha
    FROM ventas v
    LEFT JOIN clientes c ON v.cliente_id = c.id
    JOIN productos p ON v.producto_id = p.id
    WHERE COALESCE(v.saldo, 0) > 0
"""
params_detalle = []

if filtro:
    query_detalle += " AND COALESCE(c.nombre, 'SIN CLIENTE') LIKE ?"
    params_detalle.append(f"%{filtro}%")

query_detalle += " ORDER BY v.id DESC"

deudas_detalle = conn.execute(query_detalle, params_detalle).fetchall()

# ---------- KPIS ----------
total_clientes_con_deuda = len(deudas_resumen)
total_deuda = sum((fila["total_deuda"] or 0) for fila in deudas_resumen)
total_abonado = sum((fila["total_abonado"] or 0) for fila in deudas_resumen)
mayor_deuda = max((fila["total_deuda"] or 0) for fila in deudas_resumen) if deudas_resumen else 0

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">CLIENTES CON DEUDA</div>
        <div class="kpi-value">{total_clientes_con_deuda}</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">DEUDA TOTAL</div>
        <div class="kpi-value">{formato_clp(total_deuda)}</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">TOTAL ABONADO</div>
        <div class="kpi-value">{formato_clp(total_abonado)}</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">MAYOR DEUDA</div>
        <div class="kpi-value">{formato_clp(mayor_deuda)}</div>
    </div>
    """, unsafe_allow_html=True)

# ---------- RESUMEN POR CLIENTE ----------
st.markdown("""
<div class="list-highlight">
    <div class="list-icon">📄</div>
    <div>
        <div class="list-title">Resumen de deudas por cliente</div>
        <div class="list-subtitle">Visualiza cuánto compró, cuánto abonó y cuánto sigue debiendo cada cliente.</div>
    </div>
</div>
""", unsafe_allow_html=True)

with st.expander("📄 Resumen por cliente", expanded=True):
    if deudas_resumen:
        df_deudas = pd.DataFrame(deudas_resumen, columns=[
            "Cliente", "Teléfono", "Total Comprado", "Total Abonado", "Total Deuda"
        ])

        df_deudas["Cliente"] = df_deudas["Cliente"].astype(str).str.upper()
        df_deudas["Teléfono"] = df_deudas["Teléfono"].astype(str)
        df_deudas["Total Comprado"] = df_deudas["Total Comprado"].apply(formato_clp)
        df_deudas["Total Abonado"] = df_deudas["Total Abonado"].apply(formato_clp)
        df_deudas["Total Deuda"] = df_deudas["Total Deuda"].apply(formato_clp)

        registros_por_pagina = 15
        total_registros = len(df_deudas)
        total_paginas = max(1, (total_registros + registros_por_pagina - 1) // registros_por_pagina)

        if st.session_state.pagina_deudas > total_paginas:
            st.session_state.pagina_deudas = total_paginas

        if st.session_state.pagina_deudas < 1:
            st.session_state.pagina_deudas = 1

        inicio = (st.session_state.pagina_deudas - 1) * registros_por_pagina
        fin = inicio + registros_por_pagina
        df_pagina = df_deudas.iloc[inicio:fin]

        st.caption(
            f"Mostrando {len(df_pagina)} de {total_registros} cliente(s) con deuda · "
            f"Página {st.session_state.pagina_deudas} de {total_paginas}"
        )

        st.dataframe(df_pagina, use_container_width=True, hide_index=True)

        col_pag1, col_pag2, col_pag3 = st.columns([1, 2, 1])

        with col_pag1:
            if st.button("⬅️ Anterior", key="deudas_anterior", use_container_width=True):
                if st.session_state.pagina_deudas > 1:
                    st.session_state.pagina_deudas -= 1
                    st.rerun()

        with col_pag2:
            st.markdown(
                f"<div style='text-align:center; padding-top:0.45rem; color:#cbd5e1;'>"
                f"Página <strong>{st.session_state.pagina_deudas}</strong> de <strong>{total_paginas}</strong>"
                f"</div>",
                unsafe_allow_html=True
            )

        with col_pag3:
            if st.button("Siguiente ➡️", key="deudas_siguiente", use_container_width=True):
                if st.session_state.pagina_deudas < total_paginas:
                    st.session_state.pagina_deudas += 1
                    st.rerun()
    else:
        st.success("No hay deudas pendientes para esos filtros.")

# ---------- DETALLE POR VENTA ----------
st.markdown("""
<div class="list-highlight">
    <div class="list-icon">🧾</div>
    <div>
        <div class="list-title">Detalle de ventas pendientes</div>
        <div class="list-subtitle">Aquí ves exactamente qué compró cada cliente y cuánto le queda por pagar por cada venta.</div>
    </div>
</div>
""", unsafe_allow_html=True)

with st.expander("🧾 Detalle por venta pendiente", expanded=True):
    if deudas_detalle:
        df_detalle = pd.DataFrame(deudas_detalle, columns=[
            "Venta ID", "Cliente", "Teléfono", "Producto", "Cantidad",
            "Total", "Abonado", "Saldo", "Fecha"
        ])

        df_detalle["Cliente"] = df_detalle["Cliente"].astype(str).str.upper()
        df_detalle["Producto"] = df_detalle["Producto"].astype(str).str.upper()
        df_detalle["Teléfono"] = df_detalle["Teléfono"].astype(str)
        df_detalle["Total"] = df_detalle["Total"].apply(formato_clp)
        df_detalle["Abonado"] = df_detalle["Abonado"].apply(formato_clp)
        df_detalle["Saldo"] = df_detalle["Saldo"].apply(formato_clp)

        registros_por_pagina = 15
        total_registros = len(df_detalle)
        total_paginas = max(1, (total_registros + registros_por_pagina - 1) // registros_por_pagina)

        if st.session_state.pagina_detalle_deudas > total_paginas:
            st.session_state.pagina_detalle_deudas = total_paginas

        if st.session_state.pagina_detalle_deudas < 1:
            st.session_state.pagina_detalle_deudas = 1

        inicio = (st.session_state.pagina_detalle_deudas - 1) * registros_por_pagina
        fin = inicio + registros_por_pagina
        df_pagina = df_detalle.iloc[inicio:fin]

        st.caption(
            f"Mostrando {len(df_pagina)} de {total_registros} venta(s) con saldo pendiente · "
            f"Página {st.session_state.pagina_detalle_deudas} de {total_paginas}"
        )

        st.dataframe(df_pagina, use_container_width=True, hide_index=True)

        col_pag1, col_pag2, col_pag3 = st.columns([1, 2, 1])

        with col_pag1:
            if st.button("⬅️ Anterior", key="detalle_deudas_anterior", use_container_width=True):
                if st.session_state.pagina_detalle_deudas > 1:
                    st.session_state.pagina_detalle_deudas -= 1
                    st.rerun()

        with col_pag2:
            st.markdown(
                f"<div style='text-align:center; padding-top:0.45rem; color:#cbd5e1;'>"
                f"Página <strong>{st.session_state.pagina_detalle_deudas}</strong> de <strong>{total_paginas}</strong>"
                f"</div>",
                unsafe_allow_html=True
            )

        with col_pag3:
            if st.button("Siguiente ➡️", key="detalle_deudas_siguiente", use_container_width=True):
                if st.session_state.pagina_detalle_deudas < total_paginas:
                    st.session_state.pagina_detalle_deudas += 1
                    st.rerun()
    else:
        st.success("No hay ventas pendientes para esos filtros.")

conn.close()