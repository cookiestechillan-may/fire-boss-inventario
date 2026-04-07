from auth import require_login, render_sidebar_user
require_login()
render_sidebar_user()

import streamlit as st
import pandas as pd
from database import get_connection
from datetime import datetime

st.set_page_config(
    page_title="Abonos | Fire Boss",
    page_icon="🔥",
    layout="wide"
)

# ===== ESTADO =====
if "abonos_reset" not in st.session_state:
    st.session_state.abonos_reset = 0

if "pagina_abonos" not in st.session_state:
    st.session_state.pagina_abonos = 1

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

/* ===== TARJETA DE DETALLE ===== */
.detail-card {
    padding: 1rem 1.2rem;
    border-radius: 18px;
    background:
        radial-gradient(circle at top right, rgba(34,211,238,0.08), transparent 28%),
        linear-gradient(135deg, rgba(10,18,32,0.84), rgba(15,23,42,0.94));
    border: 1px solid rgba(255,255,255,0.07);
    box-shadow: 0 8px 18px rgba(0,0,0,0.12);
    margin: 0.6rem 0 1rem 0;
}

.detail-title {
    font-size: 1rem;
    font-weight: 800;
    color: #f8fafc;
    margin-bottom: 0.75rem;
}

.detail-line {
    font-size: 0.96rem;
    color: #dbe4f0;
    margin-bottom: 0.35rem;
}

/* ===== INPUTS ===== */
div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div,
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
    <div class="page-title">💰 Abonos</div>
    <div class="page-subtitle">Registra pagos posteriores y controla el avance de cobro de cada venta pendiente.</div>
</div>
""", unsafe_allow_html=True)

def formato_clp(valor):
    return f"${valor:,.0f}".replace(",", ".")

reset_id = st.session_state.abonos_reset
conn = get_connection()

# ---------- KPIS ----------
total_abonos = conn.execute("""
    SELECT COALESCE(SUM(monto), 0) AS total
    FROM abonos
""").fetchone()["total"]

cantidad_abonos = conn.execute("""
    SELECT COUNT(*) AS total
    FROM abonos
""").fetchone()["total"]

saldo_restante = conn.execute("""
    SELECT COALESCE(SUM(saldo), 0) AS total
    FROM ventas
""").fetchone()["total"]

ventas_pendientes_count = conn.execute("""
    SELECT COUNT(*) AS total
    FROM ventas
    WHERE COALESCE(saldo, 0) > 0
""").fetchone()["total"]

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">TOTAL ABONADO</div>
        <div class="kpi-value">{formato_clp(total_abonos)}</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">CANTIDAD DE ABONOS</div>
        <div class="kpi-value">{cantidad_abonos}</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">SALDO RESTANTE</div>
        <div class="kpi-value">{formato_clp(saldo_restante)}</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">VENTAS PENDIENTES</div>
        <div class="kpi-value">{ventas_pendientes_count}</div>
    </div>
    """, unsafe_allow_html=True)

# ---------- REGISTRAR ABONO ----------
st.markdown("""
<div class="form-highlight">
    <div class="form-icon">➕</div>
    <div>
        <div class="form-title">Registrar abono</div>
        <div class="form-subtitle">Selecciona una venta pendiente y registra un nuevo pago.</div>
    </div>
</div>
""", unsafe_allow_html=True)

ventas_pendientes = conn.execute("""
    SELECT
        v.id,
        COALESCE(c.nombre, 'SIN CLIENTE') AS cliente,
        p.nombre AS producto,
        v.total,
        COALESCE(v.abonado, 0) AS abonado,
        COALESCE(v.saldo, 0) AS saldo
    FROM ventas v
    LEFT JOIN clientes c ON v.cliente_id = c.id
    JOIN productos p ON v.producto_id = p.id
    WHERE COALESCE(v.saldo, 0) > 0
    ORDER BY v.id DESC
""").fetchall()

