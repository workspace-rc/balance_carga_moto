from pathlib import Path
import matplotlib.patches as patches
import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
from PIL import Image
import streamlit as st

st.set_page_config(page_title="Balance de Carga — Himalayan BS6", layout="wide")

BASE_NAMES = {
    "lat_babor": "lateral_izquierda",
    "lat_estribor": "lateral_derecha",
    "frente": "frente",
    "trasera": "trasera",
}
EXTENSIONES = [".png", ".jpg", ".jpeg", ".webp"]

MOTO_PESO_KG = 199.0
TANQUE_LITROS = 15.0
DENSIDAD_NAFTA_KG_L = 0.74

DEL_ANCHO_CM = 18.0
DEL_ALTO_CM = 28.0
DEL_LARGO_CM = 10.0

ZONAS = {
    "del_estribor": "Delantera Estribor 🟢 (18×28×10 cm)",
    "del_babor": "Delantera Babor 🔴 (18×28×10 cm)",
    "est_estribor_1": "Estribor 🟢 — Estanco 1 (5L)",
    "est_estribor_2": "Estribor 🟢 — Estanco 2 (5L)",
    "est_babor_1": "Babor 🔴 — Estanco 1 (5L)",
    "est_babor_2": "Babor 🔴 — Estanco 2 (5L)",
}

COLUMNAS_ZONA = [
    ("del_estribor", "Del 🟢"),
    ("del_babor", "Del 🔴"),
    ("est_estribor_1", "E1 🟢"),
    ("est_estribor_2", "E2 🟢"),
    ("est_babor_1", "B1 🔴"),
    ("est_babor_2", "B2 🔴"),
]


def _fila(llevar, item, gramos, zona_activa):
    return {
        "llevar": llevar,
        "item": item,
        "gramos": gramos,
        "del_estribor": zona_activa == "del_estribor",
        "del_babor": zona_activa == "del_babor",
        "est_estribor_1": zona_activa == "est_estribor_1",
        "est_estribor_2": zona_activa == "est_estribor_2",
        "est_babor_1": zona_activa == "est_babor_1",
        "est_babor_2": zona_activa == "est_babor_2",
    }


INVENTARIO_INICIAL = [
    # Alforja delantera ESTRIBOR 🟢
    _fila(True, "Agua", 0, "del_estribor"),
    _fila(True, "Botiquín", 0, "del_estribor"),
    _fila(True, "Toallas húmedas", 0, "del_estribor"),
    _fila(True, "Traje de lluvia", 0, "del_estribor"),
    _fila(True, "Guantes de lluvia", 0, "del_estribor"),
    _fila(True, "Aceite", 0, "del_estribor"),
    _fila(True, "Herramientas RE", 0, "del_estribor"),
    _fila(True, "Bolsas de basura", 0, "del_estribor"),
    _fila(True, "Velas", 0, "del_estribor"),
    # Alforja delantera BABOR 🔴
    _fila(True, "Crema Nivea", 0, "del_babor"),
    _fila(True, "Guantes extra", 0, "del_babor"),
    _fila(True, "Parches calientes", 0, "del_babor"),
    _fila(True, "Gadgets", 0, "del_babor"),
    _fila(True, "Anteojos", 0, "del_babor"),
    _fila(True, "Pastillero", 0, "del_babor"),
    _fila(True, "Kindle", 0, "del_babor"),
    _fila(True, "Cuaderno + bolígrafo", 0, "del_babor"),
    # Alforja ESTRIBOR 🟢 — Estanco 1
    _fila(True, "Jabón", 0, "est_estribor_1"),
    _fila(True, "Toalla", 0, "est_estribor_1"),
    _fila(True, "Neceser", 0, "est_estribor_1"),
    _fila(True, "Franelas de rodar (3)", 0, "est_estribor_1"),
    _fila(True, "Medias de rodar (2)", 0, "est_estribor_1"),
    _fila(True, "Chaleco North Face", 0, "est_estribor_1"),
    _fila(True, "Chaleco Adidas", 0, "est_estribor_1"),
    # Alforja ESTRIBOR 🟢 — Estanco 2
    _fila(True, "Polar Epic (con bolsa)", 0, "est_estribor_2"),
    _fila(True, "Pantalón primera piel (1)", 0, "est_estribor_2"),
    _fila(True, "Franela primera piel (2)", 0, "est_estribor_2"),
    _fila(True, "Alpargatas", 0, "est_estribor_2"),
    _fila(True, "Costurero", 0, "est_estribor_2"),
    _fila(True, "Crema Ratisalil", 0, "est_estribor_2"),
    # Alforja BABOR 🔴 — Estanco 1
    _fila(True, "Pantalón", 0, "est_babor_1"),
    _fila(True, "Franelas", 0, "est_babor_1"),
    _fila(True, "Interiores", 0, "est_babor_1"),
    _fila(True, "Medias", 0, "est_babor_1"),
    _fila(True, "Pijama", 0, "est_babor_1"),
    _fila(True, "Zapatos Quechua", 0, "est_babor_1"),
    _fila(True, "Chaqueta guata azul", 0, "est_babor_1"),
    # Alforja BABOR 🔴 — Estanco 2
    _fila(True, "Precintos", 0, "est_babor_2"),
    _fila(True, "Cordines", 0, "est_babor_2"),
    _fila(True, "Cámara", 0, "est_babor_2"),
    _fila(True, "Repuestos", 0, "est_babor_2"),
    _fila(True, "Inflador", 0, "est_babor_2"),
    _fila(True, "Herramientas", 0, "est_babor_2"),
]


