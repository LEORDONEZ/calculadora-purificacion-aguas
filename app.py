import streamlit as st
import pandas as pd
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import math

# Importamos el "cerebro matemático" desde nuestro nuevo módulo
from mezcla_rapida_mecanica import ejecutar_calculos_turbina 

# Configuración básica de la página
st.set_page_config(page_title="Calculadora PROYECTO-AGUAS", layout="wide")

# Título principal
st.title("💧 Planta de Purificación de Aguas")
st.markdown("---")

# Menú de navegación lateral
st.sidebar.header("Menú de Navegación")
opcion = st.sidebar.radio(
    "Selecciona el proceso a diseñar:",
    ("1. Aireación (En desarrollo)", "2. Mezcla Rápida Mecánica")
)

# Estructura lógica según la opción seleccionada
if opcion == "1. Aireación (En desarrollo)":
    st.subheader("Módulo de Aireación")
    st.info("Este módulo está en construcción. Aquí irán los cálculos para fuentes, bandejas, cascadas, etc.")

elif opcion == "2. Mezcla Rápida Mecánica":
    st.subheader("Diseño de Mezcladores Rápidos Mecánicos con Turbina")
    st.write("Ingrese los parámetros de diseño para calcular las dimensiones y la potencia.")
    
    st.markdown("---")
    
    # 1. SECCIÓN DE REFERENCIAS (Cuadros Informativos)
    st.markdown("### 📊 Tablas de Referencia para el Diseño")
    
    # Usamos columnas para poner las tablas una al lado de la otra
    col_ref1, col_ref2 = st.columns(2)
    
    with col_ref1:
        st.markdown("**Cuadro 3.1: Constante K para Impulsores**")
        datos_k = {
            "Tipo de Impulsor": [
                "Hélice, pitch cuadrado, 3 aletas", "Hélice, pitch dos, 3 aletas",
                "Turbina, 6 aletas planas", "Turbina, 6 aletas curvas",
                "Turbina ventilador, 6 aletas", "Turbina, 6 aletas punta de flecha",
                "Turbina paletas planas, 2 paletas", "Turbina impulsor encerrado, 6 aletas curvas",
                "Turbina impulsor encerrado con estator sin bafles"
            ],
            "Valor de K": [0.32, 1.00, 6.30, 4.80, 1.65, 4.00, 1.70, 1.08, 1.12]
        }
        df_k = pd.DataFrame(datos_k)
        st.dataframe(df_k, hide_index=True)

    with col_ref2:
        st.markdown("**Criterios de la AWWA (Tiempo vs Gradiente)**")
        datos_awwa = {
            "Tiempo de Retención (s)": ["20", "30", "40", "> 40"],
            "Gradiente G (s⁻¹)": [1000, 900, 790, 700]
        }
        df_awwa = pd.DataFrame(datos_awwa)
        st.table(df_awwa)

    st.markdown("---")
    
    # 2. SECCIÓN DE ENTRADA DE DATOS (Inputs)
    st.markdown("### ⚙️ Ingreso de Parámetros del Proyecto")
    
    col_input1, col_input2 = st.columns(2)
    
    with col_input1:
        # Campos numéricos
        caudal_L_s = st.number_input("Caudal de diseño (L/s)", min_value=0.1, value=500.0, step=10.0)
        temp_agua = st.number_input("Temperatura media del agua (°C)", min_value=0.0, value=15.0, step=1.0)
        dosis_alumbre = st.number_input("Dosis óptima de alumbre (mg/L)", min_value=0.0, value=50.0, step=1.0)
        
    with col_input2:
        # Menú desplegable para seleccionar la turbina y obtener su K
        tipo_turbina = st.selectbox(
            "Seleccione el tipo de turbina a utilizar:",
            options=df_k["Tipo de Impulsor"].tolist()
        )
        
        # Filtramos el valor de K automáticamente
        k_seleccionado = df_k.loc[df_k["Tipo de Impulsor"] == tipo_turbina, "Valor de K"].values[0]
        st.info(f"Constante **K** seleccionada: **{k_seleccionado}**")
        
    st.markdown("---")
    
# 3. EJECUCIÓN Y RESULTADOS
    if st.button("🚀 Calcular Dimensiones y Generar Gráfico", type="primary"):
        
        # Llamamos a la función. Ahora nos devuelve DOS cosas: el texto y la imagen.
        procedimiento_texto, imagen_resultado = ejecutar_calculos_turbina(caudal_L_s, temp_agua, dosis_alumbre, k_seleccionado)
        
        st.success("¡Cálculos finalizados!")
        
        # Creamos dos columnas para mostrar los resultados organizados
        col_res1, col_res2 = st.columns([1, 1.2]) # La segunda columna un poco más ancha
        
        with col_res1:
            # 1. Mostramos el procedimiento matemático
            st.markdown(procedimiento_texto)
            
        with col_res2:
            # 2. Mostramos la imagen
            st.markdown("### 🖼️ Plano Dimensional")
            if imagen_resultado is not None:
                st.image(imagen_resultado, caption="Dimensiones aplicadas al tanque de mezcla", use_column_width=True)
            else:
                st.error("No se pudo cargar la imagen. Revisa que 'Captura de pantalla 2026-05-23 144924.jpg' esté en la misma carpeta que tus archivos .py.")