with st.expander("➕ Registrar abono", expanded=True):
    if not ventas_pendientes:
        st.success("No hay ventas con deuda pendiente 🎉")
    else:
        opciones = {"Selecciona una venta pendiente...": None}

        for v in ventas_pendientes:
            texto = f"Venta #{v['id']} | {v['cliente']} | {v['producto']} | Saldo: {formato_clp(v['saldo'])}"
            opciones[texto] = v

        seleccion = st.selectbox("Venta", list(opciones.keys()), index=0)
        venta = opciones[seleccion]

        if venta is None:
            st.info("Selecciona una venta para continuar.")
        else:
            st.markdown(f"""
            <div class="detail-card">
                <div class="detail-title">Detalle de la venta seleccionada</div>
                <div class="detail-line"><b>Cliente:</b> {venta['cliente']}</div>
                <div class="detail-line"><b>Producto:</b> {venta['producto']}</div>
                <div class="detail-line"><b>Total:</b> {formato_clp(venta['total'])}</div>
                <div class="detail-line"><b>Abonado hasta ahora:</b> {formato_clp(venta['abonado'])}</div>
                <div class="detail-line"><b>Saldo pendiente:</b> {formato_clp(venta['saldo'])}</div>
            </div>
            """, unsafe_allow_html=True)

            monto = st.number_input("Monto del abono", min_value=0.0, step=100.0)

            if st.button("Registrar abono", key="registrar_abono_btn", use_container_width=True):
                if monto <= 0:
                    st.error("El abono debe ser mayor a 0.")
                elif monto > venta["saldo"]:
                    st.error("El abono no puede ser mayor al saldo pendiente.")
                else:
                    saldo_antes = venta["saldo"]
                    nuevo_abonado = venta["abonado"] + monto
                    nuevo_saldo = venta["saldo"] - monto

                    conn.execute("""
                        UPDATE ventas
                        SET abonado = ?, saldo = ?
                        WHERE id = ?
                    """, (nuevo_abonado, nuevo_saldo, venta["id"]))

                    conn.execute("""
                        INSERT INTO abonos (venta_id, monto, fecha)
                        VALUES (?, ?, ?)
                    """, (
                        venta["id"],
                        monto,
                        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    ))

                    conn.commit()
                    st.success(
                        f"Abono registrado correctamente. "
                        f"Saldo anterior: {formato_clp(saldo_antes)} · "
                        f"Abono: {formato_clp(monto)} · "
                        f"Saldo actual: {formato_clp(nuevo_saldo)}"
                    )
                    st.rerun()

st.divider()

# ---------- FILTRAR HISTORIAL ----------
st.markdown("""
<div class="manage-highlight">
    <div class="manage-icon">🔎</div>
    <div>
        <div class="manage-title">Filtrar historial de abonos</div>
        <div class="manage-subtitle">Busca por cliente o producto para revisar pagos registrados con mayor contexto.</div>
    </div>
</div>
""", unsafe_allow_html=True)

busqueda = st.text_input("Buscar por cliente o producto", key=f"busqueda_abono_{reset_id}")

query = """
    SELECT
        a.id,
        a.venta_id,
        COALESCE(c.nombre, 'SIN CLIENTE') AS cliente,
        p.nombre AS producto,
        v.total AS total_venta,
        (v.total - (
            SUM(a.monto) OVER (
                PARTITION BY a.venta_id
                ORDER BY a.fecha, a.id
                ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
            )
        )) AS saldo_antes,
        a.monto,
        (v.total - (
            SUM(a.monto) OVER (
                PARTITION BY a.venta_id
                ORDER BY a.fecha, a.id
                ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
            )
        )) AS saldo_despues,
        a.fecha
    FROM abonos a
    JOIN ventas v ON a.venta_id = v.id
    LEFT JOIN clientes c ON v.cliente_id = c.id
    JOIN productos p ON v.producto_id = p.id
    WHERE 1=1
"""

