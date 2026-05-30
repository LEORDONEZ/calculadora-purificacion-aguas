import streamlit as st
import pandas as pd
from PIL import Image

# Importamos nuestros "cerebros matemáticos"
from mezcla_rapida_mecanica import ejecutar_calculos_turbina 
from evaluacion_capacidad import calcular_capacidad_inversa
from evaluacion_desempeno import calcular_desempeno_3132
from problema_3134 import calcular_potencia_reynolds_3134
from ejemplo_4_13 import mostrar_ejemplo_4_13
from ejemplo_4_7 import mostrar_ejemplo_4_7
from floculador_hidraulico_horizontal import calcular_floculador_dinamico
import floculador_turbina_vertical
import floculador_mecanico_paletas 
import floculador_diseno_automatico
import ejercicio1_floculador
from floculador_eje_vertical import mostrar_floculador_eje_vertical
from floculador_metodo_verificacion import calcular_floculador_hidraulico as calcular_floculador_verificacion

st.set_page_config(page_title="Calculadora PROYECTO-AGUAS", layout="wide")

st.title("💧 Planta de Purificación de Aguas")
st.markdown("---")

st.sidebar.header("Menú de Navegación")
opcion = st.sidebar.radio(
    "Seleccione el proceso:",
    ("1. Aireación", "2. Mezcla Rápida Mecánica", "3. Floculación", "4. Floculación Horizontal")
)

# ==========================================================
# 1. MÓDULO DE AIREACIÓN
# ==========================================================
if opcion == "1. Aireación":
    st.subheader("Módulo de Aireación")
    st.info("Este módulo está en construcción.")

# ==========================================================
# 2. MÓDULO DE MEZCLA RÁPIDA MECÁNICA
# ==========================================================
elif opcion == "2. Mezcla Rápida Mecánica":
    st.subheader("Diseño y Evaluación de Mezcladores Rápidos con Turbina")
    
    # Crear las pestañas
    tab1, tab2, tab3, tab4 = st.tabs([
        "Diseño Directo", 
        "Calculadora Inversa (Ej. 3.11)", 
        "Evaluación de Desempeño (Prob. 3.13.2)", 
        "Potencia y Reynolds (Prob. 3.13.4)"
    ])
    
    # PESTAÑA 1: DISEÑO DIRECTO (con selección de t y G)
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
        
        st.markdown("### 🎯 Selección de Parámetros de Mezcla (t y G)")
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
            opcion_numero = int(opcion_awwa.split(":")[0].split(" ")[1])
            t_personalizado = None
            G_personalizado = None
        else:
            col_tg1, col_tg2 = st.columns(2)
            with col_tg1:
                t_personalizado = st.number_input("Tiempo de retención (t) en segundos", min_value=1.0, max_value=120.0, value=20.0, step=1.0)
            with col_tg2:
                G_personalizado = st.number_input("Gradiente de velocidad (G) en s⁻¹", min_value=100.0, max_value=2000.0, value=1000.0, step=50.0)
            opcion_numero = 1
        
        st.markdown("---")
        st.markdown("### ⚙️ Ingreso de Parámetros del Proyecto")
        col_input1, col_input2 = st.columns(2)
        
        with col_input1:
            st.markdown("**Caudal de diseño:**")
            c_col1, c_col2 = st.columns([2, 1])
            with c_col1:
                caudal_input = st.number_input("Valor", min_value=0.0001, value=500.0, step=10.0, format="%.4f", label_visibility="collapsed")
            with c_col2:
                unidad_caudal = st.selectbox("Unidad", ["L/s", "m³/s", "ML/día"], label_visibility="collapsed")
            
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

        if st.button("🚀 Calcular Dimensiones", type="primary"):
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

    # PESTAÑA 2: CALCULADORA INVERSA (EJEMPLO 3.11)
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

    # PESTAÑA 3: EVALUACIÓN DE DESEMPEÑO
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

    # PESTAÑA 4: POTENCIA Y REYNOLDS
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

# ==========================================================
# 3. MÓDULO DE FLOCULACIÓN (MECÁNICA / VERTICAL)
# ==========================================================
elif opcion == "3. Floculación":
    st.title("💧 3. Floculación Mecánica")
    st.markdown("Módulos para el diseño de unidades de floculación mecánica.")
    
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "Floculador de paletas", 
        "Floculadores verticales", 
        "Diseño paletas", 
        "Floculadores Hpaletas eje 1", 
        "Floculadores Verticales (Ej 4.9)",
        "4.13 ejemplo paletas solo camara"
    ])
    
    with tab1:
        floculador_mecanico_paletas.mostrar_pagina()
        
    with tab2:
        floculador_turbina_vertical.mostrar_pagina()

    with tab3:  
        floculador_diseno_automatico.mostrar_diseno_automatico()

    with tab4:
        ejercicio1_floculador.mostrar_ejercicio()
    
    with tab5:
        mostrar_floculador_eje_vertical()

    with tab6:
        mostrar_ejemplo_4_13()

