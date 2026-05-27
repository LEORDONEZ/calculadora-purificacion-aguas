import streamlit as st
import pandas as pd
from PIL import Image

# Importamos nuestros "cerebros matemáticos"
from mezcla_rapida_mecanica import ejecutar_calculos_turbina 
from evaluacion_capacidad import calcular_capacidad_inversa
from evaluacion_desempeno import calcular_desempeno_3132
from problema_3134 import calcular_potencia_reynolds_3134
import floculador_turbina_vertical
import floculador_mecanico_paletas 
import floculador_diseno_automatico
import ejercicio1_floculador

st.set_page_config(page_title="Calculadora PROYECTO-AGUAS", layout="wide")

st.title("💧 Planta de Purificación de Aguas")
st.markdown("---")

st.sidebar.header("Menú de Navegación")
opcion = st.sidebar.radio(
    "Seleccione el proceso:",
    ("1. Aireación", "2. Mezcla Rápida Mecánica", "3. Floculación")
)

if opcion == "1. Aireación (En desarrollo)":
    st.subheader("Módulo de Aireación")
    st.info("Este módulo está en construcción.")

elif opcion == "2. Mezcla Rápida Mecánica":
    st.subheader("Diseño y Evaluación de Mezcladores Rápidos con Turbina")
    
    # Crear las pestañas
    tab1, tab2, tab3, tab4 = st.tabs(["Diseño Directo", "Calculadora Inversa (Ej. 3.11)", "Evaluación de Desempeño (Prob. 3.13.2)", "Potencia y Reynolds (Prob. 3.13.4)"])
    
    # ==========================================================
    # PESTAÑA 1: DISEÑO DIRECTO (con selección de t y G)
    # ==========================================================
    with tab1:
        st.markdown("### 📊 Tablas de Referencia para el Diseño")
        col_ref1, col_ref2 = st.columns(2)
        
        with col_ref1:
            datos_k = {
                "Tipo de Impulsor": ["Hélice, pitch cuadrado, 3 aletas", "Hélice, pitch dos, 3 aletas", "Turbina, 6 aletas planas", "Turbina, 6 aletas curvas", "Turbina ventilador, 6 aletas", "Turbina, 6 aletas punta de flecha", "Turbina paletas planas, 2 paletas", "Turbina impulsor encerrado, 6 aletas curvas", "Turbina impulsor encerrado con estator sin bafles"],
                "Valor de K": [0.32, 1.00, 6.30, 4.80, 1.65, 4.00, 1.70, 1.08, 1.12]
            }
            df_k = pd.DataFrame(datos_k)
            st.dataframe(df_k, hide_index=True)

        with col_ref2:
            datos_awwa = {"Tiempo de Retención (s)": ["20", "30", "40", "> 40"], "Gradiente G (s⁻¹)": [1000, 900, 790, 700]}
            st.table(pd.DataFrame(datos_awwa))

        st.markdown("---")
        
        # ==========================================================
        # NUEVA SECCIÓN: SELECCIÓN DE PARÁMETROS t y G
        # ==========================================================
        st.markdown("### 🎯 Selección de Parámetros de Mezcla (t y G)")
        
        # Opción para elegir entre tabla AWWA o valores personalizados
        modo_parametros = st.radio(
            "Seleccione el método para definir t y G:",
            ["Usar tabla AWWA (recomendado)", "Ingresar valores personalizados"],
            horizontal=True
        )
        
        if modo_parametros == "Usar tabla AWWA (recomendado)":
            opcion_awwa = st.selectbox(
                "Seleccione la combinación según AWWA:",
                [
                    "Opción 1: t = 20 s,  G = 1000 s⁻¹ | Mezcla rápida estándar",
                    "Opción 2: t = 30 s,  G = 900 s⁻¹  | Mezcla moderada",
                    "Opción 3: t = 40 s,  G = 790 s⁻¹  | Mezcla lenta",
                    "Opción 4: t = 45 s,  G = 700 s⁻¹  | Mezcla muy lenta"
                ],
                index=0,
                help="Según recomendaciones de AWWA (American Water Works Association)"
            )
            # Extraer el número de opción (1, 2, 3 o 4)
            opcion_numero = int(opcion_awwa.split(":")[0].split(" ")[1])
            t_personalizado = None
            G_personalizado = None
        else:
            col_tg1, col_tg2 = st.columns(2)
            with col_tg1:
                t_personalizado = st.number_input(
                    "Tiempo de retención (t) en segundos", 
                    min_value=1.0, 
                    max_value=120.0, 
                    value=20.0, 
                    step=1.0
                )
            with col_tg2:
                G_personalizado = st.number_input(
                    "Gradiente de velocidad (G) en s⁻¹", 
                    min_value=100.0, 
                    max_value=2000.0, 
                    value=1000.0, 
                    step=50.0
                )
            opcion_numero = 1  # valor por defecto (no se usará)
        
        st.markdown("---")
        
        # ==========================================================
        # SECCIÓN EXISTENTE: INGRESO DE PARÁMETROS DEL PROYECTO
        # ==========================================================
        st.markdown("### ⚙️ Ingreso de Parámetros del Proyecto")
        
        col_input1, col_input2 = st.columns(2)
        
        with col_input1:
            st.markdown("**Caudal de diseño:**")
            c_col1, c_col2 = st.columns([2, 1])
            with c_col1:
                caudal_input = st.number_input("Valor", min_value=0.0001, value=500.0, step=10.0, format="%.4f", label_visibility="collapsed")
            with c_col2:
                unidad_caudal = st.selectbox("Unidad", ["L/s", "m³/s", "ML/día"], label_visibility="collapsed")
            
            # Conversión a L/s interno
            if unidad_caudal == "L/s": 
                caudal_L_s_interno = caudal_input
            elif unidad_caudal == "m³/s": 
                caudal_L_s_interno = caudal_input * 1000.0
            else: 
                caudal_L_s_interno = (caudal_input * 1000000.0) / 86400.0
            
            dosis_alumbre = st.number_input("Dosis óptima de alumbre (mg/L)", min_value=0.0, value=50.0, step=1.0)
            eficiencia_motor = st.number_input("Eficiencia del motor eléctrico (%)", min_value=1.0, max_value=100.0, value=80.0, step=1.0)

        with col_input2:
            tipo_turbina = st.selectbox("Seleccione el tipo de turbina:", options=df_k["Tipo de Impulsor"].tolist())
            k_seleccionado = df_k.loc[df_k["Tipo de Impulsor"] == tipo_turbina, "Valor de K"].values[0]
            
            st.markdown("**Parámetro de Viscosidad Dinámica (μ):**")
            modo_visco = st.radio("Método:", ("Calcular por Temperatura", "Ingreso Manual"))
            if modo_visco == "Calcular por Temperatura":
                temp = st.number_input("Temperatura (°C)", value=15.0)
                viscosidad_mu = 0.001779 / (1 + 0.03368 * temp + 0.000221 * (temp ** 2))
            else:
                viscosidad_mu = st.number_input("Viscosidad (kg/m·s)", value=0.001139, format="%.6f")

        # ==========================================================
        # BOTÓN DE CÁLCULO - AQUÍ ESTÁ LA LLAMADA A LA FUNCIÓN
        # ==========================================================
        if st.button("🚀 Calcular Dimensiones", type="primary"):
            # Llamada a la función con los nuevos parámetros
            texto, imagen = ejecutar_calculos_turbina(
                caudal_L_s=caudal_L_s_interno,
                viscosidad_mu=viscosidad_mu,
                dosis_alumbre=dosis_alumbre,
                k_seleccionado=k_seleccionado,
                eficiencia_motor=eficiencia_motor,
                opcion_awwa=opcion_numero if modo_parametros == "Usar tabla AWWA (recomendado)" else None,
                t_personalizado=t_personalizado if modo_parametros != "Usar tabla AWWA (recomendado)" else None,
                G_personalizado=G_personalizado if modo_parametros != "Usar tabla AWWA (recomendado)" else None
            )
            st.markdown(texto)
            if imagen: 
                st.image(imagen)

    # ==========================================================
    # PESTAÑA 2: NUEVA CALCULADORA INVERSA (EJEMPLO 3.11)
    # ==========================================================
    with tab2:
        st.markdown("### 🔄 Evaluación de Capacidad de un Agitador Existente")
        st.write("Ingrese los datos de un agitador para descubrir qué caudal máximo puede purificar y la potencia de motor requerida (Basado en el Ejemplo 3.11).")
        
        col_inv1, col_inv2 = st.columns(2)
        
        with col_inv1:
            d_inv = st.number_input("Diámetro del impulsor (m)", value=0.5, step=0.1)
            mu_inv = st.number_input("Viscosidad del agua (kg/m·s)", value=0.001139, format="%.6f")
            nre_inv = st.number_input("Número de Reynolds de operación", min_value=100000, value=500000, step=50000)
            eficiencia_inv = st.number_input("Eficiencia del motor (fracción, ej. 0.62)", min_value=0.1, max_value=1.0, value=0.62, step=0.05)
            
        with col_inv2:
            k_inv = st.number_input("Constante K del impulsor (ej. 6.3 para 6 aletas)", value=6.3, step=0.1)
            g_inv = st.number_input("Gradiente de velocidad G requerido (s⁻¹)", value=700, step=10)
            t_inv = st.number_input("Tiempo de retención en tanque (minutos)", value=1.0, step=0.1)
            
        st.markdown("---")
        
        if st.button("📊 Calcular Capacidad de Tratamiento", type="primary"):
            resultado_inverso = calcular_capacidad_inversa(d_inv, mu_inv, k_inv, nre_inv, g_inv, t_inv, eficiencia_inv)
            st.success("¡Ingeniería Inversa ejecutada con éxito!")
            st.markdown(resultado_inverso)

    with tab3:
        st.subheader("Evaluación de Desempeño de Turbinas (Problema 3.13.2)")
        st.info("Esta sección evalúa el comportamiento (Potencia, G, Reynolds) de un mezclador ya dimensionado y en operación.")
        
        col_d1, col_d2 = st.columns(2)
        with col_d1:
            d_impulsor_eval = st.number_input("Diámetro del impulsor (d) [m]:", value=2.0, step=0.1)
            D_tanque_eval = st.number_input("Diámetro del tanque (D) [m]:", value=6.0, step=0.1)
            H_agua_eval = st.number_input("Altura del agua en el tanque (H) [m]:", value=6.0, step=0.1)
        with col_d2:
            rpm_eval = st.number_input("Velocidad de rotación (RPM):", value=30.0, step=1.0)
            k_eval = st.number_input("Constante de la turbina (K) [Ej. 6.30 para 6 aspas planas]:", value=6.30)
            viscosidad_eval = st.number_input("Viscosidad (Pa·s) [Ej. 0.000798 para 30°C]:", value=0.000798, format="%f")
            
        if st.button("Calcular Desempeño (Problema 3.13.2)"):
            calcular_desempeno_3132(d_impulsor_eval, D_tanque_eval, H_agua_eval, rpm_eval, k_eval, viscosidad_eval)
    with tab4:
        st.subheader("Cálculo de Potencia y Reynolds (Problema 3.13.4)")
        st.info("A partir del gradiente (G) y el volumen (V), se calcula la potencia del motor requerida y se verifica el régimen de mezcla (Reynolds).")
        
        col_p1, col_p2 = st.columns(2)
        with col_p1:
            G_3134 = st.number_input("Gradiente de velocidad (G) [s⁻¹]:", value=1000.0, step=10.0)
            V_3134 = st.number_input("Volumen del tanque (V) [m³]:", value=9.0, step=0.5)
            d_3134 = st.number_input("Diámetro del impulsor (d) [m]:", value=0.7, step=0.1)
        with col_p2:
            eff_3134 = st.number_input("Eficiencia del motor (Ej. 0.60 para 60%):", value=0.60, step=0.05)
            k_3134 = st.number_input("Constante de turbina (K):", value=6.30)
            visc_3134 = st.number_input("Viscosidad (Pa·s) [Ej. 0.001002]:", value=0.001002, format="%f")
            
        if st.button("Calcular Problema 3.13.4"):
            calcular_potencia_reynolds_3134(G_3134, V_3134, d_3134, eff_3134, visc_3134, k_3134)

elif opcion == "3. Floculación":
    st.title("💧 3. Floculación")
    st.markdown("Módulos para el diseño de unidades de floculación.")
    
    # Creamos pestañas
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "⚙️ Floculador Mecánico (Paletas)", 
        "🔄 Floculador Turbina Vertical",
        "🎯 Diseño Automático (Paletas)",  # ¡NUEVA!
        "Ejercicio 1 (María Paula)",
        "📚 En desarrollo"
    ])
    
    with tab1:
        # Floculador mecánico de paletas
        floculador_mecanico_paletas.mostrar_pagina()
        
    with tab2:
        # Floculador de turbina vertical (solo una vez)
        floculador_turbina_vertical.mostrar_pagina()

    with tab3:  # NUEVO - Diseño automático
        floculador_diseno_automatico.mostrar_diseno_automatico()

    with tab4:
        ejercicio1_floculador.mostrar_ejercicio()

        
    with tab5:
        st.info("🚧 Módulos en desarrollo:")
        st.markdown("""
        - Floculador hidráulico de flujo horizontal
        - Floculador de pantallas (Alcolado)
        - Floculador de flujo vertical
        - Comparador de alternativas
        """)
        