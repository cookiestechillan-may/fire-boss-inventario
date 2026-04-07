from auth import require_login, render_sidebar_user
import streamlit as st
import pandas as pd
from database import get_connection

require_login()
render_sidebar_user()

st.set_page_config(
    page_title="Productos | Fire Boss",
    page_icon="🔥",
    layout="wide"
)

# ===== ESTADO =====
if "gestion_producto_select" not in st.session_state:
    st.session_state.gestion_producto_select = "Selecciona un producto..."

if "reactivar_producto_select" not in st.session_state:
    st.session_state.reactivar_producto_select = "Selecciona un producto..."

if "reset_gestion_producto" not in st.session_state:
    st.session_state.reset_gestion_producto = False

if "reset_reactivar_producto" not in st.session_state:
    st.session_state.reset_reactivar_producto = False

if "productos_pagina" not in st.session_state:
    st.session_state.productos_pagina = 1

if "productos_busqueda_previa" not in st.session_state:
    st.session_state.productos_busqueda_previa = ""


def pedir_reset_gestion_producto():
    st.session_state.reset_gestion_producto = True


def pedir_reset_reactivar_producto():
    st.session_state.reset_reactivar_producto = True


# aplicar reset al inicio del render, antes de crear widgets
if st.session_state.reset_gestion_producto:
    st.session_state.gestion_producto_select = "Selecciona un producto..."
    st.session_state.reset_gestion_producto = False

if st.session_state.reset_reactivar_producto:
    st.session_state.reactivar_producto_select = "Selecciona un producto..."
    st.session_state.reset_reactivar_producto = False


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
    <div class="page-title">📦 Productos</div>
    <div class="page-subtitle">Ingresa y gestiona tus productos.</div>
</div>
""", unsafe_allow_html=True)

conn = get_connection()

# ---------- KPIS ----------
total_activos = conn.execute("""
    SELECT COUNT(*) AS total
    FROM productos
    WHERE activo = 1
""").fetchone()["total"]

total_inactivos = conn.execute("""
    SELECT COUNT(*) AS total
    FROM productos
    WHERE activo = 0
""").fetchone()["total"]

stock_bajo = conn.execute("""
    SELECT COUNT(*) AS total
    FROM productos
    WHERE activo = 1 AND stock <= 5
""").fetchone()["total"]

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">PRODUCTOS ACTIVOS</div>
        <div class="kpi-value">{total_activos}</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">PRODUCTOS DESACTIVADOS</div>
        <div class="kpi-value">{total_inactivos}</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">STOCK BAJO</div>
        <div class="kpi-value">{stock_bajo}</div>
    </div>
    """, unsafe_allow_html=True)

# ---------- REGISTRAR ----------
st.markdown("""
<div class="form-highlight">
    <div class="form-icon">🚀</div>
    <div>
        <div class="form-title">Registrar nuevo producto</div>
        <div class="form-subtitle">Agrega productos al inventario de forma rápida y segura</div>
    </div>
</div>
""", unsafe_allow_html=True)

