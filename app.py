import json
from pathlib import Path
import matplotlib.patches as patches
import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
from PIL import Image
import streamlit as st

st.set_page_config(page_title="Balance de Carga — Himalayan BS6", layout="wide")

DATA_FILE = Path("inventario_himalayan.json")

# Imágenes fijas esperadas: lateral_izquierda, lateral_derecha, frente, trasera
# Se buscan primero en vistas_moto/ y luego en la raíz del proyecto, con extensiones habituales.
BASE_NAMES = {
    "lat_babor": "lateral_izquierda",
    "lat_estribor": "lateral_derecha",
    "frente": "frente",
    "trasera": "trasera",
}
EXTENSIONES = [".png", ".jpg", ".jpeg", ".webp"]

# Datos base de referencia Himalayan BS6
MOTO_PESO_KG = 199.0
TANQUE_LITROS = 15.0
DENSIDAD_NAFTA_KG_L = 0.74

# Alforjas delanteras: 18 cm ancho x 28 cm alto x 10 cm largo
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

INVENTARIO_INICIAL = [
    # Alforja delantera ESTRIBOR 🟢
    {"llevar": True, "item": "Agua", "gramos": 0, "zona": "del_estribor", "bolsa_interna": False},
    {"llevar": True, "item": "Botiquín", "gramos": 0, "zona": "del_estribor", "bolsa_interna": False},
    {"llevar": True, "item": "Toallas húmedas", "gramos": 0, "zona": "del_estribor", "bolsa_interna": False},
    {"llevar": True, "item": "Traje de lluvia", "gramos": 0, "zona": "del_estribor", "bolsa_interna": False},
    {"llevar": True, "item": "Guantes de lluvia", "gramos": 0, "zona": "del_estribor", "bolsa_interna": False},
    {"llevar": True, "item": "Aceite", "gramos": 0, "zona": "del_estribor", "bolsa_interna": False},
    {"llevar": True, "item": "Herramientas RE", "gramos": 0, "zona": "del_estribor", "bolsa_interna": False},
    {"llevar": True, "item": "Bolsas de basura", "gramos": 0, "zona": "del_estribor", "bolsa_interna": False},
    {"llevar": True, "item": "Velas", "gramos": 0, "zona": "del_estribor", "bolsa_interna": False},
    # Alforja delantera BABOR 🔴
    {"llevar": True, "item": "Crema Nivea", "gramos": 0, "zona": "del_babor", "bolsa_interna": True},
    {"llevar": True, "item": "Guantes extra", "gramos": 0, "zona": "del_babor", "bolsa_interna": True},
    {"llevar": True, "item": "Parches calientes", "gramos": 0, "zona": "del_babor", "bolsa_interna": True},
    {"llevar": True, "item": "Gadgets", "gramos": 0, "zona": "del_babor", "bolsa_interna": True},
    {"llevar": True, "item": "Anteojos", "gramos": 0, "zona": "del_babor", "bolsa_interna": True},
    {"llevar": True, "item": "Pastillero", "gramos": 0, "zona": "del_babor", "bolsa_interna": True},
    {"llevar": True, "item": "Kindle", "gramos": 0, "zona": "del_babor", "bolsa_interna": True},
    {"llevar": True, "item": "Cuaderno + bolígrafo", "gramos": 0, "zona": "del_babor", "bolsa_interna": True},
    # Alforja ESTRIBOR 🟢 — Estanco 1
    {"llevar": True, "item": "Jabón", "gramos": 0, "zona": "est_estribor_1", "bolsa_interna": False},
    {"llevar": True, "item": "Toalla", "gramos": 0, "zona": "est_estribor_1", "bolsa_interna": False},
    {"llevar": True, "item": "Neceser", "gramos": 0, "zona": "est_estribor_1", "bolsa_interna": False},
    {"llevar": True, "item": "Franelas de rodar (3)", "gramos": 0, "zona": "est_estribor_1", "bolsa_interna": False},
    {"llevar": True, "item": "Medias de rodar (2)", "gramos": 0, "zona": "est_estribor_1", "bolsa_interna": False},
    {"llevar": True, "item": "Chaleco North Face", "gramos": 0, "zona": "est_estribor_1", "bolsa_interna": False},
    {"llevar": True, "item": "Chaleco Adidas", "gramos": 0, "zona": "est_estribor_1", "bolsa_interna": False},
    # Alforja ESTRIBOR 🟢 — Estanco 2
    {"llevar": True, "item": "Polar Epic (con bolsa)", "gramos": 0, "zona": "est_estribor_2", "bolsa_interna": False},
    {"llevar": True, "item": "Pantalón primera piel (1)", "gramos": 0, "zona": "est_estribor_2", "bolsa_interna": False},
    {"llevar": True, "item": "Franela primera piel (2)", "gramos": 0, "zona": "est_estribor_2", "bolsa_interna": False},
    {"llevar": True, "item": "Alpargatas", "gramos": 0, "zona": "est_estribor_2", "bolsa_interna": False},
    {"llevar": True, "item": "Costurero", "gramos": 0, "zona": "est_estribor_2", "bolsa_interna": False},
    {"llevar": True, "item": "Crema Ratisalil", "gramos": 0, "zona": "est_estribor_2", "bolsa_interna": False},
    # Alforja BABOR 🔴 — Estanco 1
    {"llevar": True, "item": "Pantalón", "gramos": 0, "zona": "est_babor_1", "bolsa_interna": False},
    {"llevar": True, "item": "Franelas", "gramos": 0, "zona": "est_babor_1", "bolsa_interna": False},
    {"llevar": True, "item": "Interiores", "gramos": 0, "zona": "est_babor_1", "bolsa_interna": False},
    {"llevar": True, "item": "Medias", "gramos": 0, "zona": "est_babor_1", "bolsa_interna": False},
    {"llevar": True, "item": "Pijama", "gramos": 0, "zona": "est_babor_1", "bolsa_interna": False},
    {"llevar": True, "item": "Zapatos Quechua", "gramos": 0, "zona": "est_babor_1", "bolsa_interna": False},
    {"llevar": True, "item": "Chaqueta guata azul", "gramos": 0, "zona": "est_babor_1", "bolsa_interna": False},
    # Alforja BABOR 🔴 — Estanco 2
    {"llevar": True, "item": "Precintos", "gramos": 0, "zona": "est_babor_2", "bolsa_interna": False},
    {"llevar": True, "item": "Cordines", "gramos": 0, "zona": "est_babor_2", "bolsa_interna": False},
    {"llevar": True, "item": "Cámara", "gramos": 0, "zona": "est_babor_2", "bolsa_interna": False},
    {"llevar": True, "item": "Repuestos", "gramos": 0, "zona": "est_babor_2", "bolsa_interna": False},
    {"llevar": True, "item": "Inflador", "gramos": 0, "zona": "est_babor_2", "bolsa_interna": False},
    {"llevar": True, "item": "Herramientas", "gramos": 0, "zona": "est_babor_2", "bolsa_interna": False},
]


