from auth import require_login, render_sidebar_user
import streamlit as st
import pandas as pd
from database import get_connection
from datetime import datetime

require_login()
render_sidebar_user()

st.set_page_config(
    page_title="Ventas | Fire Boss",
    page_icon="🔥",
    layout="wide"
)

# ===== ESTADO =====
if "ventas_reset_counter" not in st.session_state:
    st.session_state.ventas_reset_counter = 0

if "ventas_pagina" not in st.session_state:
    st.session_state.ventas_pagina = 1

if "venta_producto_select" not in st.session_state:
    st.session_state.venta_producto_select = "Selecciona un producto..."

if "venta_cliente_select" not in st.session_state:
    st.session_state.venta_cliente_select = "Sin cliente"

if "reset_venta_form" not in st.session_state:
    st.session_state.reset_venta_form = False


def pedir_reset_venta():
    st.session_state.reset_venta_form = True


if st.session_state.reset_venta_form:
    st.session_state.venta_producto_select = "Selecciona un producto..."
    st.session_state.venta_cliente_select = "Sin cliente"
    st.session_state.reset_venta_form = False
    st.session_state.ventas_reset_counter += 1

reset_id = st.session_state.ventas_reset_counter

# ===== ESTILOS =====
st.markdown("""
<style>
.stApp {
    background:
        radial-gradient(circle at top left, rgba(59,130,246,0.10), transparent 22%),
        radial-gradient(circle at top right, rgba(168,85,247,0.08), transparent 18%),
        linear-gradient(180deg, #070b14 0%, #0b1120 45%, #0e1526 100%);
}

section[data-testid="stSidebar"] {
    width: 320px !important;
    min-width: 320px !important;
    border-right: 1px solid rgba(255,255,255,0.06);
    background:
        radial-gradient(circle at top left, rgba(59,130,246,0.18), transparent 28%),
        radial-gradient(circle at bottom left, rgba(34,211,238,0.10), transparent 25%),
        linear-gradient(180deg, #09111f 0%, #0d1424 50%, #101827 100%);
}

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

.sale-highlight,
.filter-highlight,
.history-highlight {
    display: flex;
    align-items: center;
    gap: 14px;
    padding: 1rem 1.2rem;
    border-radius: 18px;
    border: 1px solid rgba(255,255,255,0.07);
    margin-top: 1.5rem;
    margin-bottom: 0.8rem;
}

.sale-highlight {
    background:
        radial-gradient(circle at top right, rgba(34,211,238,0.12), transparent 30%),
        radial-gradient(circle at bottom left, rgba(168,85,247,0.10), transparent 30%),
        linear-gradient(135deg, rgba(15,23,42,0.85) 0%, rgba(17,24,39,0.95) 100%);
    box-shadow: 0 10px 28px rgba(0,0,0,0.25);
}

.filter-highlight {
    background:
        radial-gradient(circle at top right, rgba(168,85,247,0.10), transparent 28%),
        radial-gradient(circle at bottom left, rgba(34,211,238,0.08), transparent 28%),
        linear-gradient(135deg, rgba(10,18,32,0.84), rgba(15,23,42,0.94));
}

.history-highlight {
    background:
        radial-gradient(circle at top right, rgba(34,211,238,0.08), transparent 28%),
        radial-gradient(circle at bottom left, rgba(59,130,246,0.08), transparent 28%),
        linear-gradient(135deg, rgba(10,18,32,0.84), rgba(15,23,42,0.94));
}

.sale-icon,
.filter-icon,
.history-icon {
    font-size: 1.8rem;
}

.sale-title,
.filter-title,
.history-title {
    font-size: 1.3rem;
    font-weight: 800;
    color: #f8fafc;
    margin-bottom: 0.1rem;
}

.sale-subtitle,
.filter-subtitle,
.history-subtitle {
    font-size: 0.9rem;
    color: #cbd5e1;
    opacity: 0.82;
}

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

.sale-summary-box {
    margin-top: 1rem;
    margin-bottom: 1rem;
    padding: 1rem 1.1rem;
    border-radius: 18px;
    border: 1px solid rgba(255,255,255,0.07);
    background:
        radial-gradient(circle at top right, rgba(34,211,238,0.08), transparent 28%),
        radial-gradient(circle at bottom left, rgba(168,85,247,0.06), transparent 28%),
        linear-gradient(135deg, rgba(10,18,32,0.82), rgba(15,23,42,0.92));
    box-shadow: 0 8px 18px rgba(0,0,0,0.12);
}

.sale-summary-title {
    font-size: 1rem;
    font-weight: 800;
    color: #f8fafc;
    margin-bottom: 0.25rem;
}

.sale-summary-formula {
    color: #cbd5e1;
    font-size: 0.92rem;
    opacity: 0.9;
    margin-bottom: 0.6rem;
}

[data-testid="stMetric"] {
    background: rgba(255,255,255,0.025);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 16px;
    padding: 0.7rem 0.9rem;
}

[data-testid="stMetricLabel"] {
    color: #cbd5e1 !important;
}

[data-testid="stMetricValue"] {
    color: #f8fafc !important;
}

[data-testid="stDataFrame"] {
    border-radius: 14px;
    overflow: hidden;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="page-hero">
    <div class="page-title">🛒 Ventas</div>
    <div class="page-subtitle">Registra ventas, controla saldos y revisa el historial comercial.</div>
</div>
""", unsafe_allow_html=True)

