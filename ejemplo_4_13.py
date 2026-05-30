import streamlit as st
import math

def mostrar_ejemplo_4_13():
    st.title("📖 Ejemplo 4.13: Floculador de Paletas de Eje Vertical")
    st.info("Dimensionamiento de una cámara de floculación mecánica usando agitadores de paletas sobre un eje vertical.")
    
    st.markdown("""
    **Enunciado base (Pág. 117):**
    Dimensionar un floculador con agitador de paletas de eje vertical para un caudal de 10.000 m³/d, 
    gradiente de velocidad de 50 s⁻¹, tiempo de retención de siete minutos y viscosidad de 1.14 x 10⁻³ Pa·s.
    """)
    
    st.markdown("---")
    st.subheader("📥 1. Datos de Entrada del Problema")
    
    col1, col2 = st.columns(2)
    with col1:
        Q_md = st.number_input("Caudal de diseño (m³/d):", value=10000.0, step=100.0)
        G = st.number_input("Gradiente de velocidad G (s⁻¹):", value=50.0, step=5.0)
        t_min = st.number_input("Tiempo de retención por cámara t (min):", value=7.0, step=1.0)
    with col2:
        mu = st.number_input("Viscosidad dinámica μ (Pa·s):", value=0.00114, format="%.6f")
        rho = st.number_input("Densidad del agua ρ (kg/m³):", value=1000.0)
    
    st.markdown("---")
    st.subheader("🛠️ 2. Valores Asumidos (Criterios de Diseño)")
    st.warning("""
    **Nota de Ingeniería:** El problema original no proporciona la geometría del tanque ni de las paletas. 
    Los siguientes valores deben ser asumidos basándose en criterios normativos y ajustes del diseñador.
    """)
    
    col3, col4, col5 = st.columns(3)
    with col3:
        st.markdown("**Tanque y Fluido:**")
        H = st.number_input("Profundidad del agua H (m):", value=4.0, step=0.5)
        Cd = st.number_input("Coef. de arrastre (Cd):", value=1.5, step=0.1)
    with col4:
        st.markdown("**Geometría de Paletas:**")
        N_paletas = st.number_input("Número de paletas:", min_value=1, value=4, step=1)
        L_paleta = st.number_input("Largo de la paleta (m):", value=3.0, step=0.1, help="Debe ser menor a H")
        radio_r = st.number_input("Radio de giro (m):", value=1.2, step=0.1, help="Distancia del eje al centro de la paleta")
    with col5:
        st.markdown("**Velocidad Relativa:**")
        v_diferencial = st.number_input("Vel. relativa del agua (v) [m/s]:", value=0.45, step=0.05, help="Suele asumirse un valor que genere un Vp < 0.9 m/s")
        factor_deslizamiento = st.number_input("Factor de arrastre:", value=0.75, help="Representa el 75% de velocidad efectiva debido a que el agua gira a un 25% de la velocidad de la paleta.")
    
    st.markdown("---")
    
    if st.button("🚀 Ejecutar Memoria de Cálculo", type="primary"):
        # ==========================================
        # CÁLCULOS MATEMÁTICOS
        # ==========================================
        Q_m3s = Q_md / 86400.0
        t_seg = t_min * 60.0
        
        # 1. Volumen y dimensiones del tanque
        Vol = Q_m3s * t_seg
        Area_sup = Vol / H
        Lado = math.sqrt(Area_sup)
        
        # 2. Potencia 
        Potencia = (G**2) * Vol * mu
        
        # 3. Cálculo de la Velocidad real de la paleta (Corrección aplicada)
        v_paleta = v_diferencial / factor_deslizamiento
        
        # 4. Área de paletas total (usando v_diferencial)
        A_paletas = Potencia / (0.5 * Cd * rho * (v_diferencial**3))
        
        # 5. Dimensiones de las paletas (Ancho w)
        w_paleta = A_paletas / (N_paletas * L_paleta)
        porcentaje_area = (A_paletas / (Lado * H)) * 100
        
        # 6. Parámetros Cinemáticos
        rpm = (v_paleta * 60) / (2 * math.pi * radio_r)
        Gt = G * t_seg
        
        # ==========================================
        # IMPRESIÓN DEL PROCEDIMIENTO PASO A PASO
        # ==========================================
        st.subheader("📝 Procedimiento de Cálculo")
        
        st.markdown(f"**Paso 1: Calcular el volumen de la cámara de floculación**")
        st.latex(r"V = Q \times t")
        st.markdown(f"$$V = ({Q_m3s:.4f} \\text{{ m}}^3/\\text{{s}}) \\times ({t_seg:.1f} \\text{{ s}}) = {Vol:.2f} \\text{{ m}}^3$$")
        
        st.markdown(f"**Paso 2: Dimensiones del tanque (Asumiendo tanque cuadrado)**")
        st.latex(r"A_{sup} = \frac{V}{H}")
        st.markdown(f"$$A_{{sup}} = \\frac{{{Vol:.2f}}}{{{H:.2f}}} = {Area_sup:.2f} \\text{{ m}}^2$$")
        st.markdown(f"Lado del tanque $\\approx {Lado:.2f} \\text{{ m}}$")
        
        st.markdown(f"**Paso 3: Calcular la Potencia disipada requerida**")
        st.latex(r"P = G^2 \times V \times \mu")
        st.markdown(f"$$P = ({G})^2 \\times {Vol:.2f} \\times {mu:.6f} = {Potencia:.2f} \\text{{ Watts}}$$")
        
        st.markdown(f"**Paso 4: Calcular el área total de paletas requerida ($A_p$)**")
        st.markdown(f"Utilizando la velocidad relativa asumida $v = {v_diferencial} \\text{{ m/s}}$:")
        st.latex(r"A_p = \frac{P}{\frac{1}{2} C_d \rho v^3}")
        st.markdown(f"$$A_p = \\frac{{{Potencia:.2f}}}{{0.5 \\times {Cd} \\times {rho} \\times ({v_diferencial:.2f})^3}} = {A_paletas:.2f} \\text{{ m}}^2$$")
        
        st.markdown(f"**Paso 5: Dimensiones individuales de las paletas**")
        st.markdown(f"Con un área total $A_p = {A_paletas:.2f} \\text{{ m}}^2$, distribuidas en **{N_paletas} paletas** de largo **{L_paleta} m**:")
        st.latex(r"w = \frac{A_p}{N_p \times L_p}")
        st.markdown(f"$$w = \\frac{{{A_paletas:.2f}}}{{{N_paletas} \\times {L_paleta}}} = {w_paleta:.2f} \\text{{ m de ancho por paleta}}$$")
        
        st.markdown(f"**Paso 6: Calcular la Velocidad real de la paleta ($V_p$)**")
        st.markdown(f"Sabiendo que el agua gira al 25% de la velocidad de la paleta, el factor de arrastre es {factor_deslizamiento}:")
        st.latex(r"V_p = \frac{v}{0.75}")
        st.markdown(f"$$V_p = \\frac{{{v_diferencial:.2f}}}{{{factor_deslizamiento}}} = {v_paleta:.2f} \\text{{ m/s}}$$")

        st.markdown(f"**Paso 7: Calcular la Velocidad de Rotación (RPM)**")
        st.markdown(f"Con el radio asumido $r = {radio_r} \\text{{ m}}$ y $V_p = {v_paleta:.2f} \\text{{ m/s}}$:")
        st.latex(r"N = \frac{V_p \times 60}{2 \pi r}")
        st.markdown(f"$$N = \\frac{{{v_paleta:.2f} \\times 60}}{{2 \pi \\times {radio_r}}} = {rpm:.2f} \\text{{ RPM}}$$")
        
        st.markdown(f"**Paso 8: Parámetro Adimensional de Camp ($G \cdot t$)**")
        st.latex(r"G \cdot t = G \times t_{seg}")
        st.markdown(f"$$G \\cdot t = {G} \\times {t_seg} = {Gt:,.0f}$$")
        
        # ==========================================
        # VERIFICACIÓN DE NORMATIVA
        # ==========================================
        st.markdown("---")
        st.subheader("✅ Verificación de Parámetros Normativos")
        
        if 10000 <= Gt <= 100000:
            st.success(f"**Número de Camp (Gt):** {Gt:,.0f}. Cumple la norma (10,000 a 100,000).")
        else:
            st.error(f"**Número de Camp (Gt):** {Gt:,.0f}. NO cumple la norma típica.")
            
        if 1.0 <= rpm <= 6.0:
            st.success(f"**Velocidad de rotación:** {rpm:.2f} RPM. Cumple el rango recomendado (1 a 6 RPM).")
        else:
            st.warning(f"**Velocidad de rotación:** {rpm:.2f} RPM. Revisa el diseño, el rango mecánico típico es de 1 a 6 RPM.")

        if 10 <= porcentaje_area <= 25:
            st.success(f"**Área de paletas:** Representa el {porcentaje_area:.1f}% del área transversal. Cumple la norma (10% - 25%).")
        else:
            st.error(f"**Área de paletas:** Representa el {porcentaje_area:.1f}% del área transversal. NO cumple la norma (Debería estar entre 10% y 25%).")
            
        if v_paleta <= 0.9:
            st.success(f"**Velocidad de las paletas ($V_p$):** {v_paleta:.2f} m/s. Cumple la norma (< 0.9 m/s).")
        else:
            st.error(f"**Velocidad de las paletas ($V_p$):** {v_paleta:.2f} m/s. NO cumple la norma (Peligro de rotura del floc, debe ser < 0.9 m/s).")

        # ==========================================
        # IMAGEN DEL FLOCULADOR
        # ==========================================
        st.markdown("---")
        st.subheader("📸 Esquema del Sistema")
        try:
            st.image("figura4.14.jpg", caption="Figura 4.14 - Floculador de Eje Vertical (Según el texto guía)", use_column_width=True)
        except Exception as e:
            st.info("Coloca el archivo 'figura4.14.jpg' en la misma carpeta del script para visualizar el esquema.")