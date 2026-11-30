import json
from pathlib import Path
import matplotlib.patches as patches
import matplotlib.pyplot as plt
from PIL import Image
import streamlit as st

st.set_page_config(page_title="Balance de Carga — Himalayan BS6", layout="wide")

DATA_FILE = Path("inventario_himalayan.json")
IMG_DIR = Path("vistas_moto")
IMG_DIR.mkdir(exist_ok=True)

# Datos base de referencia Himalayan BS6
MOTO_PESO_KG = 199.0
TANQUE_LITROS = 15.0
DENSIDAD_NAFTA_KG_L = 0.74

# Alforjas delanteras: 18 cm ancho x 28 cm alto x 10 cm largo
DEL_ANCHO_CM = 18.0
DEL_ALTO_CM = 28.0
DEL_LARGO_CM = 10.0

ZONAS = {
    "del_izq": "Delantera Izq. (18×28×10 cm)",
    "del_der": "Delantera Der. (18×28×10 cm)",
    "tras_izq_b1": "Trasera Izq. — Bolso estanco 5L #1",
    "tras_izq_b2": "Trasera Izq. — Bolso estanco 5L #2",
    "tras_der_b1": "Trasera Der. — Bolso estanco 5L #1",
    "tras_der_b2": "Trasera Der. — Bolso estanco 5L #2",
}

INVENTARIO_INICIAL = [
    {"llevar": True, "item": "Herramientas y llaves", "gramos": 1400, "zona": "del_izq"},
    {"llevar": True, "item": "Inflador, parches y cámara", "gramos": 1150, "zona": "del_der"},
    {"llevar": True, "item": "Abrigo / campera térmica", "gramos": 1250, "zona": "tras_izq_b1"},
    {"llevar": True, "item": "Traje de lluvia", "gramos": 700, "zona": "tras_izq_b2"},
    {"llevar": True, "item": "Mudas y ropa técnica", "gramos": 1500, "zona": "tras_der_b1"},
    {"llevar": True, "item": "Botiquín, cargadores y linterna", "gramos": 650, "zona": "tras_der_b2"},
]


def cargar_inventario():
    if DATA_FILE.exists():
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    DATA_FILE.write_text(json.dumps(INVENTARIO_INICIAL, indent=2, ensure_ascii=False), encoding="utf-8")
    return INVENTARIO_INICIAL


def guardar_inventario(data):
    DATA_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def color_por_peso(kg, limite_bajo=3.5, limite_alto=7.0):
    if kg <= limite_bajo:
        return "#2e7d32"
    if kg <= limite_alto:
        return "#ed6c02"
    return "#c62828"