def resolver_imagen_vista(vista_key: str):
    nombre_base = BASE_NAMES[vista_key]
    for carpeta in [Path("vistas_moto"), Path(".")]:
        for ext in EXTENSIONES:
            ruta = carpeta / f"{nombre_base}{ext}"
            if ruta.exists() and ruta.is_file():
                return ruta
    return None


def zona_seleccionada(fila: dict):
    for key, _ in COLUMNAS_ZONA:
        if fila.get(key, False):
            return key
    return None


def color_estado_carga(kg, limite_bajo=3.5, limite_alto=7.0):
    if kg <= 0.01:
        return "#64748b"
    if kg <= limite_bajo:
        return "#15803d"
    if kg <= limite_alto:
        return "#d97706"
    return "#b91c1c"


def dibujar_callout(ax, x_punto, y_punto, x_tag, y_tag, titulo, kg, descargado=False):
    col = "#94a3b8" if descargado else color_estado_carga(kg)
    borde = "#ef4444" if descargado else col

    ax.plot(
        [x_punto, x_tag],
        [y_punto, y_tag],
        color=borde,
        lw=1.1,
        ls="--" if descargado else "-",
        alpha=0.85,
        zorder=4,
    )
    ax.scatter(
        [x_punto],
        [y_punto],
        s=42,
        facecolor="#ffffff" if descargado else col,
        edgecolor=borde,
        linewidth=1.8,
        zorder=5,
    )

    estado_txt = " (BAJA)" if descargado else ""
    texto = f"{titulo}{estado_txt}\n{kg:.2f} kg"

    ax.text(
        x_tag,
        y_tag,
        texto,
        ha="center",
        va="center",
        fontsize=7.2,
        fontweight="bold",
        color="#0f172a",
        bbox=dict(
            boxstyle="round,pad=0.28,rounding_size=0.16",
            facecolor="#ffffff",
            edgecolor=borde,
            linewidth=1.3,
            alpha=0.95,
        ),
        path_effects=[pe.withStroke(linewidth=0, foreground="none")],
        zorder=6,
    )


