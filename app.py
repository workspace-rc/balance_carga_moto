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
    "del_estribor": "Delantera Estribor 🟢 (18×28×10 cm)",
    "del_babor": "Delantera Babor 🔴 (18×28×10 cm)",
    "est_estribor_1": "Estribor 🟢 — Estanco 1 (5L)",
    "est_estribor_2": "Estribor 🟢 — Estanco 2 (5L)",
    "est_babor_1": "Babor 🔴 — Estanco 1 (5L)",
    "est_babor_2": "Babor 🔴 — Estanco 2 (5L)",
}

ESTANCOS_OPCIONES = {
    "ninguno": "Ninguno",
    "est_estribor_1": "Estribor 🟢 — Estanco 1",
    "est_estribor_2": "Estribor 🟢 — Estanco 2",
    "est_babor_1": "Babor 🔴 — Estanco 1",
    "est_babor_2": "Babor 🔴 — Estanco 2",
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

    if vista_key == "lat_babor":
        if not usar_imagen:
            ax.add_patch(patches.Circle((24, 23), 10, fill=False, lw=2.5, edgecolor="#222"))
            ax.add_patch(patches.Circle((76, 23), 9, fill=False, lw=2.5, edgecolor="#222"))
            ax.plot([24, 43, 70, 76], [23, 42, 41, 23], color="#222", lw=3)
            ax.add_patch(patches.Ellipse((47, 44), 16, 7, facecolor="#d9e2ec", edgecolor="#222"))
            cajas = [
                ("Del. Babor 🔴", 31, 27, 9.5, 11, pesos_zona["del_babor"]),
                ("Est. 1 🔴", 55.5, 28, 8.8, 9.5, pesos_zona["est_babor_1"]),
                ("Est. 2 🔴", 65.5, 28, 8.8, 9.5, pesos_zona["est_babor_2"]),
            ]
        else:
            cajas = [
                ("Del. Babor 🔴", w * 0.27, h * 0.50, w * 0.10, h * 0.15, pesos_zona["del_babor"]),
                ("Est. 1 🔴", w * 0.56, h * 0.45, w * 0.08, h * 0.16, pesos_zona["est_babor_1"]),
                ("Est. 2 🔴", w * 0.65, h * 0.45, w * 0.08, h * 0.16, pesos_zona["est_babor_2"]),
            ]

    elif vista_key == "lat_estribor":
        if not usar_imagen:
            ax.add_patch(patches.Circle((76, 23), 10, fill=False, lw=2.5, edgecolor="#222"))
            ax.add_patch(patches.Circle((24, 23), 9, fill=False, lw=2.5, edgecolor="#222"))
            ax.plot([24, 30, 57, 76], [23, 41, 42, 23], color="#222", lw=3)
            ax.add_patch(patches.Ellipse((53, 44), 16, 7, facecolor="#d9e2ec", edgecolor="#222"))
            cajas = [
                ("Est. 2 🟢", 25.5, 28, 8.8, 9.5, pesos_zona["est_estribor_2"]),
                ("Est. 1 🟢", 35.5, 28, 8.8, 9.5, pesos_zona["est_estribor_1"]),
                ("Del. Estribor 🟢", 59.5, 27, 9.5, 11, pesos_zona["del_estribor"]),
            ]
        else:
            cajas = [
                ("Est. 2 🟢", w * 0.27, h * 0.45, w * 0.08, h * 0.16, pesos_zona["est_estribor_2"]),
                ("Est. 1 🟢", w * 0.36, h * 0.45, w * 0.08, h * 0.16, pesos_zona["est_estribor_1"]),
                ("Del. Estribor 🟢", w * 0.63, h * 0.50, w * 0.10, h * 0.15, pesos_zona["del_estribor"]),
            ]

    elif vista_key == "frente":
        if not usar_imagen:
            ax.add_patch(patches.Rectangle((46, 15), 8, 28, facecolor="#cbd2d9", edgecolor="#222", lw=2))
            ax.add_patch(patches.Circle((50, 46), 6, facecolor="#e4e7eb", edgecolor="#222", lw=2))
            ax.plot([34, 66], [51, 51], color="#222", lw=3)
            cajas = [
                ("Estribor 🟢", 24, 28, 13, 14, pesos_zona["del_estribor"]),
                ("Babor 🔴", 63, 28, 13, 14, pesos_zona["del_babor"]),
            ]
        else:
            cajas = [
                ("Estribor 🟢", w * 0.34, h * 0.52, w * 0.09, h * 0.14, pesos_zona["del_estribor"]),
                ("Babor 🔴", w * 0.57, h * 0.52, w * 0.09, h * 0.14, pesos_zona["del_babor"]),
            ]

    elif vista_key == "trasera":
        tras_est = pesos_zona["est_estribor_1"] + pesos_zona["est_estribor_2"]
        tras_bab = pesos_zona["est_babor_1"] + pesos_zona["est_babor_2"]
        if not usar_imagen:
            ax.add_patch(patches.Rectangle((45, 22), 10, 22, facecolor="#cbd2d9", edgecolor="#222", lw=2))
            ax.add_patch(patches.Circle((50, 22), 9, fill=False, edgecolor="#222", lw=2.5))
            cajas = [
                ("Estribor 🟢\n(2×5L)", 22, 26, 16, 14, tras_est),
                ("Babor 🔴\n(2×5L)", 62, 26, 16, 14, tras_bab),
            ]
        else:
            cajas = [
                ("Estribor 🟢 (2×5L)", w * 0.33, h * 0.45, w * 0.11, h * 0.16, tras_est),
                ("Babor 🔴 (2×5L)", w * 0.56, h * 0.45, w * 0.11, h * 0.16, tras_bab),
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
st.caption("Convención náutica: Babor 🔴 (izquierda) y Estribor 🟢 (derecha) · Estancos de 5 L · Delanteras 18×28×10 cm.")

with st.sidebar:
    st.header("Parámetros de salida")
    peso_piloto = st.number_input("Peso piloto + equipo personal (kg)", 45.0, 180.0, 80.0, 1.0)
    pct_nafta = st.slider("Combustible en tanque (%)", 0, 100, 80, 5)
    tolerancia_lat = st.slider("Tolerancia desbalance Babor/Estribor (kg)", 0.2, 4.0, 1.0, 0.2)

    st.divider()
    st.subheader("Alojamiento (bajada pareada)")
    baja_estribor = st.selectbox(
        "Estanco a bajar en Estribor 🟢",
        options=["ninguno", "est_estribor_1", "est_estribor_2"],
        index=1,
        format_func=lambda k: ESTANCOS_OPCIONES[k],
    )
    baja_babor = st.selectbox(
        "Estanco a bajar en Babor 🔴",
        options=["ninguno", "est_babor_1", "est_babor_2"],
        index=1,
        format_func=lambda k: ESTANCOS_OPCIONES[k],
    )

    st.divider()
    st.subheader("Capturas de las vistas")
    for k, titulo in [
        ("lat_babor", "Lateral Babor 🔴"),
        ("lat_estribor", "Lateral Estribor 🟢"),
        ("frente", "Frente"),
        ("trasera", "Trasera"),
    ]:
        up = st.file_uploader(titulo, type=["png", "jpg", "jpeg"], key=f"up_{k}")
        if up is not None:
            destino = IMG_DIR / f"{k}.png"
            destino.write_bytes(up.getvalue())

peso_nafta = (TANQUE_LITROS * (pct_nafta / 100.0)) * DENSIDAD_NAFTA_KG_L

st.subheader("1. Equipaje del viaje (marcá lo que llevás, completá pesos en gramos y bolsa interna)")
editado = st.data_editor(
    st.session_state.inventario,
    num_rows="dynamic",
    use_container_width=True,
    column_config={
        "llevar": st.column_config.CheckboxColumn("Llevar", default=True),
        "item": st.column_config.TextColumn("Ítem", required=True),
        "gramos": st.column_config.NumberColumn("Peso (g)", min_value=0, step=50, required=True),
        "zona": st.column_config.SelectboxColumn(
            "Ubicación",
            options=list(ZONAS.keys()),
            format_func=lambda z: ZONAS[z],
            required=True,
        ),
        "bolsa_interna": st.column_config.CheckboxColumn("Bolsa interna (del.)", default=False),
    },
    key="editor_items",
)

col_g1, col_g2 = st.columns([1, 5])
with col_g1:
    if st.button("Guardar inventario"):
        st.session_state.inventario = editado
        guardar_inventario(editado)
        st.success("Guardado en inventario_himalayan.json")

pesos_zona = {k: 0.0 for k in ZONAS}
pesos_interna_zona = {"del_estribor": 0.0, "del_babor": 0.0}
items_bolsa_interna = []

for fila in editado:
    if fila.get("llevar", True):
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

# Simulación de bajada en alojamiento (1 estanco por banda)
baja_est_kg = pesos_zona.get(baja_estribor, 0.0) if baja_estribor != "ninguno" else 0.0
baja_bab_kg = pesos_zona.get(baja_babor, 0.0) if baja_babor != "ninguno" else 0.0
diff_alojamiento = (estribor_kg - baja_est_kg) - (babor_kg - baja_bab_kg)

st.subheader("2. Balance en ruta y en alojamiento")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Equipaje en ruta", f"{carga_total_kg:.2f} kg")
c2.metric("Estribor 🟢 vs. Babor 🔴", f"{estribor_kg:.2f} / {babor_kg:.2f} kg", delta=f"{diff_lat:+.2f} kg (E-B)")
c3.metric("Delantero vs. Trasero", f"{del_kg:.2f} / {tras_kg:.2f} kg")
c4.metric("Masa total en marcha", f"{masa_total_kg:.1f} kg", delta=f"Nafta: {peso_nafta:.1f} kg")

if abs(diff_lat) > tolerancia_lat:
    lado = "Estribor 🟢" if diff_lat > 0 else "Babor 🔴"
    st.warning(f"Desbalance lateral en ruta de {abs(diff_lat):.2f} kg hacia {lado}.")
else:
    st.success("Carga lateral en ruta dentro de la tolerancia.")

st.info(
    f"**Bajada al alojamiento:** {ESTANCOS_OPCIONES[baja_estribor]} ({baja_est_kg:.2f} kg) + "
    f"{ESTANCOS_OPCIONES[baja_babor]} ({baja_bab_kg:.2f} kg) · "
    f"Desbalance residual en moto estacionada: **{abs(diff_alojamiento):.2f} kg**."
)

st.subheader("3. Representación visual en la moto")
col_izq, col_der = st.columns([2.2, 1])

with col_izq:
    tab1, tab2, tab3, tab4 = st.tabs(["Lateral Babor 🔴", "Lateral Estribor 🟢", "Frente", "Trasera"])
    for tab, v_key in [
        (tab1, "lat_babor"),
        (tab2, "lat_estribor"),
        (tab3, "frente"),
        (tab4, "trasera"),
    ]:
        with tab:
            ruta_img = IMG_DIR / f"{v_key}.png"
            st.pyplot(dibujar_vista(v_key, pesos_zona, ruta_img if ruta_img.exists() else None), use_container_width=True)

with col_der:
    st.markdown("**Peso por compartimento**")
    for k, desc in ZONAS.items():
        marca_baja = " *(baja en alojamiento)*" if k in (baja_estribor, baja_babor) and k != "ninguno" else ""
        st.write(f"- **{desc}:** {pesos_zona[k]:.2f} kg{marca_baja}")

    st.markdown("**Bolsa interna (alforjas delanteras)**")
    total_interna_kg = pesos_interna_zona["del_estribor"] + pesos_interna_zona["del_babor"]
    st.write(f"- Total bolsa interna: **{total_interna_kg:.2f} kg**")
    for nombre_item, zona_desc, gr in items_bolsa_interna:
        st.write(f"  - {nombre_item} ({gr:.0f} g) — *{zona_desc}*")