def resolver_imagen_vista(vista_key: str):
    nombre_base = BASE_NAMES[vista_key]
    candidatos = []
    for carpeta in [Path("vistas_moto"), Path(".")]:
        for ext in EXTENSIONES:
            candidatos.append(carpeta / f"{nombre_base}{ext}")
    for ruta in candidatos:
        if ruta.exists() and ruta.is_file():
            return ruta
    return None


def cargar_inventario():
    if DATA_FILE.exists():
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    DATA_FILE.write_text(json.dumps(INVENTARIO_INICIAL, indent=2, ensure_ascii=False), encoding="utf-8")
    return INVENTARIO_INICIAL


def guardar_inventario(data):
    DATA_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def color_estado_carga(kg, limite_bajo=3.5, limite_alto=7.0):
    if kg <= 0.01:
        return "#64748b"  # gris pizarra (vacío/sin carga)
    if kg <= limite_bajo:
        return "#15803d"  # verde sobrio
    if kg <= limite_alto:
        return "#d97706"  # ámbar
    return "#b91c1c"  # rojo


def dibujar_callout(ax, x_punto, y_punto, x_tag, y_tag, titulo, kg, descargado=False):
    """Dibuja un punto sutil en la zona de carga y una etiqueta limpia con borde y sombra."""
    col = "#94a3b8" if descargado else color_estado_carga(kg)
    borde = "#ef4444" if descargado else col

    # Línea guía fina desde el punto de carga hasta la etiqueta
    ax.plot(
        [x_punto, x_tag],
        [y_punto, y_tag],
        color=borde,
        lw=1.3,
        ls="--" if descargado else "-",
        alpha=0.85,
        zorder=4,
    )

    # Punto de anclaje discreto sobre la zona
    ax.scatter(
        [x_punto],
        [y_punto],
        s=55,
        facecolor="#ffffff" if descargado else col,
        edgecolor=borde,
        linewidth=2,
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
        fontsize=8,
        fontweight="bold",
        color="#0f172a",
        bbox=dict(
            boxstyle="round,pad=0.35,rounding_size=0.18",
            facecolor="#ffffff",
            edgecolor=borde,
            linewidth=1.5,
            alpha=0.95,
        ),
        path_effects=[pe.withStroke(linewidth=0, foreground="none")],
        zorder=6,
    )