def dibujar_vista(vista_key, pesos_zona, bajados_set):
    fig, ax = plt.subplots(figsize=(6.4, 3.8), dpi=130)
    fig.patch.set_facecolor("#f8fafc")

    img_path = resolver_imagen_vista(vista_key)
    if img_path is not None:
        im = Image.open(img_path).convert("RGB")
        ax.imshow(im)
        w, h = im.size
        ax.set_xlim(0, w)
        ax.set_ylim(h, 0)
        usar_imagen = True
    else:
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 62)
        ax.set_facecolor("#f1f5f9")
        ax.plot([12, 88], [13, 13], color="#cbd5e1", lw=1.2, ls=":")
        usar_imagen = False

    callouts = []

    if vista_key == "lat_babor":
        if not usar_imagen:
            ax.add_patch(patches.Circle((23, 23), 10, fill=False, lw=2.0, edgecolor="#334155"))
            ax.add_patch(patches.Circle((77, 23), 9, fill=False, lw=2.0, edgecolor="#334155"))
            ax.plot([23, 43, 71, 77], [23, 42, 41, 23], color="#1e293b", lw=2.5)
            ax.add_patch(patches.Ellipse((47, 44), 16, 6.5, facecolor="#e2e8f0", edgecolor="#334155", lw=1.4))
            callouts = [
                (34, 31, 20, 52, "Del 🔴", pesos_zona["del_babor"], "del_babor" in bajados_set),
                (58, 32, 52, 53, "B1 🔴", pesos_zona["est_babor_1"], "est_babor_1" in bajados_set),
                (68, 32, 78, 53, "B2 🔴", pesos_zona["est_babor_2"], "est_babor_2" in bajados_set),
            ]
        else:
            callouts = [
                (w * 0.32, h * 0.56, w * 0.18, h * 0.87, "Del 🔴", pesos_zona["del_babor"], "del_babor" in bajados_set),
                (w * 0.59, h * 0.52, w * 0.54, h * 0.87, "B1 🔴", pesos_zona["est_babor_1"], "est_babor_1" in bajados_set),
                (w * 0.68, h * 0.52, w * 0.81, h * 0.87, "B2 🔴", pesos_zona["est_babor_2"], "est_babor_2" in bajados_set),
            ]

    elif vista_key == "lat_estribor":
        if not usar_imagen:
            ax.add_patch(patches.Circle((77, 23), 10, fill=False, lw=2.0, edgecolor="#334155"))
            ax.add_patch(patches.Circle((23, 23), 9, fill=False, lw=2.0, edgecolor="#334155"))
            ax.plot([23, 29, 57, 77], [23, 41, 42, 23], color="#1e293b", lw=2.5)
            ax.add_patch(patches.Ellipse((53, 44), 16, 6.5, facecolor="#e2e8f0", edgecolor="#334155", lw=1.4))
            callouts = [
                (32, 32, 22, 53, "E2 🟢", pesos_zona["est_estribor_2"], "est_estribor_2" in bajados_set),
                (42, 32, 48, 53, "E1 🟢", pesos_zona["est_estribor_1"], "est_estribor_1" in bajados_set),
                (66, 31, 80, 52, "Del 🟢", pesos_zona["del_estribor"], "del_estribor" in bajados_set),
            ]
        else:
            callouts = [
                (w * 0.32, h * 0.52, w * 0.20, h * 0.87, "E2 🟢", pesos_zona["est_estribor_2"], "est_estribor_2" in bajados_set),
                (w * 0.41, h * 0.52, w * 0.46, h * 0.87, "E1 🟢", pesos_zona["est_estribor_1"], "est_estribor_1" in bajados_set),
                (w * 0.68, h * 0.56, w * 0.82, h * 0.87, "Del 🟢", pesos_zona["del_estribor"], "del_estribor" in bajados_set),
            ]

    elif vista_key == "frente":
        if not usar_imagen:
            ax.add_patch(patches.Rectangle((46.5, 15), 7, 27, facecolor="#e2e8f0", edgecolor="#334155", lw=1.6))
            ax.add_patch(patches.Circle((50, 45), 5.5, facecolor="#f8fafc", edgecolor="#334155", lw=1.6))
            ax.plot([34, 66], [50, 50], color="#1e293b", lw=2.2)
            callouts = [
                (31, 35, 22, 54, "Del 🟢", pesos_zona["del_estribor"], "del_estribor" in bajados_set),
                (69, 35, 78, 54, "Del 🔴", pesos_zona["del_babor"], "del_babor" in bajados_set),
            ]
        else:
            callouts = [
                (w * 0.36, h * 0.58, w * 0.22, h * 0.87, "Del 🟢", pesos_zona["del_estribor"], "del_estribor" in bajados_set),
                (w * 0.64, h * 0.58, w * 0.78, h * 0.87, "Del 🔴", pesos_zona["del_babor"], "del_babor" in bajados_set),
            ]

    elif vista_key == "trasera":
        tras_est = pesos_zona["est_estribor_1"] + pesos_zona["est_estribor_2"]
        tras_bab = pesos_zona["est_babor_1"] + pesos_zona["est_babor_2"]
        baja_est_any = ("est_estribor_1" in bajados_set) or ("est_estribor_2" in bajados_set)
        baja_bab_any = ("est_babor_1" in bajados_set) or ("est_babor_2" in bajados_set)
        if not usar_imagen:
            ax.add_patch(patches.Rectangle((45.5, 22), 9, 21, facecolor="#e2e8f0", edgecolor="#334155", lw=1.6))
            ax.add_patch(patches.Circle((50, 22), 8.5, fill=False, edgecolor="#334155", lw=2.0))
            callouts = [
                (30, 33, 22, 54, "Estribor 🟢", tras_est, baja_est_any),
                (70, 33, 78, 54, "Babor 🔴", tras_bab, baja_bab_any),
            ]
        else:
            callouts = [
                (w * 0.34, h * 0.52, w * 0.22, h * 0.87, "Estribor 🟢", tras_est, baja_est_any),
                (w * 0.66, h * 0.52, w * 0.78, h * 0.87, "Babor 🔴", tras_bab, baja_bab_any),
            ]

    for xp, yp, xt, yt, titulo, kg, descargado in callouts:
        dibujar_callout(ax, xp, yp, xt, yt, titulo, kg, descargado=descargado)

    ax.axis("off")
    fig.tight_layout(pad=0.2)
    return fig

    for tab, v_key in [
        (tab1, "lat_babor"),
        (tab2, "lat_estribor"),
        (tab3, "frente"),
        (tab4, "trasera"),
]:
        with tab:
            _, col_img, _ = st.columns([0.5, 1.5, 0.5])
            with col_img:
                st.pyplot(dibujar_vista(v_key, pesos_zona, bajados_set), use_container_width=True)