# ==========================================================
# 4. MÓDULO: FLOCULACIÓN HORIZONTAL (HIDRÁULICA)
# ==========================================================
elif opcion == "4. Floculación Horizontal":
    st.title("🌊 4. Floculación Horizontal (Hidráulica)")
    st.markdown("Módulos dedicados al análisis y dimensionamiento de floculadores de pantallas de flujo horizontal.")
    
    # Creación de las sub-pestañas
    tab_basico, tab_ej_horiz, tab_diseno_horiz = st.tabs([
        "4.7 Ejemplo Floculador Básico", 
        "4.11 Ejemplo Floculador Horizontal", 
        "4.12 Floculador Horizontal"
    ])
    
    with tab_basico:
        mostrar_ejemplo_4_7()

    with tab_ej_horiz:
        st.subheader("⚙️ Diseño Paramétrico: Floculador Horizontal (Ej. 4.11)")
        st.write("Calculadora avanzada de dimensionamiento según metodología de Romero Rojas.")
        
        col1, col2 = st.columns(2)
        
        with col1:
            q_unit_in = st.selectbox("Unidad de Caudal", ["m³/d", "L/s", "ML/día"], key="q_unit_411")
            q_val_in = st.number_input("Caudal de Diseño", value=10000.0, step=100.0, key="q_val_411")
            n_sec_in = st.number_input("Cantidad de Cámaras/Secciones", min_value=1, max_value=10, value=3, step=1, key="n_sec_411")
            t_total_in = st.number_input("Tiempo Total Floculación (min)", value=21.0, step=1.0, key="t_tot_411")
            
        with col2:
            opcion_visc_411 = st.radio("Método para Viscosidad Dinámica (μ):", ["Calcular por Temperatura (ºC)", "Ingresar Viscosidad Directamente"], key="opc_visc_411")
            temp_in_411 = 15.0
            visc_in_411 = 1.139e-3
            
            if opcion_visc_411 == "Calcular por Temperatura (ºC)":
                temp_in_411 = st.number_input("Temperatura del Agua (ºC)", value=15.0, step=1.0, key="temp_411")
            else:
                visc_in_411 = st.number_input("Viscosidad (Pa·s)", value=0.001139, format="%.6f", key="visc_411")
            
            h_in_411 = st.number_input("Profundidad Asumida H (m)", value=1.0, step=0.1, key="h_411")
            l_in_411 = st.number_input("Longitud del Floculador L (m)", value=10.0, step=1.0, key="l_411")
            f_friccion_411 = st.number_input("Coeficiente de Fricción de pantalla (f)", value=0.3, step=0.05, key="f_411")

        st.markdown("---")
        st.write("#### Asignación de Gradientes por Sección (s⁻¹)")
        
        cols_grad = st.columns(n_sec_in)
        gradientes_in = []
        for i in range(n_sec_in):
            with cols_grad[i]:
                valor_defecto = float(max(10, 50 - (i*15))) 
                g_in = st.number_input(f"G Cámara {i+1}", value=valor_defecto, step=1.0, key=f"grad_{i}_411")
                gradientes_in.append(g_in)
                
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Calcular Diseño Floculador (4.11)", type="primary", use_container_width=True, key="btn_411"):
            calcular_floculador_dinamico(
                Q_val=q_val_in, Q_unit=q_unit_in, 
                n_secciones=n_sec_in, gradientes=gradientes_in, 
                T_total_min=t_total_in, opcion_visc=opcion_visc_411, 
                temp_C=temp_in_411, visc_input=visc_in_411, 
                f_friccion=f_friccion_411, L_max=l_in_411, H_asumido=h_in_411
            )    

    with tab_diseno_horiz:
        st.subheader("🌊 Ejercicio 4.12: Mezcla Rápida con Resalto Hidráulico")
        st.markdown("Diseño de una unidad de mezcla rápida en canal rectangular")
        
        with st.expander("📖 Ver enunciado del problema"):
            st.markdown("""
            **Enunciado:** Diseñar una unidad de mezcla rápida con resalto hidráulico en un canal rectangular para las siguientes condiciones:
            - Caudal de diseño: 250 L/s
            - Ancho del canal: 0.60 m
            - Profundidad inicial: 0.15 m
            - Temperatura del agua: 15°C
            """)
        
        # Aquí llamas a tu función del floculador hidráulico, NO a calcular_ejercicio_412
        calcular_floculador_verificacion()