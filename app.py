# app.py
# Calculadora Territorial Alimentaria - Streamlit app
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="Calculadora Territorial Alimentaria", page_icon="🌾", layout="centered")

st.title("🌾 Calculadora Territorial Alimentaria")
st.markdown(
    "Estima la superficie necesaria para alimentar a una persona según su consumo diario "
    "y el tipo de terreno. Valores por defecto: mancha urbana de Puebla (220.44 km²) y población 2,805,462."
)

# --- Sidebar: parámetros globales (editable) ---
st.sidebar.header("Parámetros del área (editable)")
superficie_default = 220.44
poblacion_default = 2805462
superficie_area = st.sidebar.number_input("Superficie del área (km²)", value=float(superficie_default), min_value=0.01, format="%.2f")
poblacion_area = st.sidebar.number_input("Población del área", value=int(poblacion_default), min_value=1, step=1)

st.sidebar.markdown("---")
st.sidebar.markdown("**Supuestos de rendimiento (ha por unidad anual)**")
st.sidebar.write("Carne, Vegetales, Cereales, Lácteos (valores por defecto ajustables).")

# Rendimientos (puedes editarlos)
r_carne = st.sidebar.number_input("ha por kg carne (año)", value=0.007, format="%.6f")
r_vegetales = st.sidebar.number_input("ha por kg vegetales (año)", value=0.001, format="%.6f")
r_cereales = st.sidebar.number_input("ha por kg cereales (año)", value=0.0008, format="%.6f")
r_lacteos = st.sidebar.number_input("ha por litro lácteos (año)", value=0.002, format="%.6f")

# --- Entradas principales ---
st.header("🍽️ Ingreso de consumo diario (promedio por persona)")
col1, col2 = st.columns(2)
with col1:
    carne_dia = st.number_input("🥩 Kg carne / día", min_value=0.0, value=0.2, step=0.05, format="%.2f")
    vegetales_dia = st.number_input("🥕 Kg vegetales / día", min_value=0.0, value=0.5, step=0.05, format="%.2f")
with col2:
    cereales_dia = st.number_input("🌾 Kg cereales / día", min_value=0.0, value=0.4, step=0.05, format="%.2f")
    lacteos_dia = st.number_input("🥛 L leche / día", min_value=0.0, value=0.3, step=0.05, format="%.2f")

tipo_terreno = st.selectbox("🏞️ Tipo de terreno", options=["temporal", "tecnificado"], index=0)
calcular = st.button("Calcular")

# --- Lógica de cálculo ---
if calcular:
    # consumo anual
    carne_anual = carne_dia * 365
    vegetales_anual = vegetales_dia * 365
    cereales_anual = cereales_dia * 365
    lacteos_anual = lacteos_dia * 365

    # hectáreas por alimento
    ha_por_alimento = {
        "Carne (ha)": carne_anual * r_carne,
        "Vegetales (ha)": vegetales_anual * r_vegetales,
        "Cereales (ha)": cereales_anual * r_cereales,
        "Lácteos (ha)": lacteos_anual * r_lacteos,
    }

    ha_necesarias = sum(ha_por_alimento.values())

    if ha_necesarias <= 0:
        st.error("Debes ingresar algún consumo mayor a 0 para calcular.")
    else:
        # si tecnificado, rinde para 5 personas -> equivalencia de reducir ha/persona entre 5
        if tipo_terreno == "tecnificado":
            ha_ajustada = ha_necesarias / 5.0
        else:
            ha_ajustada = ha_necesarias

        km2_por_persona = ha_ajustada * 0.01  # 1 ha = 0.01 km²

        if km2_por_persona == 0:
            st.error("Resultado nulo (división por cero). Revisa entradas.")
        else:
            personas_por_km2 = 1.0 / km2_por_persona
            personas_area = personas_por_km2 * superficie_area
            manchas_necesarias = p = (poblacion_area / personas_area) if personas_area > 0 else float("inf")

            # Resultados principales
            st.subheader("📊 Resultados")
            cols = st.columns(3)
            cols[0].metric("Tierra por persona (ha)", f"{ha_ajustada:.3f}")
            cols[1].metric("Km² por persona", f"{km2_por_persona:.5f}")
            cols[2].metric("Personas / km²", f"{int(personas_por_km2):,}")

            st.markdown(f"- Con toda el área ({superficie_area} km²) se podrían alimentar **{int(personas_area):,}** personas.")
            st.markdown(f"- Para cubrir la población de **{int(poblacion_area):,}** se necesitarían **{manchas_necesarias:.2f}** manchas urbanas de ese tamaño.")

            # Gráfico
            st.subheader("📈 Distribución de hectáreas por tipo de alimento (ha por persona/año)")
            df = pd.DataFrame.from_dict(ha_por_alimento, orient='index', columns=['ha'])
            df.index.name = 'Alimento'
            st.bar_chart(df['ha'])

            # Tabla detallada y descarga
            st.subheader("🧾 Datos detallados")
            df_detalle = df.reset_index().rename(columns={'index': 'Alimento', 'ha': 'Hectáreas'})
            df_detalle['Hectáreas (ajustada por terreno)'] = df_detalle['Hectáreas'] * (1.0/5.0 if tipo_terreno == "tecnificado" else 1.0)
            st.dataframe(df_detalle)

            csv = df_detalle.to_csv(index=False).encode('utf-8')
            st.download_button("⬇️ Descargar resultados (CSV)", data=csv, file_name="resultados_calculadora_tierra.csv", mime="text/csv")
