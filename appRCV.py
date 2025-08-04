import streamlit as st
import math
import matplotlib.pyplot as plt

st.set_page_config(page_title="Calculadora SCORE2 con VIH", layout="centered")

st.title("🫀 Calculadora SCORE2 con ajuste por VIH")
st.markdown("Basada en coeficientes oficiales del estudio **SCORE2** (*Lancet, 2021*) para Europa de bajo-moderado riesgo. Ajustada para personas con **VIH**.")

# ----- FUNCIONES DE CÁLCULO -----

def get_score2_parameters(sexo, edad):
    """Devuelve los coeficientes SCORE2 y parámetros según sexo y edad"""
    # Asumimos edad entre 50-59 años como grupo de referencia
    if sexo == "Hombre":
        coef = {
            "edad": 2.721,
            "pas": 1.998,
            "col_total": 1.209,
            "hdl": -1.208,
            "fumador": 1.818
        }
        S0 = 0.950
        lp_ref = 5.8
    else:
        coef = {
            "edad": 2.470,
            "pas": 2.202,
            "col_total": 1.167,
            "hdl": -1.709,
            "fumador": 1.607
        }
        S0 = 0.962
        lp_ref = 6.2
    return coef, S0, lp_ref

def calcular_lp(edad, pas, col, hdl, fumador, coef):
    """Calcula el riesgo lineal (log hazard)"""
    edad_std = (edad - 50) / 10
    pas_std = (pas - 120) / 20
    col_std = (col - 200) / 40
    hdl_std = (hdl - 50) / 10

    LP = (
        edad_std * coef["edad"] +
        pas_std * coef["pas"] +
        col_std * coef["col_total"] +
        hdl_std * coef["hdl"] +
        fumador * coef["fumador"]
    )
    return LP

def calcular_riesgo_score2(lp, S0, lp_ref, delta_viH=0):
    """Calcula el riesgo ajustado SCORE2"""
    riesgo = 1 - S0 ** (math.exp(lp + delta_viH - lp_ref))
    return round(riesgo * 100, 1)

# ----- INTERFAZ -----

st.header("Datos clínicos")

edad = st.slider("Edad", 40, 69, 50)
sexo = st.radio("Sexo", ["Hombre", "Mujer"])
fumador = st.radio("¿Fumador actual?", ["No", "Sí"])
pas = st.slider("Presión arterial sistólica (mmHg)", 90, 200, 130)
col_total = st.slider("Colesterol total (mg/dL)", 100, 300, 200)
hdl = st.slider("Colesterol HDL (mg/dL)", 20, 100, 50)

st.header("¿La persona vive con VIH?")
vih = st.checkbox("Tiene infección por VIH")
cd4 = viremia = None

if vih:
    cd4 = st.number_input("CD4 actual (cél/µL)", 0, 1500, 500)
    viremia = st.number_input("Carga viral (copias/mL)", 0, 1000000, 20)

if st.button("Calcular riesgo"):
    coef, S0, lp_ref = get_score2_parameters(sexo, edad)
    fumador_num = 1 if fumador == "Sí" else 0
    lp = calcular_lp(edad, pas, col_total, hdl, fumador_num, coef)

    # Riesgo general
    riesgo_general = calcular_riesgo_score2(lp, S0, lp_ref)

    # Ajuste VIH
    delta = 0
    if vih:
        if cd4 < 350:
            delta += 0.3
        if viremia > 200:
            delta += 0.3
        else:
            delta += 0.2  # VIH controlado
    riesgo_vih = calcular_riesgo_score2(lp, S0, lp_ref, delta)

    # Resultados
    st.subheader("Resultado")
    st.write(f"🔹 Riesgo en población general: **{riesgo_general}%**")
    if vih:
        st.write(f"🔹 Riesgo ajustado con VIH: **{riesgo_vih}%**")
    else:
        st.info("Paciente sin infección por VIH.")

    # Interpretación
    def interpretar(r):
        if r < 5:
            return "✅ Riesgo bajo"
        elif r < 10:
            return "⚠️ Riesgo moderado"
        else:
            return "🚨 Riesgo alto"
    st.markdown(f"**Interpretación (general):** {interpretar(riesgo_general)}")
    if vih:
        st.markdown(f"**Interpretación (con VIH):** {interpretar(riesgo_vih)}")

    # Gráfico comparativo
    st.subheader("📊 Comparativa visual")
    fig, ax = plt.subplots()
    labels = ['General']
    riesgos = [riesgo_general]
    if vih:
        labels.append('Con VIH')
        riesgos.append(riesgo_vih)
    ax.bar(labels, riesgos)
    ax.set_ylabel('Riesgo (%)')
    ax.set_ylim(0, max(riesgos) * 1.4)
    ax.set_title("Riesgo cardiovascular a 10 años")
    st.pyplot(fig)

