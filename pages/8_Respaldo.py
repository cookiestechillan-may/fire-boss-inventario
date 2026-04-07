from auth import require_login, render_sidebar_user

require_login()
render_sidebar_user()

import streamlit as st
import pandas as pd
from io import BytesIO
from pathlib import Path
from datetime import datetime
from database import get_connection
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

st.set_page_config(
    page_title="Respaldo | Fire Boss",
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

/* ===== TARJETAS ===== */
.info-card,
.file-card,
.download-card {
    padding: 1rem 1.2rem;
    border-radius: 18px;
    background:
        radial-gradient(circle at top right, rgba(34,211,238,0.06), transparent 26%),
        linear-gradient(135deg, rgba(10,18,32,0.84), rgba(15,23,42,0.94));
    border: 1px solid rgba(255,255,255,0.07);
    box-shadow: 0 8px 18px rgba(0,0,0,0.12);
    margin-bottom: 0.8rem;
    color: #dbe4f0;
    line-height: 1.6;
}

.file-card strong,
.info-card strong {
    color: #f8fafc;
}

.download-card-title {
    font-size: 1rem;
    font-weight: 800;
    color: #f8fafc;
    margin-bottom: 0.2rem;
}

.download-card-subtitle {
    font-size: 0.86rem;
    color: #cbd5e1;
    opacity: 0.82;
    line-height: 1.4;
}

/* ===== BOTONES ===== */
.stButton > button,
.stDownloadButton > button {
    border-radius: 12px !important;
    font-weight: 700 !important;
    width: 100%;
}

/* ===== ALERTAS ===== */
[data-testid="stSuccess"],
[data-testid="stInfo"],
[data-testid="stWarning"],
[data-testid="stError"] {
    border-radius: 14px;
}
</style>
""", unsafe_allow_html=True)

# ===== HERO =====
st.markdown("""
<div class="page-hero">
    <div class="page-title">📁 Exportar datos</div>
    <div class="page-subtitle">Descarga reportes en Excel y deja el respaldo técnico al final.</div>
</div>
""", unsafe_allow_html=True)

db_path = Path("inventario.db")

def dataframe_from_rows(rows):
    return pd.DataFrame([dict(r) for r in rows])

def df_productos(conn):
    rows = conn.execute("""
        SELECT
            id AS ID,
            nombre AS NOMBRE,
            categoria AS CATEGORIA,
            stock AS STOCK,
            precio_compra AS PRECIO_COMPRA,
            precio_venta AS PRECIO_VENTA,
            CASE WHEN activo = 1 THEN 'ACTIVO' ELSE 'INACTIVO' END AS ESTADO
        FROM productos
        ORDER BY id DESC
    """).fetchall()
    return dataframe_from_rows(rows)

def df_clientes(conn):
    rows = conn.execute("""
        SELECT
            id AS ID,
            nombre AS NOMBRE,
            telefono AS TELEFONO
        FROM clientes
        ORDER BY id DESC
    """).fetchall()
    return dataframe_from_rows(rows)

def df_ventas(conn):
    rows = conn.execute("""
        SELECT
            v.id AS VENTA_ID,
            COALESCE(c.nombre, 'SIN CLIENTE') AS CLIENTE,
            p.nombre AS PRODUCTO,
            v.cantidad AS CANTIDAD,
            v.precio_unitario AS PRECIO_UNITARIO,
            v.total AS TOTAL,
            v.abonado AS ABONADO,
            v.saldo AS SALDO,
            v.ganancia AS GANANCIA,
            v.fecha AS FECHA
        FROM ventas v
        LEFT JOIN clientes c ON v.cliente_id = c.id
        JOIN productos p ON v.producto_id = p.id
        ORDER BY v.id DESC
    """).fetchall()
    return dataframe_from_rows(rows)

def df_deudas_resumen(conn):
    rows = conn.execute("""
        SELECT
            COALESCE(c.nombre, 'SIN CLIENTE') AS CLIENTE,
            COALESCE(c.telefono, '-') AS TELEFONO,
            SUM(v.total) AS TOTAL_COMPRADO,
            SUM(v.abonado) AS TOTAL_ABONADO,
            SUM(v.saldo) AS TOTAL_DEUDA
        FROM ventas v
        LEFT JOIN clientes c ON v.cliente_id = c.id
        WHERE COALESCE(v.saldo, 0) > 0
        GROUP BY c.id, c.nombre, c.telefono
        ORDER BY TOTAL_DEUDA DESC
    """).fetchall()
    return dataframe_from_rows(rows)

def df_deudas_detalle(conn):
    rows = conn.execute("""
        SELECT
            v.id AS VENTA_ID,
            COALESCE(c.nombre, 'SIN CLIENTE') AS CLIENTE,
            COALESCE(c.telefono, '-') AS TELEFONO,
            p.nombre AS PRODUCTO,
            v.cantidad AS CANTIDAD,
            v.total AS TOTAL,
            COALESCE(v.abonado, 0) AS ABONADO,
            COALESCE(v.saldo, 0) AS SALDO,
            v.fecha AS FECHA
        FROM ventas v
        LEFT JOIN clientes c ON v.cliente_id = c.id
        JOIN productos p ON v.producto_id = p.id
        WHERE COALESCE(v.saldo, 0) > 0
        ORDER BY v.id DESC
    """).fetchall()
    return dataframe_from_rows(rows)

def df_abonos(conn):
    rows = conn.execute("""
        SELECT
            a.id AS ABONO_ID,
            a.venta_id AS VENTA_ID,
            COALESCE(c.nombre, 'SIN CLIENTE') AS CLIENTE,
            p.nombre AS PRODUCTO,
            v.total AS TOTAL_VENTA,
            (
                v.total - COALESCE(
                    SUM(a.monto) OVER (
                        PARTITION BY a.venta_id
                        ORDER BY a.fecha, a.id
                        ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
                    ),
                    0
                )
            ) AS SALDO_ANTES,
            a.monto AS MONTO_ABONADO,
            (
                v.total - COALESCE(
                    SUM(a.monto) OVER (
                        PARTITION BY a.venta_id
                        ORDER BY a.fecha, a.id
                        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
                    ),
                    0
                )
            ) AS SALDO_DESPUES,
            a.fecha AS FECHA
        FROM abonos a
        JOIN ventas v ON a.venta_id = v.id
        LEFT JOIN clientes c ON v.cliente_id = c.id
        JOIN productos p ON v.producto_id = p.id
        ORDER BY a.id DESC
    """).fetchall()
    return dataframe_from_rows(rows)

def df_stock(conn):
    rows = conn.execute("""
        SELECT
            m.id AS MOVIMIENTO_ID,
            p.nombre AS PRODUCTO,
            UPPER(m.tipo) AS TIPO,
            m.cantidad AS CANTIDAD,
            p.stock AS STOCK_ACTUAL,
            m.fecha AS FECHA
        FROM movimientos_stock m
        JOIN productos p ON m.producto_id = p.id
        ORDER BY m.id DESC
    """).fetchall()
    return dataframe_from_rows(rows)

def aplicar_estilo_hoja(ws, df):
    fill_header = PatternFill(fill_type="solid", fgColor="1F4E78")
    font_header = Font(color="FFFFFF", bold=True)
    align_center = Alignment(horizontal="center", vertical="center")
    thin_border = Border(
        left=Side(style="thin", color="D9E2F3"),
        right=Side(style="thin", color="D9E2F3"),
        top=Side(style="thin", color="D9E2F3"),
        bottom=Side(style="thin", color="D9E2F3"),
    )

    for cell in ws[1]:
        cell.fill = fill_header
        cell.font = font_header
        cell.alignment = align_center
        cell.border = thin_border

    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        for cell in row:
            cell.border = thin_border
            cell.alignment = Alignment(vertical="center")

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions

    for idx, col_name in enumerate(df.columns, start=1):
        max_length = len(str(col_name))
        for value in df.iloc[:, idx - 1].astype(str):
            if len(value) > max_length:
                max_length = len(value)
        adjusted_width = min(max_length + 2, 35)
        ws.column_dimensions[get_column_letter(idx)].width = adjusted_width

    ws.row_dimensions[1].height = 22

def excel_bytes_from_sheets(sheets: dict):
    output = BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        for sheet_name, df in sheets.items():
            df_to_save = df.copy()

            if df_to_save.empty:
                df_to_save = pd.DataFrame(columns=df.columns)

            safe_sheet_name = sheet_name[:31]
            df_to_save.to_excel(writer, sheet_name=safe_sheet_name, index=False)

            ws = writer.book[safe_sheet_name]
            aplicar_estilo_hoja(ws, df_to_save)

    output.seek(0)
    return output.getvalue()

conn = get_connection()

# ---------- KPIS ----------
if db_path.exists():
    tamaño_bytes = db_path.stat().st_size
    tamaño_kb = round(tamaño_bytes / 1024, 2)
else:
    tamaño_kb = 0

total_productos = conn.execute("SELECT COUNT(*) AS total FROM productos").fetchone()["total"]
total_ventas = conn.execute("SELECT COUNT(*) AS total FROM ventas").fetchone()["total"]
total_clientes = conn.execute("SELECT COUNT(*) AS total FROM clientes").fetchone()["total"]
total_abonos = conn.execute("SELECT COUNT(*) AS total FROM abonos").fetchone()["total"]

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">PRODUCTOS</div>
        <div class="kpi-value">{total_productos}</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">VENTAS</div>
        <div class="kpi-value">{total_ventas}</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">CLIENTES</div>
        <div class="kpi-value">{total_clientes}</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">ABONOS</div>
        <div class="kpi-value">{total_abonos}</div>
    </div>
    """, unsafe_allow_html=True)