def dibujar_vista(vista_key, pesos_zona, bajados_set):
    fig, ax = plt.subplots(figsize=(8.0, 4.6), dpi=150)
    fig.patch.set_facecolor("#f8fafc")

    img_path = resolver_imagen_vista(vista_key)
    if img_path is not None:
        im = Image.open(img_path)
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
            ax.add_patch(patches.Circle((23, 23), 10, fill=False, lw=2.2, edgecolor="#334155"))
            ax.add_patch(patches.Circle((77, 23), 9, fill=False, lw=2.2, edgecolor="#334155"))
            ax.plot([23, 43, 71, 77], [23, 42, 41, 23], color="#1e293b", lw=2.8)
            ax.add_patch(patches.Ellipse((47, 44), 16, 6.5, facecolor="#e2e8f0", edgecolor="#334155", lw=1.5))
            callouts = [
                (34, 31, 22, 51, "Del. Babor 🔴", pesos_zona["del_babor"], "del_babor" in bajados_set),
                (58, 32, 53, 52, "Est. 1 🔴", pesos_zona["est_babor_1"], "est_babor_1" in bajados_set),
                (68, 32, 77, 52, "Est. 2 🔴", pesos_zona["est_babor_2"], "est_babor_2" in bajados_set),
            ]
        else:
            callouts = [
                (w * 0.32, h * 0.56, w * 0.18, h * 0.86, "Del. Babor 🔴", pesos_zona["del_babor"], "del_babor" in bajados_set),
                (w * 0.59, h * 0.52, w * 0.55, h * 0.86, "Est. 1 🔴", pesos_zona["est_babor_1"], "est_babor_1" in bajados_set),
                (w * 0.68, h * 0.52, w * 0.80, h * 0.86, "Est. 2 🔴", pesos_zona["est_babor_2"], "est_babor_2" in bajados_set),
            ]

    elif vista_key == "lat_estribor":
        if not usar_imagen:
            ax.add_patch(patches.Circle((77, 23), 10, fill=False, lw=2.2, edgecolor="#334155"))
            ax.add_patch(patches.Circle((23, 23), 9, fill=False, lw=2.2, edgecolor="#334155"))
            ax.plot([23, 29, 57, 77], [23, 41, 42, 23], color="#1e293b", lw=2.8)
            ax.add_patch(patches.Ellipse((53, 44), 16, 6.5, facecolor="#e2e8f0", edgecolor="#334155", lw=1.5))
            callouts = [
                (32, 32, 23, 52, "Est. 2 🟢", pesos_zona["est_estribor_2"], "est_estribor_2" in bajados_set),
                (42, 32, 47, 52, "Est. 1 🟢", pesos_zona["est_estribor_1"], "est_estribor_1" in bajados_set),
                (66, 31, 78, 51, "Del. Estribor 🟢", pesos_zona["del_estribor"], "del_estribor" in bajados_set),
            ]
        else:
            callouts = [
                (w * 0.32, h * 0.52, w * 0.20, h * 0.86, "Est. 2 🟢", pesos_zona["est_estribor_2"], "est_estribor_2" in bajados_set),
                (w * 0.41, h * 0.52, w * 0.45, h * 0.86, "Est. 1 🟢", pesos_zona["est_estribor_1"], "est_estribor_1" in bajados_set),
                (w * 0.68, h * 0.56, w * 0.82, h * 0.86, "Del. Estribor 🟢", pesos_zona["del_estribor"], "del_estribor" in bajados_set),
            ]

    elif vista_key == "frente":
        if not usar_imagen:
            ax.add_patch(patches.Rectangle((46.5, 15), 7, 27, facecolor="#e2e8f0", edgecolor="#334155", lw=1.8))
            ax.add_patch(patches.Circle((50, 45), 5.5, facecolor="#f8fafc", edgecolor="#334155", lw=1.8))
            ax.plot([34, 66], [50, 50], color="#1e293b", lw=2.5)
            callouts = [
                (31, 35, 22, 54, "Estribor 🟢", pesos_zona["del_estribor"], "del_estribor" in bajados_set),
                (69, 35, 78, 54, "Babor 🔴", pesos_zona["del_babor"], "del_babor" in bajados_set),
            ]
        else:
            callouts = [
                (w * 0.38, h * 0.58, w * 0.22, h * 0.86, "Estribor 🟢", pesos_zona["del_estribor"], "del_estribor" in bajados_set),
                (w * 0.62, h * 0.58, w * 0.78, h * 0.86, "Babor 🔴", pesos_zona["del_babor"], "del_babor" in bajados_set),
            ]

    elif vista_key == "trasera":
        tras_est = pesos_zona["est_estribor_1"] + pesos_zona["est_estribor_2"]
        tras_bab = pesos_zona["est_babor_1"] + pesos_zona["est_babor_2"]
        baja_est_any = ("est_estribor_1" in bajados_set) or ("est_estribor_2" in bajados_set)
        baja_bab_any = ("est_babor_1" in bajados_set) or ("est_babor_2" in bajados_set)
        if not usar_imagen:
            ax.add_patch(patches.Rectangle((45.5, 22), 9, 21, facecolor="#e2e8f0", edgecolor="#334155", lw=1.8))
            ax.add_patch(patches.Circle((50, 22), 8.5, fill=False, edgecolor="#334155", lw=2.2))
            callouts = [
                (30, 33, 22, 54, "Estribor 🟢 (2×5L)", tras_est, baja_est_any),
                (70, 33, 78, 54, "Babor 🔴 (2×5L)", tras_bab, baja_bab_any),
            ]
        else:
            callouts = [
                (w * 0.37, h * 0.52, w * 0.22, h * 0.86, "Estribor 🟢 (2×5L)", tras_est, baja_est_any),
                (w * 0.63, h * 0.52, w * 0.78, h * 0.86, "Babor 🔴 (2×5L)", tras_bab, baja_bab_any),
            ]

    for xp, yp, xt, yt, titulo, kg, descargado in callouts:
        dibujar_callout(ax, xp, yp, xt, yt, titulo, kg, descargado=descargado)

    ax.axis("off")
    plt.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    return fig