params = []

if busqueda.strip():
    query += " AND (COALESCE(c.nombre, 'SIN CLIENTE') LIKE ? OR p.nombre LIKE ?)"
    termino = f"%{busqueda.strip().upper()}%"
    params.extend([termino, termino])

query += " ORDER BY a.id DESC"

col_btn_1, col_btn_2 = st.columns([1, 3])
with col_btn_1:
    if st.button("Limpiar filtros", key="limpiar_filtros_abonos", use_container_width=True):
        st.session_state.abonos_reset += 1
        st.session_state.pagina_abonos = 1
        st.rerun()

abonos = conn.execute(query, params).fetchall()
conn.close()

# ---------- HISTORIAL ----------
st.markdown("""
<div class="list-highlight">
    <div class="list-icon">📄</div>
    <div>
        <div class="list-title">Historial de abonos</div>
        <div class="list-subtitle">Revisa cuánto pagó el cliente y cómo cambió su saldo en cada abono.</div>
    </div>
</div>
""", unsafe_allow_html=True)

with st.expander("📄 Historial de abonos", expanded=True):
    df_abonos = pd.DataFrame(abonos, columns=[
        "ID", "Venta ID", "Cliente", "Producto", "Total Venta",
        "Saldo Antes", "Monto Abonado", "Saldo Después", "Fecha"
    ])

    if not df_abonos.empty:
        df_abonos["Cliente"] = df_abonos["Cliente"].astype(str).str.upper()
        df_abonos["Producto"] = df_abonos["Producto"].astype(str).str.upper()
        df_abonos["Total Venta"] = df_abonos["Total Venta"].apply(formato_clp)
        df_abonos["Saldo Antes"] = df_abonos["Saldo Antes"].fillna(df_abonos["Total Venta"])
        df_abonos["Saldo Antes"] = df_abonos["Saldo Antes"].apply(
            lambda x: x if isinstance(x, str) else formato_clp(x)
        )
        df_abonos["Monto Abonado"] = df_abonos["Monto Abonado"].apply(formato_clp)
        df_abonos["Saldo Después"] = df_abonos["Saldo Después"].apply(formato_clp)

        registros_por_pagina = 15
        total_registros = len(df_abonos)
        total_paginas = max(1, (total_registros + registros_por_pagina - 1) // registros_por_pagina)

        if st.session_state.pagina_abonos > total_paginas:
            st.session_state.pagina_abonos = total_paginas

        if st.session_state.pagina_abonos < 1:
            st.session_state.pagina_abonos = 1

        inicio = (st.session_state.pagina_abonos - 1) * registros_por_pagina
        fin = inicio + registros_por_pagina
        df_pagina = df_abonos.iloc[inicio:fin]

        st.caption(
            f"Mostrando {len(df_pagina)} de {total_registros} abono(s) · "
            f"Página {st.session_state.pagina_abonos} de {total_paginas}"
        )

        st.dataframe(df_pagina, use_container_width=True, hide_index=True)

        col_pag1, col_pag2, col_pag3 = st.columns([1, 2, 1])

        with col_pag1:
            if st.button("⬅️ Anterior", key="abonos_anterior", use_container_width=True):
                if st.session_state.pagina_abonos > 1:
                    st.session_state.pagina_abonos -= 1
                    st.rerun()

        with col_pag2:
            st.markdown(
                f"<div style='text-align:center; padding-top:0.45rem; color:#cbd5e1;'>"
                f"Página <strong>{st.session_state.pagina_abonos}</strong> de <strong>{total_paginas}</strong>"
                f"</div>",
                unsafe_allow_html=True
            )

        with col_pag3:
            if st.button("Siguiente ➡️", key="abonos_siguiente", use_container_width=True):
                if st.session_state.pagina_abonos < total_paginas:
                    st.session_state.pagina_abonos += 1
                    st.rerun()
    else:
        st.info("Aún no hay abonos registrados.")