with st.expander("🚀 Registrar nuevo producto", expanded=True):
    with st.form("form_producto", clear_on_submit=True):
        nombre = st.text_input("Nombre")
        categoria = st.text_input("Categoría")
        stock = st.number_input("Stock", min_value=0, step=1)
        precio_compra = st.number_input("Precio compra", min_value=0.0, step=100.0)
        precio_venta = st.number_input("Precio venta", min_value=0.0, step=100.0)

        guardar = st.form_submit_button("💾 Guardar producto")

        if guardar:
            nombre_limpio = nombre.strip().upper()
            categoria_limpia = categoria.strip().upper()

            if nombre_limpio == "":
                st.error("El nombre no puede estar vacío.")
            else:
                producto_existente = conn.execute("""
                    SELECT * FROM productos
                    WHERE nombre = ? AND activo = 1
                """, (nombre_limpio,)).fetchone()

                if producto_existente:
                    st.warning("Ese producto ya existe.")
                else:
                    conn.execute("""
                        INSERT INTO productos (nombre, categoria, stock, precio_compra, precio_venta)
                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        nombre_limpio,
                        categoria_limpia,
                        stock,
                        precio_compra,
                        precio_venta
                    ))
                    conn.commit()
                    st.success("Producto guardado correctamente.")
                    st.rerun()

# ---------- MIS PRODUCTOS ----------
st.markdown("""
<div class="list-highlight">
    <div class="list-icon">📦</div>
    <div>
        <div class="list-title">Mis productos</div>
        <div class="list-subtitle">Consulta y filtra los productos activos del inventario</div>
    </div>
</div>
""", unsafe_allow_html=True)

with st.expander("📦 Mis productos", expanded=True):
    busqueda = st.text_input("Buscar producto", key="buscar_producto_input")

    busqueda_actual = busqueda.strip().upper()
    if busqueda_actual != st.session_state.productos_busqueda_previa:
        st.session_state.productos_pagina = 1
        st.session_state.productos_busqueda_previa = busqueda_actual

    query_base = """
        FROM productos
        WHERE activo = 1
    """
    params = []

    if busqueda_actual:
        query_base += " AND nombre LIKE ?"
        params.append(f"%{busqueda_actual}%")

    query_count = "SELECT COUNT(*) AS total " + query_base
    total_registros = conn.execute(query_count, params).fetchone()["total"]

    registros_por_pagina = 15
    total_paginas = max(1, (total_registros + registros_por_pagina - 1) // registros_por_pagina)

    if st.session_state.productos_pagina > total_paginas:
        st.session_state.productos_pagina = total_paginas

    if st.session_state.productos_pagina < 1:
        st.session_state.productos_pagina = 1

    offset = (st.session_state.productos_pagina - 1) * registros_por_pagina

    query_datos = """
        SELECT *
    """ + query_base + """
        ORDER BY id DESC
        LIMIT ? OFFSET ?
    """

    productos_paginados = conn.execute(
        query_datos,
        params + [registros_por_pagina, offset]
    ).fetchall()

    st.caption(
        f"Mostrando {len(productos_paginados)} de {total_registros} producto(s) · "
        f"Página {st.session_state.productos_pagina} de {total_paginas}"
    )

    df = pd.DataFrame(productos_paginados, columns=[
        "ID", "Nombre", "Categoría", "Stock",
        "Precio Compra", "Precio Venta", "Activo"
    ])

    if not df.empty:
        df = df.drop(columns=["Activo"])
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("No se encontraron productos activos.")

    nav1, nav2, nav3 = st.columns([1, 2, 1])

    with nav1:
        if st.button("⬅️ Anterior", key="productos_anterior", use_container_width=True):
            if st.session_state.productos_pagina > 1:
                st.session_state.productos_pagina -= 1
                st.rerun()

    with nav2:
        st.markdown(
            f"<div style='text-align:center; padding-top:0.45rem; color:#cbd5e1;'>"
            f"Página <strong>{st.session_state.productos_pagina}</strong> de <strong>{total_paginas}</strong>"
            f"</div>",
            unsafe_allow_html=True
        )

    with nav3:
        if st.button("Siguiente ➡️", key="productos_siguiente", use_container_width=True):
            if st.session_state.productos_pagina < total_paginas:
                st.session_state.productos_pagina += 1
                st.rerun()

# ---------- GESTIONAR ----------
st.markdown("""
<div class="manage-highlight">
    <div class="manage-icon">🛠️</div>
    <div>
        <div class="manage-title">Gestionar producto</div>
        <div class="manage-subtitle">Edita el nombre, ajusta el stock y mantén actualizado tu inventario</div>
    </div>
</div>
""", unsafe_allow_html=True)

with st.expander("🛠️ Gestionar producto", expanded=False):
    productos_gestion = conn.execute("""
        SELECT * FROM productos
        WHERE activo = 1
        ORDER BY id DESC
    """).fetchall()

    if productos_gestion:
        opciones = {"Selecciona un producto...": None}
        opciones.update({f"{p['id']} - {p['nombre']}": p for p in productos_gestion})

        seleccion = st.selectbox(
            "Selecciona un producto",
            list(opciones.keys()),
            key="gestion_producto_select"
        )

        producto = opciones[seleccion]

        st.button(
            "Limpiar selección",
            key="limpiar_gestion_producto",
            on_click=pedir_reset_gestion_producto
        )

        if producto is None:
            st.info("Selecciona un producto para cargar sus datos.")
        else:
            nuevo_nombre = st.text_input("Nombre", value=producto["nombre"])
            nueva_categoria = st.text_input("Categoría", value=producto["categoria"] or "")
            nuevo_stock = st.number_input("Stock", min_value=0, step=1, value=producto["stock"])
            nuevo_precio_compra = st.number_input(
                "Precio compra",
                min_value=0.0,
                step=100.0,
                value=float(producto["precio_compra"])
            )
            nuevo_precio_venta = st.number_input(
                "Precio venta",
                min_value=0.0,
                step=100.0,
                value=float(producto["precio_venta"])
            )

            colu1, colu2 = st.columns(2)

            with colu1:
                actualizar = st.button("Actualizar producto", key="actualizar_producto_btn")

            with colu2:
                desactivar = st.button("Desactivar producto", key="desactivar_producto_btn")

            if actualizar:
                nuevo_nombre_limpio = nuevo_nombre.strip().upper()
                nueva_categoria_limpia = nueva_categoria.strip().upper()

                if nuevo_nombre_limpio == "":
                    st.error("El nombre no puede estar vacío.")
                else:
                    conn.execute("""
                        UPDATE productos
                        SET nombre = ?, categoria = ?, stock = ?, precio_compra = ?, precio_venta = ?
                        WHERE id = ?
                    """, (
                        nuevo_nombre_limpio,
                        nueva_categoria_limpia,
                        nuevo_stock,
                        nuevo_precio_compra,
                        nuevo_precio_venta,
                        producto["id"]
                    ))
                    conn.commit()
                    pedir_reset_gestion_producto()
                    st.success("Producto actualizado correctamente.")
                    st.rerun()

            if desactivar:
                conn.execute("""
                    UPDATE productos
                    SET activo = 0
                    WHERE id = ?
                """, (producto["id"],))
                conn.commit()
                pedir_reset_gestion_producto()
                st.success("Producto desactivado correctamente.")
                st.rerun()
    else:
        st.info("No hay productos activos para editar.")

st.divider()

# ---------- DESACTIVADOS ----------
st.markdown("""
<div class="inactive-highlight">
    <div class="inactive-icon">🗑️</div>
    <div>
        <div class="inactive-title">Productos desactivados</div>
        <div class="inactive-subtitle">Revisa y reactiva productos cuando vuelvan a estar disponibles</div>
    </div>
</div>
""", unsafe_allow_html=True)

with st.expander("🗑️ Productos desactivados", expanded=False):
    productos_desactivados = conn.execute("""
        SELECT * FROM productos
        WHERE activo = 0
        ORDER BY id DESC
    """).fetchall()

    df_inactivos = pd.DataFrame(productos_desactivados, columns=[
        "ID", "Nombre", "Categoría", "Stock",
        "Precio Compra", "Precio Venta", "Activo"
    ])

    if not df_inactivos.empty:
        df_inactivos = df_inactivos.drop(columns=["Activo"])
        st.dataframe(df_inactivos, use_container_width=True, hide_index=True)

        opciones_inactivos = {"Selecciona un producto...": None}
        opciones_inactivos.update({
            f"{p['id']} - {p['nombre']}": p for p in productos_desactivados
        })

        seleccion_inactivo = st.selectbox(
            "Selecciona un producto desactivado para reactivar",
            list(opciones_inactivos.keys()),
            key="reactivar_producto_select"
        )

        producto_inactivo = opciones_inactivos[seleccion_inactivo]

        st.button(
            "Limpiar selección",
            key="limpiar_reactivar_producto",
            on_click=pedir_reset_reactivar_producto
        )

        if producto_inactivo is not None:
            if st.button("Reactivar producto", key="reactivar_producto_btn"):
                conn.execute("""
                    UPDATE productos
                    SET activo = 1
                    WHERE id = ?
                """, (producto_inactivo["id"],))
                conn.commit()
                pedir_reset_reactivar_producto()
                st.success("Producto reactivado correctamente.")
                st.rerun()
        else:
            st.info("Selecciona un producto desactivado para reactivarlo.")
    else:
        st.info("No hay productos desactivados.")

conn.close()