def dibujar_vista(vista_key, pesos_zona, img_path=None):
    fig, ax = plt.subplots(figsize=(7.5, 4.2))

    if img_path and Path(img_path).exists():
        im = Image.open(img_path)
        ax.imshow(im)
        w, h = im.size
        ax.set_xlim(0, w)
        ax.set_ylim(h, 0)
        usar_imagen = True
    else:
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 60)
        ax.set_facecolor("#f3f5f8")
        ax.plot([15, 85], [13, 13], color="#9aa5b1", lw=1.5, ls="--")
        usar_imagen = False

    cajas = []

    if vista_key == "lat_izq":
        if not usar_imagen:
            ax.add_patch(patches.Circle((24, 23), 10, fill=False, lw=2.5, edgecolor="#222"))
            ax.add_patch(patches.Circle((76, 23), 9, fill=False, lw=2.5, edgecolor="#222"))
            ax.plot([24, 43, 70, 76], [23, 42, 41, 23], color="#222", lw=3)
            ax.add_patch(patches.Ellipse((47, 44), 16, 7, facecolor="#d9e2ec", edgecolor="#222"))
            cajas = [
                ("Del. Izq\n18×28×10", 31, 27, 9, 11, pesos_zona["del_izq"]),
                ("5L #1", 56, 28, 8.5, 9.5, pesos_zona["tras_izq_b1"]),
                ("5L #2", 65.5, 28, 8.5, 9.5, pesos_zona["tras_izq_b2"]),
            ]
        else:
            cajas = [
                ("Del. Izq", w * 0.27, h * 0.50, w * 0.10, h * 0.15, pesos_zona["del_izq"]),
                ("5L #1", w * 0.56, h * 0.45, w * 0.08, h * 0.16, pesos_zona["tras_izq_b1"]),
                ("5L #2", w * 0.65, h * 0.45, w * 0.08, h * 0.16, pesos_zona["tras_izq_b2"]),
            ]

    elif vista_key == "lat_der":
        if not usar_imagen:
            ax.add_patch(patches.Circle((76, 23), 10, fill=False, lw=2.5, edgecolor="#222"))
            ax.add_patch(patches.Circle((24, 23), 9, fill=False, lw=2.5, edgecolor="#222"))
            ax.plot([24, 30, 57, 76], [23, 41, 42, 23], color="#222", lw=3)
            ax.add_patch(patches.Ellipse((53, 44), 16, 7, facecolor="#d9e2ec", edgecolor="#222"))
            cajas = [
                ("5L #2", 26, 28, 8.5, 9.5, pesos_zona["tras_der_b2"]),
                ("5L #1", 35.5, 28, 8.5, 9.5, pesos_zona["tras_der_b1"]),
                ("Del. Der\n18×28×10", 60, 27, 9, 11, pesos_zona["del_der"]),
            ]
        else:
            cajas = [
                ("5L #2", w * 0.27, h * 0.45, w * 0.08, h * 0.16, pesos_zona["tras_der_b2"]),
                ("5L #1", w * 0.36, h * 0.45, w * 0.08, h * 0.16, pesos_zona["tras_der_b1"]),
                ("Del. Der", w * 0.63, h * 0.50, w * 0.10, h * 0.15, pesos_zona["del_der"]),
            ]

    elif vista_key == "frente":
        if not usar_imagen:
            ax.add_patch(patches.Rectangle((46, 15), 8, 28, facecolor="#cbd2d9", edgecolor="#222", lw=2))
            ax.add_patch(patches.Circle((50, 46), 6, facecolor="#e4e7eb", edgecolor="#222", lw=2))
            ax.plot([34, 66], [51, 51], color="#222", lw=3)
            cajas = [
                ("Del. Izq", 25, 28, 12, 14, pesos_zona["del_izq"]),
                ("Del. Der", 63, 28, 12, 14, pesos_zona["del_der"]),
            ]
        else:
            cajas = [
                ("Del. Izq", w * 0.34, h * 0.52, w * 0.09, h * 0.14, pesos_zona["del_izq"]),
                ("Del. Der", w * 0.57, h * 0.52, w * 0.09, h * 0.14, pesos_zona["del_der"]),
            ]

    elif vista_key == "trasera":
        tras_izq = pesos_zona["tras_izq_b1"] + pesos_zona["tras_izq_b2"]
        tras_der = pesos_zona["tras_der_b1"] + pesos_zona["tras_der_b2"]
        if not usar_imagen:
            ax.add_patch(patches.Rectangle((45, 22), 10, 22, facecolor="#cbd2d9", edgecolor="#222", lw=2))
            ax.add_patch(patches.Circle((50, 22), 9, fill=False, edgecolor="#222", lw=2.5))
            cajas = [
                ("Tras. Izq\n(2×5L)", 22, 26, 16, 14, tras_izq),
                ("Tras. Der\n(2×5L)", 62, 26, 16, 14, tras_der),
            ]
        else:
            cajas = [
                ("Tras. Izq (2×5L)", w * 0.33, h * 0.45, w * 0.11, h * 0.16, tras_izq),
                ("Tras. Der (2×5L)", w * 0.56, h * 0.45, w * 0.11, h * 0.16, tras_der),
            ]

    for label, x, y, bw, bh, kg in cajas:
        col = color_por_peso(kg)
        rect = patches.Rectangle((x, y), bw, bh, linewidth=2, edgecolor=col, facecolor=col, alpha=0.35)
        ax.add_patch(rect)
        ax.text(
            x + bw / 2,
            y + bh / 2,
            f"{label}\n{kg:.2f} kg",
            ha="center",
            va="center",
            fontsize=8,
            fontweight="bold",
            color="#111",
        )

    ax.axis("off")
    plt.tight_layout()
    return fig


if "inventario" not in st.session_state:
    st.session_state.inventario = cargar_inventario()

st.title("Balance de Carga — Royal Enfield Himalayan BS6")
st.caption("Alforjas laterales blandas con bolsos estancos de 5 L y alforjas laterales delanteras (18×28×10 cm).")

