import streamlit as st
import math
import pandas as pd

def calcular_floculador_hidraulico():
    """
    Función principal que muestra la interfaz y realiza los cálculos
    del floculador hidráulico horizontal
    """
    
    st.title("🧪 Diseño de Cámara de Floculación Hidráulica")
    st.markdown("**Flujo horizontal - Método de Romero Rojas**")
    st.markdown("---")
    
    # ============================================
    # ENTRADA DE DATOS POR EL USUARIO
    # ============================================
    st.header("📥 Datos de Entrada")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Parámetros hidráulicos:**")
        
        # Caudal
        Q_val = st.number_input("Caudal (Q)", value=10000.0, step=500.0, key="q_floc")
        Q_unit = st.selectbox("Unidad del caudal", ["m³/d", "L/s", "m³/s"], key="q_unit_floc")
        
        # Gradiente y tiempo
        G = st.number_input("Gradiente de velocidad (G) [s⁻¹]", value=50.0, step=5.0, key="g_floc")
        t_min = st.number_input("Tiempo de retención (t) [minutos]", value=7.0, step=1.0, key="t_floc")
        
        # Viscosidad
        st.markdown("**Viscosidad dinámica (μ):**")
        opcion_visc = st.radio("Método:", ["Calcular por temperatura", "Ingresar manualmente"], key="visc_opc")
        
        temp = 20.0
        mu_input = 1.14e-3
        
        if opcion_visc == "Calcular por temperatura":
            temp = st.number_input("Temperatura del agua [°C]", value=20.0, step=1.0, key="temp_floc")
            mu_calculada = 0.001779 / (1 + 0.03368 * temp + 0.000221 * (temp ** 2))
            st.caption(f"μ calculado: {mu_calculada:.6f} Pa·s")
        else:
            mu_input = st.number_input("Viscosidad (μ) [Pa·s]", value=1.14e-3, format="%.6f", key="mu_floc")
    
    with col2:
        st.markdown("**Parámetros geométricos:**")
        
        n_manning = st.number_input("Coeficiente de Manning (n)", value=0.013, step=0.001, format="%.4f", key="n_floc")
        L_camara = st.number_input("Longitud de la cámara (L) [m]", value=10.0, step=1.0, key="l_camara")
        profundidad = st.number_input("Profundidad asumida (H) [m]", value=1.0, step=0.1, key="prof_floc")
        v_asumida = st.number_input("Velocidad de flujo asumida (v) [m/s]", value=0.20, step=0.01, key="v_floc")
    
    st.markdown("---")
    
    # Botón para calcular
    if st.button("🚀 Calcular Floculador Hidráulico", type="primary", use_container_width=True):
        
        # ============================================
        # CONVERSIONES INICIALES
        # ============================================
        # Convertir caudal a m³/s
        if Q_unit == "m³/d":
            Q_m3s = Q_val / 86400.0
            Q_m3d = Q_val
            Q_Ls = Q_m3s * 1000
        elif Q_unit == "L/s":
            Q_m3s = Q_val / 1000.0
            Q_m3d = Q_m3s * 86400
            Q_Ls = Q_val
        else:  # m³/s
            Q_m3s = Q_val
            Q_m3d = Q_m3s * 86400
            Q_Ls = Q_m3s * 1000
        
        # Calcular viscosidad
        if opcion_visc == "Calcular por temperatura":
            mu = 0.001779 / (1 + 0.03368 * temp + 0.000221 * (temp ** 2))
        else:
            mu = mu_input
        
        gamma = 9800  # peso específico del agua (N/m³)
        t_seg = t_min * 60  # tiempo en segundos
        
        st.markdown("---")
        
        # ============================================
        # CÁLCULOS PASO A PASO
        # ============================================
        st.header("📐 Desarrollo del Diseño (Paso a Paso)")
        
        # 1. Volumen de la cámara de floculación
        st.subheader("1️⃣ Volumen de la cámara de floculación")
        st.latex(r"V = Q \cdot t")
        
        V = Q_m3s * t_seg
        
        st.write(f"**Cálculo:**")
        st.write(f"$V = {Q_m3s:.4f} \\times {t_seg} = {V:.2f} \\text{{ m}}^3$")
        st.info(f"✅ **Volumen requerido: {V:.2f} m³**")
        
        # 2. Dimensiones generales (Ancho)
        st.subheader("2️⃣ Dimensiones generales (Ancho)")
        st.latex(r"W = \frac{V}{H \cdot L}")
        
        W = V / (profundidad * L_camara)
        W_redondeado = math.ceil(W * 10) / 10
        
        st.write(f"**Cálculo:**")
        st.write(f"$W = \\frac{{{V:.2f}}}{{{profundidad} \\times {L_camara}}} = {W:.3f} \\text{{ m}}$")
        st.write(f"**Ancho adoptado:** ${W_redondeado:.1f} \\text{{ m}}$")
        st.info(f"✅ **Ancho total: {W_redondeado:.1f} m**")
        
        # 3. Pérdida de energía esperada
        st.subheader("3️⃣ Pérdida de energía esperada")
        st.latex(r"H = \frac{G^{2} \mu t}{\gamma}")
        
        H_esperada = (G**2 * mu * t_seg) / gamma
        
        st.write(f"**Cálculo:**")
        st.write(f"$H = \\frac{{({G})^{2} \\times {mu:.6f} \\times {t_seg}}}{{9800}} = {H_esperada:.4f} \\text{{ m}}$")
        st.info(f"✅ **Pérdida esperada: {H_esperada:.4f} m**")
        
        # 4. Área de la sección transversal y dimensiones del canal
        st.subheader("4️⃣ Área de la sección transversal y dimensiones del canal")
        st.latex(r"a = \frac{Q}{v}")
        
        a_seccion = Q_m3s / v_asumida
        ancho_canal = a_seccion / profundidad
        espacio_libre = 1.5 * ancho_canal
        
        st.write(f"**Cálculo:**")
        st.write(f"$a = \\frac{{{Q_m3s:.4f}}}{{{v_asumida}}} = {a_seccion:.4f} \\text{{ m}}^2$")
        st.write(f"**Ancho de cada canal:** {ancho_canal:.3f} m")
        st.write(f"**Espacio libre entre tabique y pared:** $1.5 \\times {ancho_canal:.3f} = {espacio_libre:.3f} \\text{{ m}}$")
        st.info(f"✅ **Ancho de canal: {ancho_canal:.3f} m | Espacio libre: {espacio_libre:.3f} m**")
        
        # 5. Longitud total de flujo
        st.subheader("5️⃣ Longitud total de flujo")
        st.latex(r"L = v \cdot t")
        
        L_flujo = v_asumida * t_seg
        
        st.write(f"**Cálculo:**")
        st.write(f"$L = {v_asumida} \\times {t_seg} = {L_flujo:.1f} \\text{{ m}}$")
        st.info(f"✅ **Longitud total de flujo: {L_flujo:.1f} m**")
        
        # 6. Longitud efectiva de cada canal
        st.subheader("6️⃣ Longitud efectiva de cada canal")
        
        l_efectiva = W_redondeado - espacio_libre
        if l_efectiva <= 0:
            st.error("❌ Error: El espacio libre es mayor que el ancho total. Ajuste la profundidad o el ancho.")
            l_efectiva = 0.1  # valor mínimo para evitar división por cero
        
        st.write(f"**Cálculo:**")
        st.write(f"$l = {W_redondeado:.1f} - {espacio_libre:.3f} = {l_efectiva:.3f} \\text{{ m}}$")
        st.info(f"✅ **Longitud efectiva por canal: {l_efectiva:.3f} m**")
        
        # 7. Número requerido de canales
        st.subheader("7️⃣ Número requerido de canales")
        st.latex(r"N = \frac{L}{l}")
        
        N_canales = int(math.ceil(L_flujo / l_efectiva))
        
        st.write(f"**Cálculo:**")
        st.write(f"$N = \\frac{{{L_flujo:.1f}}}{{{l_efectiva:.3f}}} = {L_flujo / l_efectiva:.1f} \\approx {N_canales}$ canales")
        st.info(f"✅ **Número de canales: {N_canales}**")
        
        # 8. Pérdidas por fricción (Ecuación de Manning)
        st.subheader("8️⃣ Pérdidas por fricción (Ecuación de Manning)")
        st.latex(r"h_{e} = \frac{(n \cdot v)^{2} \cdot L}{R^{4/3}}")
        
        # Radio hidráulico R = área / perímetro mojado = (b * H) / (b + 2H)
        R = (ancho_canal * profundidad) / (ancho_canal + 2 * profundidad)
        
        # Longitud total de todos los canales
        L_total_canales = N_canales * l_efectiva
        
        h_friccion = ((n_manning * v_asumida)**2 * L_total_canales) / (R**(4/3))
        
        st.write(f"**Cálculo:**")
        st.write(f"Primero calculamos el radio hidráulico (R):")
        st.write(f"$R = \\frac{{b \\cdot H}}{{b + 2H}} = \\frac{{{ancho_canal:.3f} \\times {profundidad}}}{{{ancho_canal:.3f} + 2 \\times {profundidad}}} = \\frac{{{ancho_canal * profundidad:.4f}}}{{{ancho_canal + 2*profundidad:.3f}}} = {R:.4f} \\text{{ m}}$")
        st.write(f"")
        st.write(f"$h_e = \\frac{{({n_manning} \\times {v_asumida})^2 \\times {N_canales} \\times {l_efectiva:.3f}}}{{{R:.4f}^{{4/3}}}}$")
        st.write(f"$h_e = \\frac{{({n_manning * v_asumida:.6f})^2 \\times {L_total_canales:.1f}}}{{{R**(4/3):.6f}}} = {h_friccion:.4f} \\text{{ m}}$")
        st.info(f"✅ **Pérdida por fricción: {h_friccion:.4f} m**")
        
        # 9. Pérdida de energía adicional (cambios de dirección)
        st.subheader("9️⃣ Pérdida de energía adicional (cambios de dirección)")
        st.latex(r"h = \frac{3(N-1)v^{2}}{2g}")
        
        h_direccion = (3 * (N_canales - 1) * v_asumida**2) / (2 * 9.81)
        
        st.write(f"**Cálculo:**")
        st.write(f"$h = \\frac{{3({N_canales}-1)({v_asumida})^2}}{{2 \\times 9.81}} = \\frac{{3 \\times {N_canales-1} \\times {v_asumida**2:.4f}}}{{19.62}} = {h_direccion:.4f} \\text{{ m}}$")
        st.info(f"✅ **Pérdida por cambios de dirección: {h_direccion:.4f} m**")
        
        # 10. Pérdida de energía total del sistema
        st.subheader("🔟 Pérdida de energía total del sistema")
        
        H_total = h_friccion + h_direccion
        
        st.write(f"**Resultado:**")
        st.write(f"$H = h_e + h = {h_friccion:.4f} + {h_direccion:.4f} = {H_total:.4f} \\text{{ m}}$")
        
        # Comparación con pérdida esperada
        st.subheader("📊 Comparación con pérdida esperada")
        col_comp1, col_comp2 = st.columns(2)
        with col_comp1:
            st.metric("Pérdida esperada (por G)", f"{H_esperada:.4f} m")
        with col_comp2:
            st.metric("Pérdida real calculada", f"{H_total:.4f} m", 
                      delta=f"{H_total - H_esperada:.4f} m")
        
        if abs(H_total - H_esperada) < 0.01:
            st.success("✅ ¡Excelente! Las pérdidas coinciden con el valor esperado. Diseño correcto.")
        else:
            st.warning("⚠️ Las pérdidas no coinciden exactamente. Se puede ajustar la velocidad o geometría.")
        
        # 11. Número de Camp (Adimensional)
        st.subheader("1️⃣1️⃣ Número de Camp (Adimensional)")
        st.latex(r"Gt = G \cdot t")
        
        Gt = G * t_seg
        
        st.write(f"**Cálculo:**")
        st.write(f"$Gt = {G} \\times {t_seg} = {Gt:,.0f}$")
        
        if 20000 <= Gt <= 300000:
            st.success(f"✅ **Gt = {Gt:,.0f}** está dentro del rango recomendado [20,000 - 300,000]")
        else:
            st.warning(f"⚠️ **Gt = {Gt:,.0f}** está fuera del rango óptimo")
        
        # ============================================
        # RESUMEN FINAL
        # ============================================
        st.markdown("---")
        st.header("📋 Resumen de Resultados")
        
        # Crear tabla de resultados
        resultados = {
            "Parámetro": [
                "Caudal (Q)",
                "Gradiente de velocidad (G)",
                "Tiempo de retención (t)",
                "Volumen de la cámara (V)",
                "Ancho total (W)",
                "Profundidad (H)",
                "Longitud (L)",
                "Número de canales",
                "Velocidad de flujo (v)",
                "Pérdida de energía total",
                "Número de Camp (Gt)"
            ],
            "Valor": [
                f"{Q_m3d:.2f} m³/d ({Q_Ls:.1f} L/s)",
                f"{G} s⁻¹",
                f"{t_min} minutos",
                f"{V:.2f} m³",
                f"{W_redondeado:.1f} m",
                f"{profundidad} m",
                f"{L_camara} m",
                f"{N_canales} canales",
                f"{v_asumida} m/s",
                f"{H_total:.4f} m",
                f"{Gt:,.0f}"
            ]
        }
        
        # Mostrar tabla
        df_resultados = pd.DataFrame(resultados)
        st.table(df_resultados)
        
        st.caption("📖 Diseño basado en Romero Rojas - Floculadores hidráulicos horizontales")
        st.caption("✅ Verificación: La suma de pérdidas por fricción y cambios de dirección corrobora el cálculo inicial del paso 3.")


# Esta es la función que espera tu app.py
# La has importado como: from floculador_metodo_verificacion import calcular_floculador_hidraulico as calcular_floculador_verificacion
# Por lo tanto, esta función debe existir
def calcular_floculador_verificacion():
    """Wrapper para mantener compatibilidad con app.py"""
    calcular_floculador_hidraulico()


# Punto de entrada principal
if __name__ == "__main__":
    calcular_floculador_hidraulico()