def formato_clp(valor):
    return f"${valor:,.0f}".replace(",", ".")

conn = get_connection()

# ---------- KPIS ----------
total_ventas = conn.execute("""
    SELECT COUNT(*) AS total
    FROM ventas
""").fetchone()["total"]

monto_total = conn.execute("""
    SELECT COALESCE(SUM(total), 0) AS total
    FROM ventas
""").fetchone()["total"]

saldo_total = conn.execute("""
    SELECT COALESCE(SUM(saldo), 0) AS total
    FROM ventas
""").fetchone()["total"]

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">VENTAS REGISTRADAS</div>
        <div class="kpi-value">{total_ventas}</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">MONTO TOTAL</div>
        <div class="kpi-value">{formato_clp(monto_total)}</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">SALDO PENDIENTE</div>
        <div class="kpi-value">{formato_clp(saldo_total)}</div>
    </div>
    """, unsafe_allow_html=True)

# ---------- DATOS FORMULARIO ----------
productos = conn.execute(
    "SELECT * FROM productos WHERE stock > 0 AND activo = 1 ORDER BY nombre"
).fetchall()

clientes = conn.execute(
    "SELECT * FROM clientes WHERE activo = 1 ORDER BY nombre"
).fetchall()

# ---------- REGISTRAR VENTA ----------
st.markdown("""
<div class="sale-highlight">
    <div class="sale-icon">🚀</div>
    <div>
        <div class="sale-title">Registrar nueva venta</div>
        <div class="sale-subtitle">Ingresa una venta nueva y revisa el cálculo antes de guardarla.</div>
    </div>
