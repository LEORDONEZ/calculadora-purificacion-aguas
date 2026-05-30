import streamlit as st
import math

def mostrar_ejemplo_4_7():
    st.title("🌊 Ejemplo 4.7: Floculador Hidráulico de Flujo Horizontal")
    st.info("Diseño de un floculador de pantallas con deducción estricta de geometría y pérdidas de carga según el texto guía.")
    
    st.markdown("""
    **Enunciado base (Pág. 102):**
    Determinar las características básicas de un floculador hidráulico de flujo horizontal para un caudal de 70 L/s.
    """)
    
    st.markdown("---")
    st.subheader("📥 1. Datos de Entrada y Parámetros Iniciales")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("**Datos Hidráulicos Base:**")
        Q_Ls = st.number_input("Caudal de diseño Q (L/s):", value=70.0, step=5.0)
        v = st.number_input("Velocidad de flujo v (m/s):", value=0.20, step=0.01)
        t_min = st.number_input("Tiempo de retención t (min):", value=30.0, step=1.0)
        
    with col2:
        st.markdown("**Viscosidad Cinemática (ν):**")
        modo_visco = st.radio("Método de cálculo:", ["Por Temperatura (°C)", "Ingreso Manual"])
        if modo_visco == "Por Temperatura (°C)":
            temp = st.number_input("Temperatura del agua (°C):", value=15.0, step=1.0)
            mu = 0.001779 / (1 + 0.03368 * temp + 0.000221 * (temp**2))
            nu = mu / 1000.0
            st.info(f"ν calculada: {nu:.6e} m²/s")
        else:
            nu = st.number_input("Viscosidad ν (m²/s):", value=1.139e-6, format="%e")
            
    with col3:
        st.markdown("**Criterios Físicos Asumidos:**")
        # AQUI ESTÁ LA CORRECCIÓN: El usuario ingresa Le, y N se calcula.
        L_efectiva_input = st.number_input("Longitud efectiva del canal Le (m):", value=2.40, step=0.10)
        espesor_pantalla = st.number_input("Espesor de pantallas e (m):", value=0.03, step=0.01)
        n_manning = st.number_input("Coef. rugosidad Manning (n):", value=0.013, format="%.3f")
        k_curva = st.number_input("Coef. pérdida por curva (k):", value=3.0, step=0.1)

    st.markdown("---")
    
    if st.button("🚀 Ejecutar Memoria de Cálculo", type="primary"):
        # ==========================================
        # CÁLCULOS MATEMÁTICOS
        # ==========================================
        Q_m3s = Q_Ls / 1000.0
        t_seg = t_min * 60.0
        gravedad = 9.81
        
        # 1 y 2. Volumen y Longitud total
        Vol = Q_m3s * t_seg
        L_total = v * t_seg
        
        # 3. Sección Transversal
        Area = Vol / L_total
        
        # 4. Análisis del ancho (b) y el tirante (d)
        d_tentativo = Area / 0.45
        if d_tentativo < 0.90:
            b_adoptado = Area  # Matemáticamente hace que d = 1.0
            d_adoptado = 1.0
            condicion_d = True
        else:
            b_adoptado = 0.45
            d_adoptado = d_tentativo
            condicion_d = False
            
        # 5. Altura total
        H_tanque = d_adoptado + 0.30
        
        # 6. Espacio Libre
        espacio_libre = 1.5 * b_adoptado
        
        # 7. Número de canales (N)
        N_canales = L_total / L_efectiva_input
        
        # 8. Longitud física estructural del tanque (L)
        L_tanque = (N_canales * b_adoptado) + ((N_canales - 1) * espesor_pantalla)
        
        # 9. Pérdidas de Energía (Fricción y Curvas)
        N_curvas = N_canales - 1
        Perimetro = b_adoptado + 2 * d_adoptado
        Radio_H = Area / Perimetro
        
        hf = ((n_manning * v)**2 * L_total) / (Radio_H**(4/3))
        h_curvas = k_curva * N_curvas * (v**2) / (2 * gravedad)
        H_perdida_total = hf + h_curvas
        
        # 10. Gradiente
        G = math.sqrt((gravedad * H_perdida_total) / (nu * t_seg))
        Gt = G * t_seg
        
        # ==========================================
        # IMPRESIÓN DEL PROCEDIMIENTO PASO A PASO
        # ==========================================
        st.subheader("📝 Procedimiento de Cálculo Paso a Paso")
        
        st.markdown(f"**Paso 1: Calcular el volumen del tanque ($V$)**")
        st.latex(r"V = Q \times t")
        st.markdown(f"$$V = ({Q_m3s:.3f} \\text{{ m}}^3/\\text{{s}}) \\times ({t_seg:,.0f} \\text{{ s}}) = {Vol:.2f} \\text{{ m}}^3$$")
        
        st.markdown(f"**Paso 2: Calcular la Longitud Total del recorrido ($L_{{total}}$)**")
        st.latex(r"L_{total} = v \times t")
        st.markdown(f"$$L_{{total}} = {v} \\text{{ m/s}} \\times {t_seg:,.0f} \\text{{ s}} = {L_total:,.2f} \\text{{ m}}$$")
        
        st.markdown(f"**Paso 3: Área de la sección transversal de un canal ($A$)**")
        st.latex(r"A = \frac{V}{L_{total}} \quad \text{o también} \quad A = \frac{Q}{v}")
        st.markdown(f"$$A = \\frac{{{Vol:.2f}}}{{{L_total:.2f}}} = {Area:.2f} \\text{{ m}}^2$$")
        
        st.markdown(f"**Paso 4: Distancia entre bafles ($b$) y Tirante de agua ($d$)**")
        st.markdown("Para la distancia entre bafles ($b$) se recomienda probar inicialmente con **0.45 m**.")
        st.markdown(f"$$d_{{tentativo}} = \\frac{{A}}{{0.45}} = \\frac{{{Area:.2f}}}{{0.45}} = {d_tentativo:.2f} \\text{{ m}}$$")
        
        if condicion_d:
            st.warning(f"⚠️ Como $d = {d_tentativo:.2f} \\text{{ m}}$ es menor que $0.90 \\text{{ m}}$, se adopta para el ancho $b$ el mismo valor numérico del área, para forzar que $d$ sea $1.00 \\text{{ m}}$.")
            st.markdown(f"$$b = {b_adoptado:.2f} \\text{{ m}} \\quad \\Rightarrow \\quad d = \\frac{{{Area:.2f}}}{{{b_adoptado:.2f}}} = {d_adoptado:.2f} \\text{{ m}}$$")
        else:
            st.success(f"✅ Como $d = {d_tentativo:.2f} \\text{{ m}}$ es $\\ge 0.90 \\text{{ m}}$, se conserva el ancho $b = 0.45 \\text{{ m}}$.")
        
        st.markdown(f"**Paso 5: Profundidad Total del Tanque ($H$)**")
        st.markdown("Se asume un borde libre de **0.3 m** por seguridad.")
        st.latex(r"H = d + 0.3")
        st.markdown(f"$$H = {d_adoptado:.2f} + 0.3 = {H_tanque:.2f} \\text{{ m}}$$")
        
        st.markdown(f"**Paso 6: Espacio libre entre los tabiques y la pared**")
        st.latex(r"\text{Espacio Libre} = 1.5 \times b")
        st.markdown(f"$$\\text{{Espacio Libre}} = 1.5 \\times {b_adoptado:.2f} = {espacio_libre:.3f} \\text{{ m}}$$")
        
        st.markdown(f"**Paso 7: Número de Canales ($N$)**")
        st.markdown(f"Asumiendo una longitud efectiva de canal $L_e = {L_efectiva_input:.2f} \\text{{ m}}$, dividimos la longitud total recorrida para hallar los canales.")
        st.latex(r"N = \frac{L_{total}}{L_e}")
        st.markdown(f"$$N = \\frac{{{L_total:.2f}}}{{{L_efectiva_input:.2f}}} = {N_canales:.0f} \\text{{ canales}}$$")

        st.markdown(f"**Paso 8: Longitud física del tanque ($L$)**")
        st.markdown("Se calcula sumando el ancho de todos los canales más el espesor de las pantallas.")
        st.latex(r"L = N \times b + (N - 1) \times e")
        st.markdown(f"$$L = {N_canales:.0f} \\times {b_adoptado:.2f} + ({N_canales:.0f} - 1) \\times {espesor_pantalla:.2f} = {L_tanque:.2f} \\text{{ m}}$$")

        st.markdown(f"**Paso 9: Radio Hidráulico ($R$)**")
        st.latex(r"P = b + 2d \quad ; \quad R = \frac{A}{P}")
        st.markdown(f"$$P = {b_adoptado:.2f} + 2({d_adoptado:.2f}) = {Perimetro:.2f} \\text{{ m}}$$")
        st.markdown(f"$$R = \\frac{{{Area:.2f}}}{{{Perimetro:.2f}}} = {Radio_H:.4f} \\text{{ m}}$$")
        
        st.markdown(f"**Paso 10: Pérdidas de Energía (Fricción y Curvas)**")
        st.markdown(f"Pérdida de fricción ($h_f$) con ecuación de Manning y Pérdida por {N_curvas:.0f} curvas ($h_c$):")
        st.markdown(f"$$h_f = \\frac{{({n_manning} \\times {v})^2 \\times {L_total}}}{{({Radio_H:.4f})^{{4/3}}}} = {hf:.4f} \\text{{ m}}$$")
        st.markdown(f"$$h_c = \\frac{{{k_curva} \\times {N_curvas:.0f} \\times ({v})^2}}{{2 \\times {gravedad}}} = {h_curvas:.4f} \\text{{ m}}$$")
        st.markdown(f"**Pérdida Total ($H_{{total}}$)** = ${hf:.4f} + {h_curvas:.4f} = {H_perdida_total:.4f} \\text{{ m}}$")
        
        st.markdown(f"**Paso 11: Gradiente de Velocidad ($G$) y Número de Camp ($G \cdot t$)**")
        st.latex(r"G = \sqrt{\frac{g \cdot H_{total}}{\nu \cdot t}}")
        st.markdown(f"$$G = \\sqrt{{\\frac{{{gravedad} \\times {H_perdida_total:.4f}}}{{{nu:.6e} \\times {t_seg:,.0f}}}}} = {G:.1f} \\text{{ s}}^{{-1}}$$")
        
        # ==========================================
        # VERIFICACIÓN DE NORMATIVA
        # ==========================================
        st.markdown("---")
        st.subheader("✅ Verificación de Parámetros Normativos")
        
        if 20 <= t_min <= 40:
            st.success(f"**Tiempo de Retención:** {t_min:.1f} min. Cumple la norma (20 - 40 min).")
        else:
            st.error(f"**Tiempo de Retención:** {t_min:.1f} min. NO cumple la norma (20 - 40 min).")
            
        if 0.1 <= v <= 0.6:
            st.success(f"**Velocidad de flujo:** {v:.2f} m/s. Cumple la norma (0.1 - 0.6 m/s).")
        else:
            st.warning(f"**Velocidad de flujo:** {v:.2f} m/s. Fuera del rango óptimo recomendado.")
            
        if 10 <= G <= 70:
            st.success(f"**Gradiente de velocidad (G):** {G:.1f} s⁻¹. Cumple la norma (10 - 70 s⁻¹).")
        else:
            st.error(f"**Gradiente de velocidad (G):** {G:.1f} s⁻¹. NO cumple la norma (10 - 70 s⁻¹).")
            
        if 10000 <= Gt <= 100000:
            st.success(f"**Número de Camp (Gt):** {Gt:,.0f}. Cumple la norma (10,000 - 100,000).")
        else:
            st.warning(f"**Número de Camp (Gt):** {Gt:,.0f}. Fuera del rango típico (10,000 - 100,000).")