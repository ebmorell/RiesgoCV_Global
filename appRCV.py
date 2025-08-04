import streamlit as st
import math

st.set_page_config(page_title="Calculadora de Riesgo Cardiovascular (SCORE2)", layout="centered")

st.title("🫀 Calculadora de Riesgo Cardiovascular a 10 años")
st.markdown("Modelo simplificado basado en **SCORE2**, con ajustes para pacientes con **VIH**.")

# Función de cálculo
def calcular_riesgo_SCORE2(edad, sexo, fumador, pas, col_total, hdl, vih=False, cd4=None, viremia=None, ip=False):
    beta_edad = 0.35
    beta_fumador = 0.65
    beta_pas = 0.25
    beta_col = 0.22
    beta_hdl = 0.30

    edad_factor = (edad - 50) / 5
    pas_factor = (pas - 120) / 20
    col_factor = (col_total - 200) / 40
    hdl_factor = (50 - hdl) / 10

    B = (
        edad_factor * beta_edad +
        fumador * beta_fumador +
        pas_factor * beta_pas +
        col_factor * beta_col +
        hdl_factor * beta_hdl
    )

    S0 = 0.95
    B_ref = 6.3

    riesgo_base = 1 - S0 ** (math.exp(B - B_ref))

    if vih:
        multiplicador = 1.5
        if cd4 is not None and cd4 < 350:
            multiplicador = 1.8
        if viremia is not None and viremia > 200:
            multiplicador = 2.0
        if ip:
            riesgo_base += 0.01
        riesgo_base *= multiplicador

    riesgo_final = max(0, min(riesgo_base, 1.0))
    return round(riesgo_final * 100, 1)

# Entradas del usuario
st.header("Datos clínicos")

edad = st.slider("Edad", 40, 69, 50)
sexo = st.radio("Sexo", options=["Mujer", "Hombre"])
fumador = st.radio("¿Fumador actual?", options=["No", "Sí"])
pas = st.slider("Presión arterial sistólica (mmHg)", 90, 200, 130)
col_total = st.slider("Colesterol total (mg/dL)", 100, 300, 200)
hdl = st.slider("Colesterol HDL (mg/dL)", 20, 100, 50)

st.header("¿La persona vive con VIH?")
vih = st.checkbox("Tiene infección por VIH")

cd4 = viremia = ip = None
if vih:
    cd4 = st.number_input("CD4 actual (cél/µL)", min_value=0, max_value=1500, value=500)
    viremia = st.number_input("Carga viral (copias/mL)", min_value=0, max_value=1000000, value=20)
    ip = st.checkbox("¿En tratamiento con inhibidores de la proteasa?")

# Botón de cálculo
if st.button("Calcular riesgo"):
    sexo_num = 1 if sexo == "Hombre" else 0
    fumador_num = 1 if fumador == "Sí" else 0

    riesgo = calcular_riesgo_SCORE2(
        edad=edad,
        sexo=sexo_num,
        fumador=fumador_num,
        pas=pas,
        col_total=col_total,
        hdl=hdl,
        vih=vih,
        cd4=cd4,
        viremia=viremia,
        ip=ip
    )

    st.success(f"🔎 Riesgo cardiovascular estimado a 10 años: **{riesgo}%**")

    if riesgo < 5:
        st.info("✅ Riesgo bajo")
    elif riesgo < 10:
        st.warning("⚠️ Riesgo moderado")
    else:
        st.error("🚨 Riesgo alto")