if "inventario" not in st.session_state:
    st.session_state.inventario = cargar_inventario()

st.title("Balance de Carga — Royal Enfield Himalayan BS6")
st.caption("Babor 🔴 (izquierda) · Estribor 🟢 (derecha) · Estancos 5 L · Delanteras 18×28×10 cm.")

with st.sidebar:
    st.header("Parámetros de salida")
    peso_piloto = st.number_input("Peso piloto + equipo personal (kg)", 45.0, 180.0, 80.0, 1.0)
    pct_nafta = st.slider("Combustible en tanque (%)", 0, 100, 80, 5)
    tolerancia_lat = st.slider("Tolerancia desbalance (kg)", 0.2, 4.0, 1.0, 0.2)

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

st.subheader("1. Checklist y asignación de compartimentos")
st.caption("Marcá o desmarcá qué llevás según el viaje y elegí en qué compartimento va cada cosa.")

editado = st.data_editor(
    st.session_state.inventario,
    num_rows="dynamic",
    use_container_width=True,
    column_config={
        "llevar": st.column_config.CheckboxColumn("Llevar", default=True),
        "item": st.column_config.TextColumn("Ítem", required=True),
        "gramos": st.column_config.NumberColumn("Peso (g)", min_value=0, step=50, required=True),
        "zona": st.column_config.SelectboxColumn(
            "Compartimento",
            options=list(ZONAS.keys()),
            format_func=lambda z: ZONAS[z],
            required=True,
        ),
        "bolsa_interna": st.column_config.CheckboxColumn("Bolsa interna", default=False),
    },
    key="editor_items",
)

