from auth import require_login, render_sidebar_user
require_login()
render_sidebar_user()

import streamlit as st
import pandas as pd
import altair as alt
from database import get_connection

st.set_page_config(
    page_title="Resumen | Fire Boss",
    page_icon="🔥",
    layout="wide"
)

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

/* ===== CONTENEDORES DE GRÁFICOS ===== */
.chart-box {
    padding: 1rem 1rem 0.6rem 1rem;
    border-radius: 20px;
    background: rgba(255,255,255,0.02);
    border: 1px solid rgba(255,255,255,0.06);
    box-shadow: 0 8px 18px rgba(0,0,0,0.10);
    margin-bottom: 1rem;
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
    <div class="page-title">📊 Resumen del negocio</div>
    <div class="page-subtitle">Consulta indicadores clave, productos más vendidos y evolución diaria de ventas.</div>
</div>
""", unsafe_allow_html=True)

conn = get_connection()

def formato_clp(valor):
    return f"${valor:,.0f}".replace(",", ".")

# ===== COLORES DE GRÁFICOS =====
COLOR_BARRAS = "#22d3ee"   # cian/turquesa
COLOR_LINEA = "#8b5cf6"    # violeta elegante
COLOR_TEXTO = "#e2e8f0"
COLOR_GRID = "#334155"

# ---------- KPIS PRINCIPALES ----------
ventas_total = conn.execute("""
    SELECT COALESCE(SUM(total), 0) FROM ventas
""").fetchone()[0]

ganancia_total = conn.execute("""
    SELECT COALESCE(SUM(ganancia), 0) FROM ventas
""").fetchone()[0]

saldo_total = conn.execute("""
    SELECT COALESCE(SUM(saldo), 0) FROM ventas
""").fetchone()[0]

productos = conn.execute("""
    SELECT COUNT(*) FROM productos WHERE activo = 1
""").fetchone()[0]

stock_total = conn.execute("""
    SELECT COALESCE(SUM(stock), 0) FROM productos WHERE activo = 1
""").fetchone()[0]

clientes = conn.execute("""
    SELECT COUNT(*) FROM clientes
""").fetchone()[0]

# ---------- MOSTRAR KPIS ----------
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">VENTAS TOTALES</div>
        <div class="kpi-value">{formato_clp(ventas_total)}</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">PRODUCTOS ACTIVOS</div>
        <div class="kpi-value">{productos}</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">GANANCIA TOTAL</div>
        <div class="kpi-value">{formato_clp(ganancia_total)}</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">STOCK TOTAL</div>
        <div class="kpi-value">{stock_total}</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">SALDO PENDIENTE</div>
        <div class="kpi-value">{formato_clp(saldo_total)}</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">CLIENTES</div>
        <div class="kpi-value">{clientes}</div>
    </div>
    """, unsafe_allow_html=True)

# ---------- TOP PRODUCTOS ----------
st.markdown("""
<div class="form-highlight">
    <div class="form-icon">🏆</div>
    <div>
        <div class="form-title">Productos más vendidos</div>
        <div class="form-subtitle">Top 5 productos según cantidad vendida.</div>
    </div>
</div>
""", unsafe_allow_html=True)

top_productos = conn.execute("""
    SELECT p.nombre, SUM(v.cantidad) as total_vendido
    FROM ventas v
    JOIN productos p ON v.producto_id = p.id
    GROUP BY p.nombre
    ORDER BY total_vendido DESC
    LIMIT 5
""").fetchall()

df_top = pd.DataFrame(top_productos, columns=["Producto", "Cantidad vendida"])

if not df_top.empty:
    df_top["Producto"] = df_top["Producto"].astype(str).str.upper()

    col_g1, col_g2 = st.columns([1.1, 1.9])

    with col_g1:
        st.dataframe(df_top, use_container_width=True, hide_index=True)

    with col_g2:
        st.markdown('<div class="chart-box">', unsafe_allow_html=True)

        chart_top = alt.Chart(df_top).mark_bar(
            cornerRadiusTopLeft=8,
            cornerRadiusTopRight=8,
            color=COLOR_BARRAS
        ).encode(
            x=alt.X(
                "Producto:N",
                sort="-y",
                axis=alt.Axis(
                    title=None,
                    labelAngle=-20,
                    labelColor=COLOR_TEXTO,
                    domainColor=COLOR_GRID,
                    tickColor=COLOR_GRID
                )
            ),
            y=alt.Y(
                "Cantidad vendida:Q",
                axis=alt.Axis(
                    title=None,
                    labelColor=COLOR_TEXTO,
                    gridColor=COLOR_GRID,
                    domainColor=COLOR_GRID,
                    tickColor=COLOR_GRID
                )
            ),
            tooltip=["Producto", "Cantidad vendida"]
        ).properties(
            height=320
        ).configure_view(
            strokeOpacity=0
        ).configure(
            background="transparent"
        )

        st.altair_chart(chart_top, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
else:
    st.info("Aún no hay ventas.")

# ---------- VENTAS POR DÍA ----------
st.markdown("""
<div class="list-highlight">
    <div class="list-icon">📅</div>
    <div>
        <div class="list-title">Ventas por día</div>
        <div class="list-subtitle">Visualiza la evolución diaria del monto vendido.</div>
    </div>
</div>
""", unsafe_allow_html=True)

ventas_dia = conn.execute("""
    SELECT date(fecha) as dia, SUM(total) as total
    FROM ventas
    GROUP BY dia
    ORDER BY dia
""").fetchall()

df_dia = pd.DataFrame(ventas_dia, columns=["Fecha", "Ventas"])

if not df_dia.empty:
    df_dia["FechaReal"] = pd.to_datetime(df_dia["Fecha"])
    df_dia["Fecha"] = df_dia["FechaReal"].dt.strftime("%d-%m-%Y")

    col_v1, col_v2 = st.columns([2, 1])

    with col_v1:
        st.markdown('<div class="chart-box">', unsafe_allow_html=True)

        chart_linea = alt.Chart(df_dia).mark_line(
            color=COLOR_LINEA,
            strokeWidth=3,
            point=alt.OverlayMarkDef(size=70, color=COLOR_BARRAS, filled=True)
        ).encode(
            x=alt.X(
                "FechaReal:T",
                axis=alt.Axis(
                    title=None,
                    format="%d-%m-%Y",
                    labelAngle=-20,
                    labelColor=COLOR_TEXTO,
                    domainColor=COLOR_GRID,
                    tickColor=COLOR_GRID
                )
            ),
            y=alt.Y(
                "Ventas:Q",
                axis=alt.Axis(
                    title=None,
                    labelColor=COLOR_TEXTO,
                    gridColor=COLOR_GRID,
                    domainColor=COLOR_GRID,
                    tickColor=COLOR_GRID
                )
            ),
            tooltip=[
                alt.Tooltip("Fecha:N", title="Fecha"),
                alt.Tooltip("Ventas:Q", title="Ventas", format=",.0f")
            ]
        ).properties(
            height=320
        ).configure_view(
            strokeOpacity=0
        ).configure(
            background="transparent"
        )

        st.altair_chart(chart_linea, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col_v2:
        df_tabla = df_dia[["Fecha", "Ventas"]].copy()
        df_tabla["Ventas"] = df_tabla["Ventas"].apply(formato_clp)
        st.dataframe(df_tabla, use_container_width=True, hide_index=True)
else:
    st.info("Sin datos aún.")

conn.close()