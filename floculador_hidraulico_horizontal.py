import streamlit as st
import math

def calcular_floculador_dinamico(Q_val, Q_unit, n_secciones, gradientes, T_total_min, 
                                 opcion_visc, temp_C, visc_input, f_friccion, L_max, H_asumido):
    
    st.header("📘 Memoria de Cálculo: Diseño Fiel al Libro (Ecuaciones Pág. 112)")
    
    # --- 1. CONVERSIÓN DE CAUDAL A m3/s ---
    if Q_unit == "m³/d":
        Q_m3s = Q_val / 86400.0
    elif Q_unit == "L/s":
        Q_m3s = Q_val / 1000.0
    elif Q_unit == "ML/día":
        Q_m3s = (Q_val * 1000.0) / 86400.0
    
    # --- 2. DETERMINACIÓN DE PROPIEDADES FÍSICAS ---
    rho = 1000.0
    g = 9.81
    gamma = rho * g
    
    if opcion_visc == "Calcular por Temperatura (ºC)":
        if temp_C == 15.0:
            mu = 1.139e-3
        else:
            mu = 1.78e-3 / (1.0 + 0.03368 * temp_C + 0.000221 * temp_C**2)
    else:
        mu = visc_input

    st.markdown("### 1. Parámetros Generales y Propiedades del Fluido")
    st.write(f"- **Caudal de diseño (Q):** {Q_val} {Q_unit} → **{Q_m3s:.4f} m³/s**")
    st.write(f"- **Tiempo total de floculación (T_total):** {T_total_min} min")
    st.write(f"- **Tiempo por cámara (t_cámara):** {T_total_min/n_secciones:.1f} min = {(T_total_min*60)/n_secciones:.1f} s")
    st.write(f"- **Viscosidad dinámica (μ):** {mu:.6f} Pa·s")
    st.write(f"- **Número de secciones:** {n_secciones}")
    st.write(f"- **Gradientes ingresados:** {gradientes} s⁻¹")
    
    # Verificar consistencia de gradientes
    if len(gradientes) != n_secciones:
        st.error(f"❌ Error: Ingresaste {len(gradientes)} gradientes pero el número de secciones es {n_secciones}. Deben coincidir.")
        return
    
    # --- 3. VOLUMEN Y DIMENSIONES GLOBALES ---
    st.markdown("### 2. Dimensionamiento Global del Tanque")
    
    # Calcular tiempo total de floculación REAL (suma de tiempos por cámara)
    t_camara_s = (T_total_min * 60) / n_secciones  # Este es el tiempo POR CÁMARA
    
    V_total = Q_m3s * (T_total_min * 60)
    
    W_total = V_total / (L_max * H_asumido)
    W_camara = W_total / n_secciones
    
    st.latex(r"V_{total} = Q \times T = " + f"{Q_m3s:.4f}" + r" \times (" + f"{T_total_min}" + r" \times 60) = " + f"{V_total:.2f}" + r" \text{ m}^3")
    st.latex(r"W_{total} = \frac{V_{total}}{L \times H} = \frac{" + f"{V_total:.2f}" + r"}{" + f"{L_max} \times {H_asumido}" + r"} = " + f"{W_total:.2f}" + r" \text{ m}")
    st.info(f"💡 **Geometría Externa:** Volumen de **{V_total:.2f} m³**, Ancho total calculado de **{W_total:.2f} m** ({n_secciones} cámaras de **{W_camara:.2f} m** de ancho cada una).")
    
    # --- 4. CÁLCULOS POR CÁMARA ---
    st.markdown("### 3. Diseño Hidráulico por Cámara (Secciones)")
    st.markdown(f"**⏱️ Tiempo de retención por cámara:** {t_camara_s:.1f} segundos")
    
    h_total = 0.0 
    resultados_por_camara = []
    
    for i in range(n_secciones):
        G = gradientes[i]
        st.markdown(f"#### 🔹 Sección {i+1} (G = {G} s⁻¹)")
        
        # A. Pérdida de energía requerida (h) - OK
        h_req = ( (G**2) * mu * t_camara_s ) / gamma
        h_total += h_req
        
        st.write("**Pérdida de energía de la sección (h):**")
        st.latex(r"h = \frac{G^2 \cdot \mu \cdot t}{\rho \cdot g} = \frac{(" + f"{G}^2" + r") \cdot (" + f"{mu:.6f}" + r") \cdot (" + f"{t_camara_s:.1f}" + r")}{1000 \cdot 9.81} = " + f"{h_req:.4f}" + r" \text{ m}")
        
        # B. Cálculo de N usando la fórmula de Romero Rojas
        # 🔧 CORRECCIÓN IMPORTANTE: Aquí usamos t_camara_s correctamente
        term1 = (2 * mu * t_camara_s) / (rho * (1.44 + f_friccion))
        term2 = ((H_asumido * L_max * G) / Q_m3s)**2
        N_float = (term1 * term2)**(1/3)
        N_adoptado = int(math.ceil(N_float))
        
        # Asegurar que N sea al menos 1
        if N_adoptado < 1:
            N_adoptado = 1
            st.warning(f"⚠️ N calculado es < 1, se adopta N = 1 (pantalla central)")
        
        st.write("**Cálculo del Número de Pantallas (N):**")
        st.latex(r"N = \left[ \frac{2 \cdot \mu \cdot t}{\rho (1.44 + f)} \cdot \left(\frac{H \cdot L \cdot G}{Q}\right)^2 \right]^{1/3}")
        st.latex(r"N = \left[ \frac{2 \cdot " + f"{mu:.6f}" + r" \cdot " + f"{t_camara_s:.1f}" + r"}{1000 \cdot (1.44 + " + f"{f_friccion}" + r")} \cdot \left(\frac{" + f"{H_asumido} \cdot {L_max} \cdot {G}" + r"}{" + f"{Q_m3s:.4f}" + r"}\right)^2 \right]^{1/3}")
        st.latex(r"N = " + f"{N_float:.2f}" + r" \rightarrow \textbf{Adoptado: } " + f"{N_adoptado}" + r" \text{ bafles}")
        
        # C. Cálculo de espaciamiento, velocidad y paso libre
        e_real = L_max / N_adoptado
        A_flujo = e_real * H_asumido
        v_flujo = Q_m3s / A_flujo
        paso_libre = 1.5 * e_real
        
        st.write("**Parámetros Físicos y de Flujo:**")
        st.latex(r"e = \frac{L}{N} = \frac{" + f"{L_max}" + r"}{" + f"{N_adoptado}" + r"} = " + f"{e_real:.2f}" + r" \text{ m}")
        st.latex(r"v = \frac{Q}{A} = \frac{Q}{e \cdot H} = \frac{" + f"{Q_m3s:.4f}" + r"}{" + f"{e_real:.2f} \cdot {H_asumido}" + r"} = " + f"{v_flujo:.3f}" + r" \text{ m/s}")
        st.latex(r"\text{Distancia libre a la pared (1.5e)} = 1.5 \cdot " + f"{e_real:.2f}" + r" = " + f"{paso_libre:.2f}" + r" \text{ m}")
        
        # D. Chequeos de Velocidad Recomendada
        if 0.1 <= v_flujo <= 0.3:
            st.success(f"✅ Velocidad ({v_flujo:.3f} m/s) dentro del rango óptimo recomendado [0.1 - 0.3 m/s].")
        else:
            st.error(f"❌ ALERTA: Velocidad ({v_flujo:.3f} m/s) fuera de la recomendación de diseño [0.1 - 0.3 m/s].")
        
        # Guardar resultados para resumen
        resultados_por_camara.append({
            'seccion': i+1,
            'G': G,
            'N': N_adoptado,
            'v': v_flujo,
            'h': h_req
        })
    
    # --- 5. RESUMEN Y VERIFICACIÓN DE G·t ---
    st.markdown("---")
    st.markdown("### 4. Verificación del Parámetro G·t")
    
    # Calcular G promedio ponderado por tiempo
    G_avg = sum(gradientes) / n_secciones
    Gt_total = G_avg * (T_total_min * 60)
    
    st.write(f"- **G promedio:** {G_avg:.1f} s⁻¹")
    st.write(f"- **Tiempo total:** {T_total_min * 60:.0f} s")
    st.write(f"- **G·t total:** {Gt_total:.0f}")
    
    if 20000 <= Gt_total <= 200000:
        st.success(f"✅ G·t = {Gt_total:.0f} dentro del rango típico [20,000 - 200,000]")
    else:
        st.warning(f"⚠️ G·t = {Gt_total:.0f} fuera del rango recomendado")
    
    st.markdown("### 5. Pérdida de Energía Acumulada Final")
    st.info(f"⚡ **Pérdida de energía total disipada (h_total):** **{h_total:.3f} metros de columna de agua**")
    
    # Mostrar tabla resumen
    st.markdown("### 6. Resumen por Cámara")
    st.table({
        "Sección": [r['seccion'] for r in resultados_por_camara],
        "G (s⁻¹)": [r['G'] for r in resultados_por_camara],
        "N pantallas": [r['N'] for r in resultados_por_camara],
        "v (m/s)": [f"{r['v']:.3f}" for r in resultados_por_camara],
        "h (m)": [f"{r['h']:.4f}" for r in resultados_por_camara]
    })
    
    # --- 7. IMAGEN DEL DIAGRAMA ---
    st.markdown("### Esquema del Floculador")
    try:
        st.image("figura4.13.jpg", caption="Figura 4.13 - Disposición en planta y perfil hidráulico de un Floculador Hidráulico Horizontal.", use_column_width=True)
    except Exception as e:
        st.warning("⚠️ Recuerda añadir el archivo 'figura4.13.jpg' en la raíz de tu proyecto para renderizar el plano técnico del libro.")