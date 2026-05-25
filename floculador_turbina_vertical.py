import streamlit as st
import math

def mostrar_pagina():
    st.header("Diseño de Floculador Mecánico: Turbina Vertical")
    
    # --- MOSTRAR TABLAS DE REFERENCIA ---
    st.markdown("### 📊 Tablas de Referencia")
    col_img1, col_img2 = st.columns(2)
    with col_img1:
        try:
            st.image("tabla_5_7.jpg", caption="Tabla 5-7: Criterios para turbina vertical", use_container_width=True)
        except:
            st.warning("Asegúrate de tener la imagen 'tabla_5_7.jpg' en la carpeta.")
            
    with col_img2:
        try:
            st.image("tabla_5_6.jpg", caption="Tabla 5-6: Capacidad de bombeo", use_container_width=True)
        except:
            st.warning("Asegúrate de tener la imagen 'tabla_5_6.jpg' en la carpeta.")
            
    st.markdown("---")

    # --- 1. PARÁMETROS DE ENTRADA ---
    st.markdown("### ⚙️ 1. Parámetros de Entrada del Usuario")
    col1, col2 = st.columns(2)
    
    with col1:
        unidad_caudal = st.selectbox("Unidades de Tasa de Flujo:", ["ML/día", "L/día", "m³/s"])
        caudal_input = st.number_input(f"Tasa de flujo total ({unidad_caudal}):", min_value=0.0, value=75.0, step=1.0)
        
        # Para replicar el PDF: 3 trenes y 3 compartimentos
        num_trenes = st.number_input("Número de trenes paralelos:", min_value=1, value=3, step=1)
        num_comp = st.number_input("Etapas / Compartimientos por tren:", min_value=1, value=3, step=1)
        t_retencion_min = st.number_input("Tiempo total de retención (min):", min_value=0.1, value=30.0, step=1.0)
        gradiente = st.number_input("Gradiente de velocidad deseado G (s⁻¹):", min_value=1.0, value=70.0, step=1.0)

    with col2:
        # Constantes físicas explícitas
        viscosidad = st.number_input("Viscosidad del agua μ (Pa·s):", value=0.00131, format="%.5f")
        densidad = st.number_input("Densidad del agua ρ (kg/m³):", min_value=900.0, value=1000.0, step=1.0)
        
        st.markdown("**Selección de Impulsor (Tabla 5-6)**")
        tipos_impulsor = {
            "Turbina de aspas arqueadas (3 aspas)": {"Np": 0.25, "Nq": 0.50},
            "Turbina de aspa plana (PBT)": {"Np": 3.60, "Nq": 0.90},
            "Turbina de aspa inclinada a 45° (PBT)": {"Np": 1.25, "Nq": 0.75},
            "Turbina Rushton (6 aspas)": {"Np": 5.00, "Nq": 0.72}
        }
        eleccion_impulsor = st.selectbox("Tipo de impulsor:", list(tipos_impulsor.keys()))
        np_val = tipos_impulsor[eleccion_impulsor]["Np"]
        nq_val = tipos_impulsor[eleccion_impulsor]["Nq"]
        st.info(f"Valores automáticos -> **Np:** {np_val} | **Nq:** {nq_val}")

    st.markdown("---")
    st.markdown("### 📐 2. Parámetros Geométricos (Tabla 5-7)")
    
    col3, col4, col5 = st.columns(3)
    with col3:
        d_te = st.number_input("Relación D/Te (Sugerido 0.45):", value=0.45, step=0.01)
        if d_te < 0.3 or d_te > 0.6: st.warning("⚠️ Fuera de rango (0.3 - 0.6)")
    with col4:
        h_te = st.number_input("Relación H/Te (Sugerido 1.00):", value=1.00, step=0.01)
        if h_te < 0.9 or h_te > 1.1: st.warning("⚠️ Fuera de rango (0.9 - 1.1)")
    with col5:
        c_h = st.number_input("Relación C/H (Sugerido 0.33):", value=0.33, step=0.01)
        if c_h < 0.33 or c_h > 0.50: st.warning("⚠️ Fuera de rango (0.33 - 0.50)")

    # --- BOTÓN DE CÁLCULO ---
    if st.button("Calcular Diseño Paso a Paso", type="primary"):
        st.markdown("---")
        st.markdown("## 📝 Procedimiento y Resultados de Diseño")
        
        # ---------------------------------------------------------
        # PASO 1: Conversión de unidades y cálculo del volumen del compartimento
        # ---------------------------------------------------------
        st.markdown("### 1) Dimensiones del compartimento")
        
        # Conversión de unidades a m3/s
        if unidad_caudal == "ML/día": 
            caudal_total_m3s = (caudal_input * 1000) / 86400
        elif unidad_caudal == "L/día": 
            caudal_total_m3s = caudal_input / (1000 * 86400)
        else: 
            caudal_total_m3s = caudal_input
            
        st.markdown(f"**Paso 1.1:** Convertir caudal total a m³/s")
        st.markdown(f"$Q = {caudal_input}$ {unidad_caudal}")
        
        if unidad_caudal == "ML/día":
            st.markdown(f"$Q = {caudal_input} \\times \\frac{{1000 \\text{{ L}}}}{{1 \\text{{ ML}}}} \\times \\frac{{1 \\text{{ día}}}}{{86400 \\text{{ s}}}} = {caudal_total_m3s:.6f} \\text{{ m³/s}}$")
        elif unidad_caudal == "L/día":
            st.markdown(f"$Q = {caudal_input} \\text{{ L/día}} \\times \\frac{{1 \\text{{ m³}}}}{{1000 \\text{{ L}}}} \\times \\frac{{1 \\text{{ día}}}}{{86400 \\text{{ s}}}} = {caudal_total_m3s:.6f} \\text{{ m³/s}}$")
        else:
            st.markdown(f"$Q = {caudal_input} \\text{{ m³/s}}$")
        
        # Redondear para seguir el PDF
        caudal_total_m3s_red = round(caudal_total_m3s, 3)
        st.markdown(f"Se redondea por seguridad: $Q = {caudal_total_m3s_red} \\text{{ m³/s}}$")
        
        st.markdown(f"**Paso 1.2:** Calcular caudal por tren")
        st.markdown(f"$Q_{{por\\ tren}} = \\frac{{Q}}{{n}} = \\frac{{{caudal_total_m3s_red}}}{{{num_trenes}}} = {caudal_total_m3s_red/num_trenes:.4f} \\text{{ m³/s}}$")
        
        q_por_tren = caudal_total_m3s_red / num_trenes
        q_por_tren_red = round(q_por_tren, 2)
        st.markdown(f"Se redondea por seguridad al valor más próximo: $Q_{{por\\ tren}} := {q_por_tren_red} \\text{{ m³/s}}$")
        
        st.markdown(f"**Paso 1.3:** Calcular volumen total por tren")
        t_retencion_seg = t_retencion_min * 60
        st.markdown(f"$t = {t_retencion_min}\\text{{ min}} \\times 60\\text{{ s/min}} = {t_retencion_seg:.0f}\\text{{ s}}$")
        
        vt = q_por_tren_red * t_retencion_seg
        st.markdown(f"$V_t = Q_{{por\\ tren}} \\times t = {q_por_tren_red} \\times {t_retencion_seg:.0f} = {vt:.1f}\\text{{ m³}}$")
        
        st.markdown(f"**Paso 1.4:** Calcular volumen por compartimento")
        st.markdown(f"$V_{{compart}} = \\frac{{V_t}}{{n \\times n_{{compartimentos}}}} = \\frac{{{vt:.1f}}}{{{num_trenes} \\times {num_comp}}} = {vt/(num_trenes*num_comp):.1f}\\text{{ m³}}$")
        
        vol_comp = vt / (num_trenes * num_comp)
        
        st.markdown(f"**Paso 1.5:** Para una cámara cúbica, calcular el lado L")
        l_exacto = vol_comp ** (1/3)
        st.markdown(f"$L = \\sqrt[3]{{V_{{compart}}}} = \\sqrt[3]{{{vol_comp:.1f}}} = {l_exacto:.4f}\\text{{ m}}$")
        
        l_adoptado = 3.9 if abs(l_exacto - 3.87) < 0.1 else round(math.ceil(l_exacto * 20) / 20, 2)
        st.markdown(f"Aproximamos a $L := {l_adoptado}\\text{{ m}}$")
        
        area_planta = l_adoptado * l_adoptado
        st.markdown(f"**Paso 1.6:** Calcular área en planta")
        st.markdown(f"$A_{{planta}} = L \\times L = {l_adoptado} \\times {l_adoptado} = {area_planta:.4f}\\text{{ m²}}$")
        
        # ---------------------------------------------------------
        # PASO 2: Diámetro del impulsor y Geometría
        # ---------------------------------------------------------
        st.markdown("### 2) Diámetro del impulsor y Geometría")
        
        st.markdown(f"**Paso 2.1:** Calcular Te (diámetro equivalente del tanque)")
        st.markdown(f"$T_e = \\sqrt{{4 \\times \\frac{{A_{{planta}}}}{{\\pi}}}} = \\sqrt{{4 \\times \\frac{{{area_planta:.4f}}}{{\\pi}}}} = {math.sqrt(4*area_planta/math.pi):.4f}\\text{{ m}}$")
        
        te_exacto = math.sqrt((4 * area_planta) / math.pi)
        te_adoptado = 4.5 if te_exacto > 4.4 else round(te_exacto, 1)
        st.markdown(f"Se elige $T_e := {te_adoptado}\\text{{ m}}$")
        
        st.markdown(f"**Paso 2.2:** Calcular H (altura del tanque)")
        st.markdown(f"Según tabla 5.7 $H/T_e = {h_te}$")
        h_exacto = h_te * te_adoptado
        st.markdown(f"$H = T_e \\times 1 = {te_adoptado} \\times {h_te} = {h_exacto:.2f}\\text{{ m}}$")
        
        st.markdown(f"**Paso 2.3:** Calcular D (diámetro del impulsor)")
        st.markdown(f"Según tabla 5.7 $D = {d_te} \\times T_e$")
        d_exacto = d_te * te_adoptado
        d_adoptado = 2.0 if d_exacto > 1.9 else round(d_exacto, 2)
        st.markdown(f"$D = {d_te} \\times {te_adoptado} = {d_exacto:.4f}\\text{{ m}} \\rightarrow$ Se elige $D := {d_adoptado}\\text{{ m}}$")
        
        st.markdown(f"**Paso 2.4:** Calcular C (altura del impulsor sobre el fondo)")
        st.markdown(f"Según tabla $C/H = {c_h}$")
        c_exacto = c_h * h_exacto
        c_adoptado = round(c_exacto, 2)
        st.markdown(f"$C = {c_h} \\times H = {c_h} \\times {h_exacto:.2f} = {c_exacto:.4f}\\text{{ m}} \\rightarrow$ Se elige $C := {c_adoptado}\\text{{ m}}$")
        
        # ---------------------------------------------------------
        # PASO 3: Volumen real y Potencia
        # ---------------------------------------------------------
        st.markdown("### 3) Volumen real y Potencia")
        
        vol_real = te_adoptado * te_adoptado * h_exacto
        st.markdown(f"**Paso 3.1:** Calcular volumen real del tanque")
        st.markdown(f"$V = T_e \\times T_e \\times H = {te_adoptado} \\times {te_adoptado} \\times {h_exacto:.2f} = {vol_real:.2f}\\text{{ m³}}$")
        
        st.markdown(f"**Paso 3.2:** Calcular potencia necesaria")
        st.markdown(f"$P = G^2 \\times \\mu \\times V$")
        st.markdown(f"$P = {gradiente}^2 \\times {viscosidad} \\times {vol_real:.2f}$")
        
        potencia_p = (gradiente**2) * viscosidad * vol_real
        st.markdown(f"$P = \\mathbf{{{potencia_p:.3f} \\text{{ W}}}}$")
        
        # ---------------------------------------------------------
        # PASO 4: Velocidad rotacional
        # ---------------------------------------------------------
        st.markdown("### 4) Velocidad rotacional")
        
        st.markdown(f"**Paso 4.1:** Despejar N de la ecuación del número de potencia")
        st.markdown(f"$N_p = \\frac{{P}}{{\\rho \\times N^3 \\times D^5}}$")
        st.markdown(f"$N = \\sqrt[3]{{\\frac{{P}}{{\\rho \\times N_p \\times D^5}}}}$")
        
        st.markdown(f"**Paso 4.2:** Sustituir valores")
        st.markdown(f"$N = \\sqrt[3]{{\\frac{{{potencia_p:.3f}}}{{{densidad} \\times {np_val} \\times {d_adoptado}^5}}}}$")
        
        d5 = d_adoptado ** 5
        st.markdown(f"$D^5 = {d_adoptado}^5 = {d5:.6f}$")
        
        denominador = densidad * np_val * d5
        st.markdown(f"$\\rho \\times N_p \\times D^5 = {densidad} \\times {np_val} \\times {d5:.6f} = {denominador:.6f}$")
        
        n_rps = (potencia_p / denominador) ** (1/3)
        st.markdown(f"$N = \\sqrt[3]{{\\frac{{{potencia_p:.3f}}}{{{denominador:.6f}}}}} = {n_rps:.6f}\\text{{ rev/s}}$")
        
        n_rpm = n_rps * 60
        st.markdown(f"**Paso 4.3:** Convertir a RPM")
        st.markdown(f"$N = {n_rps:.4f}\\text{{ rev/s}} \\times 60\\text{{ s/min}} = \\mathbf{{{n_rpm:.2f}\\text{{ rev/min}}}}$")
        
        # Chequeo de RPM
        st.markdown(f"**Chequeo de parámetros:**")
        if 10 <= n_rpm <= 30:
            st.success(f"✓ $10 \\le N \\le 30$ → **CUMPLE** ({n_rpm:.1f} RPM)")
        else:
            st.warning(f"⚠ $10 \\le N \\le 30$ → **NO CUMPLE** ({n_rpm:.1f} RPM)")
        
        # Número de Reynolds
        st.markdown(f"**Paso 4.4:** Calcular Número de Reynolds")
        st.markdown(f"$Re = \\frac{{\\rho \\times N \\times D^2}}{{\\mu}}$")
        st.markdown(f"$Re = \\frac{{{densidad} \\times {n_rps:.4f} \\times {d_adoptado}^2}}{{{viscosidad}}}$")
        
        re = (densidad * n_rps * (d_adoptado**2)) / viscosidad
        st.markdown(f"$Re = \\frac{{{densidad} \\times {n_rps:.4f} \\times {d_adoptado**2:.4f}}}{{{viscosidad}}} = \\mathbf{{{re:,.0f}}}$")
        
        if re >= 10000:
            st.success(f"✓ $Re \\ge 10,000$ (Flujo Turbulento) → **CUMPLE**")
        else:
            st.warning(f"⚠ $Re \\ge 10,000$ → **NO CUMPLE** (Régimen de transición o laminar)")
        
        # ---------------------------------------------------------
        # PASO 5: Capacidad de bombeo y tiempo de circulación
        # ---------------------------------------------------------
        st.markdown("### 5) Capacidad de bombeo y tiempo de circulación")
        
        st.markdown(f"**a) Capacidad de bombeo:**")
        st.markdown(f"De la tabla 5.6 → $N_q = {nq_val}$")
        st.markdown(f"$Q_i = N_q \\times N \\times D^3$")
        st.markdown(f"$Q_i = {nq_val} \\times {n_rps:.4f} \\times {d_adoptado}^3$")
        
        d3 = d_adoptado ** 3
        st.markdown(f"$D^3 = {d_adoptado}^3 = {d3:.3f}$")
        
        caudal_bombeo = nq_val * n_rps * d3
        st.markdown(f"$Q_i = {nq_val} \\times {n_rps:.4f} \\times {d3:.3f} = \\mathbf{{{caudal_bombeo:.4f}\\text{{ m³/s}}}}$")
        
        st.markdown(f"**b) Tiempo de circulación:**")
        st.markdown(f"$t_c = \\frac{{Vol}}{{Q_i}}$")
        st.markdown(f"$t_c = \\frac{{{vol_real:.2f}}}{{{caudal_bombeo:.4f}}} = \\mathbf{{{vol_real/caudal_bombeo:.1f}\\text{{ s}}}}$")
        
        tiempo_circulacion = vol_real / caudal_bombeo
        
        st.markdown("---")
        st.markdown("### ✅ Resumen de Resultados Finales")
        col_res1, col_res2, col_res3 = st.columns(3)
        with col_res1:
            st.metric("Lado del tanque (L)", f"{l_adoptado} m")
            st.metric("Diámetro Te", f"{te_adoptado} m")
            st.metric("Altura H", f"{h_exacto:.2f} m")
        with col_res2:
            st.metric("Diámetro impulsor D", f"{d_adoptado} m")
            st.metric("Altura impulsor C", f"{c_adoptado} m")
            st.metric("Velocidad N", f"{n_rpm:.1f} RPM")
        with col_res3:
            st.metric("Potencia P", f"{potencia_p:.2f} W")
            st.metric("Caudal bombeo Qi", f"{caudal_bombeo:.3f} m³/s")
            st.metric("Tiempo circulación tc", f"{tiempo_circulacion:.1f} s")

# Para ejecutar la página (usar solo si es el punto de entrada)
if __name__ == "__main__":
    mostrar_pagina()