with st.sidebar:
    st.header("Parámetros de salida")
    peso_piloto = st.number_input("Peso piloto + equipo personal (kg)", 45.0, 180.0, 80.0, 1.0)
    pct_nafta = st.slider("Combustible en tanque (%)", 0, 100, 80, 5)
    tolerancia_lat = st.slider("Tolerancia desbalance izq/der (kg)", 0.2, 4.0, 1.0, 0.2)

    st.divider()
    st.subheader("Capturas de las vistas")
    for k, titulo in [
        ("lat_izq", "Lateral Izquierda"),
        ("lat_der", "Lateral Derecha"),
        ("frente", "Frente"),
        ("trasera", "Trasera"),
    ]:
        up = st.file_uploader(titulo, type=["png", "jpg", "jpeg"], key=f"up_{k}")
        if up is not None:
            destino = IMG_DIR / f"{k}.png"
            destino.write_bytes(up.getvalue())

peso_nafta = (TANQUE_LITROS * (pct_nafta / 100.0)) * DENSIDAD_NAFTA_KG_L

st.subheader("1. Equipaje del viaje (marcá lo que llevás y editá pesos)")
editado = st.data_editor(
    st.session_state.inventario,
    num_rows="dynamic",
    use_container_width=True,
    column_config={
        "llevar": st.column_config.CheckboxColumn("Llevar", default=True),
        "item": st.column_config.TextColumn("Ítem", required=True),
        "gramos": st.column_config.NumberColumn("Peso (g)", min_value=0, step=50, required=True),
        "zona": st.column_config.SelectboxColumn(
            "Bolso / Alforja",
            options=list(ZONAS.keys()),
            format_func=lambda z: ZONAS[z],
            required=True,
        ),
    },
    key="editor_items",
)

if st.button("Guardar inventario"):
    st.session_state.inventario = editado
    guardar_inventario(editado)
    st.success("Inventario guardado en inventario_himalayan.json")

pesos_zona = {k: 0.0 for k in ZONAS}
for fila in editado:
    if fila.get("llevar", True):
        z = fila.get("zona")
        g = fila.get("gramos") or 0.0
        if z in pesos_zona:
            pesos_zona[z] += float(g) / 1000.0

izq_kg = pesos_zona["del_izq"] + pesos_zona["tras_izq_b1"] + pesos_zona["tras_izq_b2"]
der_kg = pesos_zona["del_der"] + pesos_zona["tras_der_b1"] + pesos_zona["tras_der_b2"]
del_kg = pesos_zona["del_izq"] + pesos_zona["del_der"]
tras_kg = (
    pesos_zona["tras_izq_b1"]
    + pesos_zona["tras_izq_b2"]
    + pesos_zona["tras_der_b1"]
    + pesos_zona["tras_der_b2"]
)
carga_total_kg = izq_kg + der_kg
diff_lat = izq_kg - der_kg
masa_total_kg = MOTO_PESO_KG + peso_nafta + peso_piloto + carga_total_kg

st.subheader("2. Balance y pesos")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Equipaje activo", f"{carga_total_kg:.2f} kg")
c2.metric("Izquierda vs. Derecha", f"{izq_kg:.2f} / {der_kg:.2f} kg", delta=f"{diff_lat:+.2f} kg")
c3.metric("Delantero vs. Trasero", f"{del_kg:.2f} / {tras_kg:.2f} kg")
c4.metric("Masa total en marcha", f"{masa_total_kg:.1f} kg", delta=f"Nafta: {peso_nafta:.1f} kg")

if abs(diff_lat) > tolerancia_lat:
    lado = "izquierdo" if diff_lat > 0 else "derecho"
    st.warning(f"Desbalance lateral de {abs(diff_lat):.2f} kg cargado hacia el lado {lado}.")
else:
    st.success("Carga lateral equilibrada dentro de la tolerancia.")

st.subheader("3. Representación visual en la moto")
col_izq, col_der = st.columns([2.2, 1])

with col_izq:
    tab1, tab2, tab3, tab4 = st.tabs(["Lateral Izq.", "Lateral Der.", "Frente", "Trasera"])
    for tab, v_key in [
        (tab1, "lat_izq"),
        (tab2, "lat_der"),
        (tab3, "frente"),
        (tab4, "trasera"),
    ]:
        with tab:
            ruta_img = IMG_DIR / f"{v_key}.png"
            st.pyplot(dibujar_vista(v_key, pesos_zona, ruta_img if ruta_img.exists() else None), use_container_width=True)

with col_der:
    st.markdown("**Peso por compartimento**")
    for k, desc in ZONAS.items():
        st.write(f"- **{desc}:** {pesos_zona[k]:.2f} kg")