# ---------- CARGAR DATOS ----------
productos_df = df_productos(conn)
clientes_df = df_clientes(conn)
ventas_df = df_ventas(conn)
deudas_resumen_df = df_deudas_resumen(conn)
deudas_detalle_df = df_deudas_detalle(conn)
abonos_df = df_abonos(conn)
stock_df = df_stock(conn)

conn.close()

# ---------- EXPORTAR TODO ----------
st.markdown("""
<div class="form-highlight">
    <div class="form-icon">📊</div>
    <div>
        <div class="form-title">Panorama completo</div>
        <div class="form-subtitle">Todo el negocio en un solo Excel.</div>
    </div>
</div>
""", unsafe_allow_html=True)

with st.expander("📊 Descargar panorama completo", expanded=True):
    st.markdown("""
    <div class="info-card">
        Incluye <strong>productos, clientes, ventas, deudas, abonos y stock</strong> en un solo archivo.
    </div>
    """, unsafe_allow_html=True)

    nombre_panorama = f"panorama_negocio_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"

    excel_total = excel_bytes_from_sheets({
        "PRODUCTOS": productos_df,
        "CLIENTES": clientes_df,
        "VENTAS": ventas_df,
        "DEUDAS_RESUMEN": deudas_resumen_df,
        "DEUDAS_DETALLE": deudas_detalle_df,
        "ABONOS": abonos_df,
        "STOCK": stock_df,
    })

    st.download_button(
        label="📥 Descargar Excel completo",
        data=excel_total,
        file_name=nombre_panorama,
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

# ---------- EXPORTAR POR TABLA ----------
st.markdown("""
<div class="list-highlight">
    <div class="list-icon">📄</div>
    <div>
        <div class="list-title">Exportes por sección</div>
        <div class="list-subtitle">Descarga solo la información que necesites.</div>
    </div>
</div>
""", unsafe_allow_html=True)

with st.expander("📄 Descargar tablas individuales", expanded=True):
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        <div class="download-card">
            <div class="download-card-title">📦 Productos</div>
            <div class="download-card-subtitle">Listado completo de productos y su estado actual.</div>
        </div>
        """, unsafe_allow_html=True)
        st.download_button(
            "Descargar Productos",
            data=excel_bytes_from_sheets({"PRODUCTOS": productos_df}),
            file_name=f"productos_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="dl_productos"
        )

        st.markdown("""
        <div class="download-card">
            <div class="download-card-title">👥 Clientes</div>
            <div class="download-card-subtitle">Base completa de clientes registrados.</div>
        </div>
        """, unsafe_allow_html=True)
        st.download_button(
            "Descargar Clientes",
            data=excel_bytes_from_sheets({"CLIENTES": clientes_df}),
            file_name=f"clientes_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="dl_clientes"
        )

        st.markdown("""
        <div class="download-card">
            <div class="download-card-title">🛒 Ventas</div>
            <div class="download-card-subtitle">Historial de ventas registradas en el sistema.</div>
        </div>
        """, unsafe_allow_html=True)
        st.download_button(
            "Descargar Ventas",
            data=excel_bytes_from_sheets({"VENTAS": ventas_df}),
            file_name=f"ventas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="dl_ventas"
        )

        st.markdown("""
        <div class="download-card">
            <div class="download-card-title">💳 Deudas resumen</div>
            <div class="download-card-subtitle">Resumen agrupado de deuda por cliente.</div>
        </div>
        """, unsafe_allow_html=True)
        st.download_button(
            "Descargar Deudas resumen",
            data=excel_bytes_from_sheets({"DEUDAS_RESUMEN": deudas_resumen_df}),
            file_name=f"deudas_resumen_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="dl_deudas_resumen"
        )

    with col2:
        st.markdown("""
        <div class="download-card">
            <div class="download-card-title">🧾 Deudas detalle</div>
            <div class="download-card-subtitle">Detalle de ventas pendientes por pagar.</div>
        </div>
        """, unsafe_allow_html=True)
        st.download_button(
            "Descargar Deudas detalle",
            data=excel_bytes_from_sheets({"DEUDAS_DETALLE": deudas_detalle_df}),
            file_name=f"deudas_detalle_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="dl_deudas_detalle"
        )

        st.markdown("""
        <div class="download-card">
            <div class="download-card-title">💰 Abonos</div>
            <div class="download-card-subtitle">Pagos registrados y evolución del saldo.</div>
        </div>
        """, unsafe_allow_html=True)
        st.download_button(
            "Descargar Abonos",
            data=excel_bytes_from_sheets({"ABONOS": abonos_df}),
            file_name=f"abonos_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="dl_abonos"
        )

        st.markdown("""
        <div class="download-card">
            <div class="download-card-title">📦 Stock</div>
            <div class="download-card-subtitle">Movimientos de stock y estado actual.</div>
        </div>
        """, unsafe_allow_html=True)
        st.download_button(
            "Descargar Stock",
            data=excel_bytes_from_sheets({"STOCK": stock_df}),
            file_name=f"stock_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="dl_stock"
        )

# ---------- RESPALDO TÉCNICO ----------
st.markdown("""
<div class="manage-highlight">
    <div class="manage-icon">💾</div>
    <div>
        <div class="manage-title">Respaldo técnico</div>
        <div class="manage-subtitle">Déjalo al final como copia completa del sistema.</div>
    </div>
</div>
""", unsafe_allow_html=True)

with st.expander("💾 Descargar base de datos", expanded=False):
    if db_path.exists():
        nombre_archivo = f"inventario_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"

        st.markdown(f"""
        <div class="file-card">
            <strong>Archivo:</strong> inventario.db<br>
            <strong>Tamaño:</strong> {tamaño_kb} KB<br>
            <strong>Nombre sugerido:</strong> {nombre_archivo}
        </div>
        """, unsafe_allow_html=True)

        with open(db_path, "rb") as file:
            st.download_button(
                label="📥 Descargar base de datos",
                data=file,
                file_name=nombre_archivo,
                mime="application/octet-stream"
            )

        st.info("Úsalo como copia técnica completa del sistema.")
    else:
        st.error("No se encontró la base de datos.")