col_a1, col_a2, col_a3 = st.columns([1.2, 1.2, 4])
with col_a1:
    if st.button("Guardar cambios"):
        st.session_state.inventario = editado
        guardar_inventario(editado)
        st.success("Guardado en inventario_himalayan.json")
with col_a2:
    if st.button("Marcar todo"):
        for r in editado:
            r["llevar"] = True
        st.session_state.inventario = editado
        st.rerun()

pesos_zona = {k: 0.0 for k in ZONAS}
pesos_interna_zona = {"del_estribor": 0.0, "del_babor": 0.0}
items_bolsa_interna = []
items_activos_count = 0

for fila in editado:
    if fila.get("llevar", True):
        items_activos_count += 1
        z = fila.get("zona")
        g = float(fila.get("gramos") or 0.0)
        if z in pesos_zona:
            pesos_zona[z] += g / 1000.0
        if fila.get("bolsa_interna") and z in pesos_interna_zona:
            pesos_interna_zona[z] += g / 1000.0
            items_bolsa_interna.append((fila.get("item", ""), ZONAS[z], g))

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

# Cálculo de carga bajada al alojamiento y remanente en la moto estacionada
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

if bajados_set:
    st.info(
        f"**Bajada al alojamiento:** {bajada_total_kg:.2f} kg "
        f"(Estribor 🟢: {bajada_estribor_kg:.2f} kg · Babor 🔴: {bajada_babor_kg:.2f} kg) · "
        f"**En moto estacionada:** Estribor {estribor_restante_kg:.2f} kg vs. Babor {babor_restante_kg:.2f} kg "
        f"(Desbalance residual: **{abs(diff_estacionada_kg):.2f} kg**)."
    )
    if abs(diff_estacionada_kg) > tolerancia_lat:
        lado_est = "Estribor 🟢" if diff_estacionada_kg > 0 else "Babor 🔴"
        st.warning(f"Con esa descarga, la moto estacionada queda {abs(diff_estacionada_kg):.2f} kg más pesada hacia {lado_est}.")

st.subheader("3. Representación visual en la moto")
col_izq, col_der = st.columns([2.2, 1])

with col_izq:
    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "Lateral Babor 🔴 (`lateral_izquierda`)",
            "Lateral Estribor 🟢 (`lateral_derecha`)",
            "Frente (`frente`)",
            "Trasera (`trasera`)",
        ]
    )
    for tab, v_key in [
        (tab1, "lat_babor"),
        (tab2, "lat_estribor"),
        (tab3, "frente"),
        (tab4, "trasera"),
    ]:
        with tab:
            st.pyplot(dibujar_vista(v_key, pesos_zona, bajados_set), use_container_width=True)

with col_der:
    st.markdown("**Peso por compartimento**")
    for k, desc in ZONAS.items():
        etiqueta_baja = " · *baja en alojamiento*" if k in bajados_set else ""
        st.write(f"- **{desc}:** {pesos_zona[k]:.2f} kg{etiqueta_baja}")

    st.markdown("**Bolsa interna (alforjas delanteras)**")
    total_interna_kg = pesos_interna_zona["del_estribor"] + pesos_interna_zona["del_babor"]
    st.write(f"- Total bolsa interna: **{total_interna_kg:.2f} kg**")
    for nombre_item, zona_desc, gr in items_bolsa_interna:
        st.write(f"  - {nombre_item} ({gr:.0f} g) — *{zona_desc}*")