</div>
""", unsafe_allow_html=True)

with st.expander("🚀 Registrar nueva venta", expanded=True):
    if not productos:
        st.warning("No hay productos con stock disponible para registrar nuevas ventas.")
    else:
        opciones_productos = {"Selecciona un producto...": None}
        opciones_productos.update({
            f"{p['nombre']} (Stock: {p['stock']})": p for p in productos
        })

        seleccion_producto = st.selectbox(
            "Selecciona un producto",
            list(opciones_productos.keys()),
            key="venta_producto_select"
        )
        producto = opciones_productos[seleccion_producto]

        opciones_clientes = {"Sin cliente": None}
        for c in clientes:
            opciones_clientes[f"{c['nombre']} - {c['telefono']}"] = c

        seleccion_cliente = st.selectbox(
            "Selecciona un cliente",
            list(opciones_clientes.keys()),
            key="venta_cliente_select"
        )
        cliente = opciones_clientes[seleccion_cliente]

        cantidad = st.number_input(
            "Cantidad a vender",
            min_value=1,
            step=1,
            value=1,
            key=f"venta_cantidad_{reset_id}"
        )

        abonado = st.number_input(
            "Monto abonado",
            min_value=0.0,
            step=100.0,
            value=0.0,
            key=f"venta_abonado_{reset_id}"
        )

        st.caption(f"💰 Abonado actual: {formato_clp(abonado)}")

        if producto is None:
            st.info("Selecciona un producto para cargar el cálculo de la venta.")
        else:
            precio_venta = producto["precio_venta"]
            precio_compra = producto["precio_compra"]

            total_preview = cantidad * precio_venta
            costo_total_preview = cantidad * precio_compra
            ganancia_preview = total_preview - costo_total_preview
            saldo_preview = max(total_preview - abonado, 0)

            st.markdown("""
            <div class="sale-summary-box">
                <div class="sale-summary-title">🧾 Resumen de la venta</div>
            </div>
            """, unsafe_allow_html=True)

            st.caption(
                f"Precio unitario: {formato_clp(precio_venta)} × "
                f"Cantidad: {cantidad} = Total: {formato_clp(total_preview)}"
            )

            res1, res2, res3 = st.columns(3)
            with res1:
                st.metric("Total de la venta", formato_clp(total_preview))
            with res2:
                st.metric("Abonado", formato_clp(abonado))
            with res3:
                st.metric("Saldo pendiente", formato_clp(saldo_preview))

            det1, det2 = st.columns(2)
            with det1:
                st.metric("Costo total", formato_clp(costo_total_preview))
            with det2:
                st.metric("Ganancia estimada", formato_clp(ganancia_preview))

            col_btn_1, col_btn_2 = st.columns([1, 2])

            with col_btn_1:
                st.button(
                    "Limpiar venta",
                    key="limpiar_venta_btn",
                    on_click=pedir_reset_venta
                )

            with col_btn_2:
                registrar = st.button(
                    "💰 Registrar venta",
                    key="registrar_venta_btn",
                    use_container_width=True
                )

            if registrar:
                if cantidad > producto["stock"]:
                    st.error("No hay suficiente stock.")
                else:
                    total = cantidad * precio_venta
                    costo_total = cantidad * precio_compra
                    ganancia = total - costo_total
                    saldo = total - abonado

                    if abonado > total:
                        st.error("El abono no puede ser mayor al total.")
                    else:
                        cliente_id = cliente["id"] if cliente else None

                        conn.execute("""
                            INSERT INTO ventas (
                                cliente_id,
                                producto_id,
                                cantidad,
                                precio_unitario,
                                costo_unitario,
                                total,
                                costo_total,
                                ganancia,
                                abonado,
                                saldo,
                                fecha
                            )
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                            cliente_id,
                            producto["id"],
                            cantidad,
                            precio_venta,
                            precio_compra,
                            total,
                            costo_total,
                            ganancia,
                            abonado,
                            saldo,
                            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        ))

                        nuevo_stock = producto["stock"] - cantidad
                        conn.execute("""
                            UPDATE productos
                            SET stock = ?
                            WHERE id = ?
                        """, (nuevo_stock, producto["id"]))

                        conn.commit()
                        pedir_reset_venta()
                        st.success("Venta registrada correctamente.")
                        st.rerun()

# ---------- FILTROS ----------
st.markdown("""
<div class="filter-highlight">
    <div class="filter-icon">🔎</div>
    <div>
        <div class="filter-title">Filtrar historial de ventas</div>
        <div class="filter-subtitle">Consulta ventas por rango de fecha, cliente o producto.</div>
    </div>
</div>
""", unsafe_allow_html=True)

with st.expander("🔎 Filtrar historial de ventas", expanded=False):
    colf1, colf2 = st.columns(2)
    with colf1:
        fecha_desde = st.date_input("Fecha desde", value=None, key=f"filtro_fecha_desde_{reset_id}")
    with colf2:
        fecha_hasta = st.date_input("Fecha hasta", value=None, key=f"filtro_fecha_hasta_{reset_id}")

    clientes_filtro = conn.execute("SELECT * FROM clientes ORDER BY nombre").fetchall()
    productos_filtro = conn.execute(
        "SELECT * FROM productos WHERE activo = 1 ORDER BY nombre"
    ).fetchall()

    opciones_clientes_filtro = ["Todos"] + [c["nombre"] for c in clientes_filtro]
    cliente_filtro = st.selectbox(
        "Filtrar por cliente",
        opciones_clientes_filtro,
        index=0,
        key=f"filtro_cliente_{reset_id}"
    )

    opciones_productos_filtro = ["Todos"] + [p["nombre"] for p in productos_filtro]
    producto_filtro = st.selectbox(
        "Filtrar por producto",
        opciones_productos_filtro,
        index=0,
        key=f"filtro_producto_{reset_id}"
    )

    if st.button("Limpiar filtros", key="limpiar_filtros_ventas"):
        st.session_state.ventas_reset_counter += 1
        st.session_state.ventas_pagina = 1
        st.rerun()