if "inventario" not in st.session_state:
    st.session_state.inventario = [dict(row) for row in INVENTARIO_INICIAL]

st.title("Balance de Carga — Royal Enfield Himalayan BS6")
st.caption("Babor 🔴 (izquierda) · Estribor 🟢 (derecha) · Estancos 5 L · Delanteras 18×28×10 cm.")

with st.sidebar:
    st.header("Parámetros de salida")
    peso_piloto = st.slider("Peso piloto + equipo personal (kg)", 70.0, 120.0, 90.0, 5.0)
    pct_nafta = st.slider("Combustible en tanque (%)", 0, 100, 80, 10)
    tolerancia_lat = st.slider("Tolerancia desbalance (kg)", 1.0, 4.0, 1.0, 0.5)

    st.divider()
    st.subheader("Bajada en alojamiento (0, 1 o 2 por lado)")
    st.caption("Estribor 🟢:")
    baja_e1 = st.checkbox("Bajar Estanco 1 🟢", value=False)
    baja_e2 = st.checkbox("Bajar Estanco 2 🟢", value=False)
    st.caption("Babor 🔴:")
    baja_b1 = st.checkbox("Bajar Estanco 1 🔴", value=False)
    baja_b2 = st.checkbox("Bajar Estanco 2 🔴", value=False)

    st.divider()
    st.subheader("Imágenes fijas esperadas")
    for k, nombre_fijo in BASE_NAMES.items():
        encontrada = resolver_imagen_vista(k)
        estado_img = f"`{encontrada.name}` detectada" if encontrada else f"Falta `{nombre_fijo}.png/.jpg`"
        st.write(f"- {estado_img}")

bajados_set = set()
if baja_e1:
    bajados_set.add("est_estribor_1")
if baja_e2:
    bajados_set.add("est_estribor_2")
if baja_b1:
    bajados_set.add("est_babor_1")
if baja_b2:
    bajados_set.add("est_babor_2")

peso_nafta = (TANQUE_LITROS * (pct_nafta / 100.0)) * DENSIDAD_NAFTA_KG_L