filtros_actuales = (
    str(fecha_desde),
    str(fecha_hasta),
    cliente_filtro,
    producto_filtro
)

if "ventas_filtros_previos" not in st.session_state:
    st.session_state.ventas_filtros_previos = filtros_actuales

if filtros_actuales != st.session_state.ventas_filtros_previos:
    st.session_state.ventas_pagina = 1
    st.session_state.ventas_filtros_previos = filtros_actuales

# ---------- CONSULTA DINÁMICA CON PAGINACIÓN ----------
query_base = """
    FROM ventas v
    LEFT JOIN clientes c ON v.cliente_id = c.id
    JOIN productos p ON v.producto_id = p.id
    WHERE 1=1
"""

params = []

if fecha_desde:
    query_base += " AND date(v.fecha) >= ?"
    params.append(str(fecha_desde))

if fecha_hasta:
    query_base += " AND date(v.fecha) <= ?"
    params.append(str(fecha_hasta))

if cliente_filtro != "Todos":
    query_base += " AND c.nombre = ?"
    params.append(cliente_filtro)

if producto_filtro != "Todos":
    query_base += " AND p.nombre = ?"
    params.append(producto_filtro)

query_count = "SELECT COUNT(*) AS total " + query_base
total_registros = conn.execute(query_count, params).fetchone()["total"]

registros_por_pagina = 15
total_paginas = max(1, (total_registros + registros_por_pagina - 1) // registros_por_pagina)

if st.session_state.ventas_pagina > total_paginas:
    st.session_state.ventas_pagina = total_paginas

if st.session_state.ventas_pagina < 1:
    st.session_state.ventas_pagina = 1

offset = (st.session_state.ventas_pagina - 1) * registros_por_pagina

query_datos = """
    SELECT
        v.id,
        COALESCE(c.nombre, 'Sin cliente') AS cliente,
        p.nombre AS producto,
        v.cantidad,
        v.total,
        v.abonado,
        v.saldo,
        v.ganancia,
        v.fecha
""" + query_base + """
    ORDER BY v.id DESC
    LIMIT ? OFFSET ?
"""

ventas = conn.execute(
    query_datos,
    params + [registros_por_pagina, offset]
).fetchall()

conn.close()

# ---------- HISTORIAL ----------
st.markdown("""
<div class="history-highlight">
    <div class="history-icon">📄</div>
    <div>
        <div class="history-title">Historial de ventas</div>
        <div class="history-subtitle">Revisa las ventas registradas y sus saldos.</div>
    </div>
</div>
""", unsafe_allow_html=True)

with st.expander("📄 Historial de ventas", expanded=True):
    st.caption(
        f"Mostrando {len(ventas)} de {total_registros} registro(s) · "
        f"Página {st.session_state.ventas_pagina} de {total_paginas}"
    )

    df_ventas = pd.DataFrame(ventas, columns=[
        "ID", "Cliente", "Producto", "Cantidad",
        "Total", "Abonado", "Saldo", "Ganancia", "Fecha"
    ])

    if not df_ventas.empty:
        df_ventas["Total"] = df_ventas["Total"].apply(formato_clp)
        df_ventas["Abonado"] = df_ventas["Abonado"].apply(formato_clp)
        df_ventas["Saldo"] = df_ventas["Saldo"].apply(formato_clp)
        df_ventas["Ganancia"] = df_ventas["Ganancia"].apply(formato_clp)

        st.dataframe(df_ventas, use_container_width=True, hide_index=True)
    else:
        st.info("No hay ventas que coincidan con los filtros.")

    nav1, nav2, nav3 = st.columns([1, 2, 1])

    with nav1:
        if st.button("⬅️ Anterior", key="ventas_anterior", use_container_width=True):
            if st.session_state.ventas_pagina > 1:
                st.session_state.ventas_pagina -= 1
                st.rerun()

    with nav2:
        st.markdown(
            f"<div style='text-align:center; padding-top:0.45rem; color:#cbd5e1;'>"
            f"Página <strong>{st.session_state.ventas_pagina}</strong> de <strong>{total_paginas}</strong>"
            f"</div>",
            unsafe_allow_html=True
        )

    with nav3:
        if st.button("Siguiente ➡️", key="ventas_siguiente", use_container_width=True):
            if st.session_state.ventas_pagina < total_paginas:
                st.session_state.ventas_pagina += 1
                st.rerun()