st.subheader("1. Checklist y selección táctil por compartimento")
editado = st.data_editor(
    st.session_state.inventario,
    num_rows="dynamic",
    use_container_width=True,
    column_config={
        "llevar": st.column_config.CheckboxColumn("Llevar", default=True),
        "item": st.column_config.TextColumn("Ítem", required=True),
        "gramos": st.column_config.NumberColumn("Peso (g)", min_value=0, step=50, required=True),
        "del_estribor": st.column_config.CheckboxColumn("Del 🟢", default=False),
        "del_babor": st.column_config.CheckboxColumn("Del 🔴", default=False),
        "est_estribor_1": st.column_config.CheckboxColumn("E1 🟢", default=False),
        "est_estribor_2": st.column_config.CheckboxColumn("E2 🟢", default=False),
        "est_babor_1": st.column_config.CheckboxColumn("B1 🔴", default=False),
        "est_babor_2": st.column_config.CheckboxColumn("B2 🔴", default=False),
    },
    key="editor_items",
)

col_a1, col_a2, col_a3 = st.columns([1.3, 1.3, 4])
with col_a1:
    if st.button("Aplicar cambios"):
        st.session_state.inventario = [dict(r) for r in editado]
        st.rerun()
with col_a2:
    if st.button("Restablecer desde código"):
        st.session_state.inventario = [dict(r) for r in INVENTARIO_INICIAL]
        st.rerun()

pesos_zona = {k: 0.0 for k in ZONAS}
items_activos_count = 0

for fila in editado:
    if fila.get("llevar", True):
        items_activos_count += 1
        z = zona_seleccionada(fila)
        g = float(fila.get("gramos") or 0.0)
        if z in pesos_zona:
            pesos_zona[z] += g / 1000.0

babor_kg = pesos_zona["del_babor"] + pesos_zona["est_babor_1"] + pesos_zona["est_babor_2"]
estribor_kg = pesos_zona["del_estribor"] + pesos_zona["est_estribor_1"] + pesos_zona["est_estribor_2"]
del_kg = pesos_zona["del_babor"] + pesos_zona["del_estribor"]
tras_kg = (
    pesos_zona["est_babor_1"]
    + pesos_zona["est_babor_2"]
    + pesos_zona["est_estribor_1"]
    + pesos_zona["est_estribor_2"]
)
carga_total_kg = babor_kg + estribor_kg
diff_lat = estribor_kg - babor_kg
masa_total_kg = MOTO_PESO_KG + peso_nafta + peso_piloto + carga_total_kg

bajada_estribor_kg = sum(pesos_zona[k] for k in ["est_estribor_1", "est_estribor_2"] if k in bajados_set)
bajada_babor_kg = sum(pesos_zona[k] for k in ["est_babor_1", "est_babor_2"] if k in bajados_set)
bajada_total_kg = bajada_estribor_kg + bajada_babor_kg

estribor_restante_kg = estribor_kg - bajada_estribor_kg
babor_restante_kg = babor_kg - bajada_babor_kg
diff_estacionada_kg = estribor_restante_kg - babor_restante_kg

st.subheader("2. Balance en ruta y en alojamiento")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Equipaje activo", f"{carga_total_kg:.2f} kg", delta=f"{items_activos_count} ítems")
c2.metric("Estribor 🟢 vs. Babor 🔴", f"{estribor_kg:.2f} / {babor_kg:.2f} kg", delta=f"{diff_lat:+.2f} kg (E-B)")
c3.metric("Delantero vs. Trasero", f"{del_kg:.2f} / {tras_kg:.2f} kg")
c4.metric("Masa total en marcha", f"{masa_total_kg:.1f} kg", delta=f"Nafta: {peso_nafta:.1f} kg")

if abs(diff_lat) > tolerancia_lat:
    lado = "Estribor 🟢" if diff_lat > 0 else "Babor 🔴"
    st.warning(f"Desbalance lateral en ruta de {abs(diff_lat):.2f} kg hacia {lado}.")
else:
    st.success("Carga lateral en ruta dentro de la tolerancia.")
