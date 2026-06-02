import streamlit as st
import math

def verificar_rangos_autores(parametro, valor, unidad=""):
    """Retorna un diccionario con los rangos de cada autor y si cumple o no."""
    rangos = {}
    
    if parametro == "G":
        rangos = {
            "Smethurst": (20, 100),
            "Arboleda": (10, 100),
            "AWWA": (5, 100),
            "Kawamura": (10, 50)
        }
    elif parametro == "Gt":
        rangos = {
            "Smethurst": (20000, 150000),
            "AWWA": (30000, 150000),
            "Kawamura": (30000, float('inf'))
        }
    elif parametro == "t_min":
        rangos = {
            "Smethurst": (10, 60),
            "Arboleda": (15, 20),
            "INSFOAPAL": (15, 60),
            "Hardenbergh & Rohde": (20, 50),
            "Fair & Geyer": (10, 90),
            "AWWA": (10, 60),
            "Kawamura": (30, 45)
        }
    elif parametro == "velocidad":
        rangos = {
            "Smethurst": (0.15, 0.5),
            "Arboleda": (0.10, 0.60),
            "INSFOAPAL": (0.15, 0.45),
            "Hardenbergh & Rohde": (0.15, 0.45),
            "Fair & Geyer": (0.1, 0.9),
            "AWWA": (0.09, 0.30),
            "Kawamura": (0, 0.9)
        }
    elif parametro == "perdida_energia":
        rangos = {
            "Smethurst": (0.15, 0.5),
            "Fair & Geyer": (0.3, 0.9)
        }
    elif parametro == "altura_minima":
        rangos = {
            "INSFOAPAL": (0.90, float('inf')),
            "Hardenbergh & Rohde": (0.90, float('inf'))
        }
    elif parametro == "separacion_tabiques":
        rangos = {
            "INSFOAPAL": (0.45, float('inf')),
            "Hardenbergh & Rohde": (0.45, float('inf'))
        }
    elif parametro == "distancia_pared":
        rangos = {
            "Hardenbergh & Rohde": (0.60, float('inf'))
        }
    
    resultados = {}
    for autor, (min_val, max_val) in rangos.items():
        if max_val == float('inf'):
            cumple = valor >= min_val
            texto_rango = f">= {min_val}"
        else:
            cumple = min_val <= valor <= max_val
            texto_rango = f"{min_val} - {max_val}"
        resultados[autor] = {
            "rango": texto_rango,
            "cumple": cumple,
            "valor": valor
        }
    return resultados

def calcular_floculador_dinamico(Q_val, Q_unit, n_secciones, gradientes, T_total_min,
                                 opcion_visc, temp_C, visc_input, f_friccion, L_max, H_asumido):

    st.header("📘 Memoria de Cálculo: Diseño Fiel al Libro (Ecuaciones Pág. 112)")
    
    # --- 1. Conversión de caudal a m³/s ---
    if Q_unit == "m³/d":
        Q_m3s = Q_val / 86400.0
    elif Q_unit == "L/s":
        Q_m3s = Q_val / 1000.0
    elif Q_unit == "ML/día":
        Q_m3s = (Q_val * 1000.0) / 86400.0
    else:
        st.error("Unidad de caudal no válida")
        return

    # --- 2. Propiedades del fluido ---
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
    
    # --- Validación de parámetros generales según autores ---
    st.markdown("### 2. Verificación de Parámetros de Diseño según Autores")
    
    t_total_s = T_total_min * 60
    G_avg = sum(gradientes) / n_secciones
    Gt_total = G_avg * t_total_s
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**⏱️ Tiempo de floculación (t)**")
        t_resultados = verificar_rangos_autores("t_min", T_total_min)
        for autor, info in t_resultados.items():
            if info["cumple"]:
                st.success(f"✅ {autor}: {info['valor']} min → dentro de [{info['rango']}]")
            else:
                st.warning(f"⚠️ {autor}: {info['valor']} min → fuera de [{info['rango']}]")
    
    with col2:
        st.markdown("**🔄 Gradiente de velocidad promedio (G)**")
        g_resultados = verificar_rangos_autores("G", G_avg)
        for autor, info in g_resultados.items():
            if info["cumple"]:
                st.success(f"✅ {autor}: {info['valor']:.1f} s⁻¹ → dentro de [{info['rango']}]")
            else:
                st.warning(f"⚠️ {autor}: {info['valor']:.1f} s⁻¹ → fuera de [{info['rango']}]")
    
    st.markdown("**📊 Parámetro G·t**")
    gt_resultados = verificar_rangos_autores("Gt", Gt_total)
    for autor, info in gt_resultados.items():
        if info["cumple"]:
            st.success(f"✅ {autor}: G·t = {info['valor']:.0f} → dentro de {info['rango']}")
        else:
            st.warning(f"⚠️ {autor}: G·t = {info['valor']:.0f} → fuera de {info['rango']}")
    
    st.markdown("**📏 Altura de flujo (H)**")
    h_resultados = verificar_rangos_autores("altura_minima", H_asumido)
    for autor, info in h_resultados.items():
        if info["cumple"]:
            st.success(f"✅ {autor}: H = {info['valor']:.2f} m → cumple (mínimo {info['rango']})")
        else:
            st.error(f"❌ {autor}: H = {info['valor']:.2f} m → debe ser ≥ {info['rango']}")
    
    st.markdown("---")
    
    # --- 3. Volumen y dimensionamiento global ---
    st.markdown("### 3. Dimensionamiento Global del Tanque")
    
    V_total = Q_m3s * t_total_s
    st.latex(r"V_{total} = Q \times T = " + f"{Q_m3s:.4f}" + r" \times (" + f"{T_total_min}" + r" \times 60) = " + f"{V_total:.2f}" + r" \text{ m}^3")
    
    W_total = V_total / (L_max * H_asumido)
    st.latex(r"W_{total} = \frac{V_{total}}{L \times H} = \frac{" + f"{V_total:.2f}" + r"}{" + f"{L_max} \times {H_asumido}" + r"} = " + f"{W_total:.2f}" + r" \text{ m}")
    
    W_camara = W_total / n_secciones
    st.info(f"💡 **Geometría Externa:** Volumen de **{V_total:.2f} m³**, Ancho total calculado de **{W_total:.2f} m** ({n_secciones} cámaras de **{W_camara:.2f} m** de ancho cada una).")
    
    # --- 4. Cálculos por cámara ---
    st.markdown("### 4. Diseño Hidráulico por Cámara (Secciones)")
    t_camara_s = t_total_s / n_secciones
    st.markdown(f"**⏱️ Tiempo de retención por cámara:** {t_camara_s:.1f} segundos")
    
    h_total = 0.0
    resultados = []
    
    for i, G in enumerate(gradientes):
        st.markdown(f"#### 🔹 Sección {i+1} (G = {G} s⁻¹)")
        
        # A. Pérdida de energía requerida (h) - CON FÓRMULA EXPLÍCITA
        h_req = (G**2 * mu * t_camara_s) / gamma
        h_total += h_req
        
        st.write("**Pérdida de energía de la sección (h):**")
        st.latex(r"h = \frac{G^2 \cdot \mu \cdot t}{\rho \cdot g} = \frac{(" + f"{G}^2" + r") \cdot (" + f"{mu:.6f}" + r") \cdot (" + f"{t_camara_s:.1f}" + r")}{1000 \cdot 9.81} = " + f"{h_req:.4f}" + r" \text{ m}")
        
        # Verificar pérdida de energía según autores
        h_verif = verificar_rangos_autores("perdida_energia", h_req)
        for autor, info in h_verif.items():
            if info["cumple"]:
                st.success(f"✅ {autor}: h = {h_req:.3f} m → dentro de [{info['rango']}]")
            else:
                st.warning(f"⚠️ {autor}: h = {h_req:.3f} m → fuera de [{info['rango']}]")
        
        # B. Cálculo de N usando la fórmula de Romero Rojas - CON FÓRMULA EXPLÍCITA
        term1 = (2 * mu * t_camara_s) / (rho * (1.44 + f_friccion))
        term2 = ((H_asumido * L_max * G) / Q_m3s)**2
        N_calc = (term1 * term2)**(1/3)
        N_adoptado = int(math.ceil(N_calc))
        
        if N_adoptado < 1:
            N_adoptado = 1
            st.warning(f"⚠️ N calculado es < 1, se adopta N = 1 (pantalla central)")
        
        st.write("**Cálculo del Número de Pantallas (N):**")
        st.latex(r"N = \left[ \frac{2 \cdot \mu \cdot t}{\rho (1.44 + f)} \cdot \left(\frac{H \cdot L \cdot G}{Q}\right)^2 \right]^{1/3}")
        st.latex(r"N = \left[ \frac{2 \cdot " + f"{mu:.6f}" + r" \cdot " + f"{t_camara_s:.1f}" + r"}{1000 \cdot (1.44 + " + f"{f_friccion}" + r")} \cdot \left(\frac{" + f"{H_asumido} \cdot {L_max} \cdot {G}" + r"}{" + f"{Q_m3s:.4f}" + r"}\right)^2 \right]^{1/3}")
        st.latex(r"N = " + f"{N_calc:.2f}" + r" \rightarrow \textbf{Adoptado: } " + f"{N_adoptado}" + r" \text{ bafles}")
        
        # C. Cálculo de espaciamiento, velocidad y paso libre - CON FÓRMULAS EXPLÍCITAS
        e_real = L_max / N_adoptado
        A_flujo = e_real * H_asumido
        v_flujo = Q_m3s / A_flujo
        distancia_pared = 1.5 * e_real
        
        st.write("**Parámetros Físicos y de Flujo:**")
        st.latex(r"e = \frac{L}{N} = \frac{" + f"{L_max}" + r"}{" + f"{N_adoptado}" + r"} = " + f"{e_real:.3f}" + r" \text{ m}")
        st.latex(r"v = \frac{Q}{A} = \frac{Q}{e \cdot H} = \frac{" + f"{Q_m3s:.4f}" + r"}{" + f"{e_real:.3f} \cdot {H_asumido}" + r"} = " + f"{v_flujo:.3f}" + r" \text{ m/s}")
        st.latex(r"\text{Distancia libre a la pared (1.5e)} = 1.5 \cdot " + f"{e_real:.3f}" + r" = " + f"{distancia_pared:.3f}" + r" \text{ m}")
        
        # Verificar separación mínima entre tabiques
        st.write("**Verificación de separación entre tabiques:**")
        sep_verif = verificar_rangos_autores("separacion_tabiques", e_real)
        for autor, info in sep_verif.items():
            if info["cumple"]:
                st.success(f"✅ {autor}: e = {e_real:.3f} m ≥ {info['rango']}")
            else:
                st.error(f"❌ {autor}: e = {e_real:.3f} m debe ser ≥ {info['rango']}")
        
        # Relación profundidad/separación (recomendación Hardenbergh)
        relacion_H_e = H_asumido / e_real
        if 2 <= relacion_H_e <= 3:
            st.success(f"✅ Profundidad / separación = {relacion_H_e:.2f} (dentro de 2-3 recomendado por Hardenbergh & Rohde)")
        else:
            st.warning(f"⚠️ Profundidad / separación = {relacion_H_e:.2f} (ideal 2-3 según Hardenbergh & Rohde)")
        
        # Verificar distancia a la pared
        st.write("**Verificación de distancia a la pared:**")
        dist_verif = verificar_rangos_autores("distancia_pared", distancia_pared)
        for autor, info in dist_verif.items():
            if info["cumple"]:
                st.success(f"✅ {autor}: 1.5e = {distancia_pared:.3f} m ≥ {info['rango']}")
            else:
                st.error(f"❌ {autor}: 1.5e = {distancia_pared:.3f} m debe ser ≥ {info['rango']}")
        
        # Verificar velocidad de flujo
        st.write("**Verificación de velocidad de flujo:**")
        vel_verif = verificar_rangos_autores("velocidad", v_flujo)
        for autor, info in vel_verif.items():
            if info["cumple"]:
                st.success(f"✅ {autor}: v = {v_flujo:.3f} m/s → dentro de [{info['rango']}]")
            else:
                st.warning(f"⚠️ {autor}: v = {v_flujo:.3f} m/s → fuera de [{info['rango']}]")
        
        # Aberturas superior e inferior (recomendación Hardenbergh)
        abertura = 1.5 * e_real
        st.info(f"📐 **Aberturas superior e inferior:** {abertura:.3f} m (1.5 × separación entre tabiques)")
        
        # Guardar resultados
        resultados.append({
            'seccion': i+1,
            'G': G,
            'N': N_adoptado,
            'e': round(e_real, 3),
            'v': round(v_flujo, 3),
            'h': round(h_req, 4),
            'dist_pared': round(distancia_pared, 3)
        })
    
    # --- 5. Verificación de número de etapas (Kawamura) ---
    st.markdown("### 5. Verificación de Número de Etapas (Kawamura)")
    if 6 <= n_secciones <= 10:
        st.success(f"✅ Número de etapas = {n_secciones} → dentro del rango recomendado por Kawamura (6-10)")
    else:
        st.warning(f"⚠️ Número de etapas = {n_secciones} → Kawamura recomienda 6-10 etapas")
    
    # --- 6. RESUMEN Y VERIFICACIÓN DE G·t ---
    st.markdown("---")
    st.markdown("### 6. Verificación del Parámetro G·t")
    
    st.write(f"- **G promedio:** {G_avg:.1f} s⁻¹")
    st.write(f"- **Tiempo total:** {t_total_s:.0f} s")
    st.write(f"- **G·t total:** {Gt_total:.0f}")
    
    if 20000 <= Gt_total <= 200000:
        st.success(f"✅ G·t = {Gt_total:.0f} dentro del rango típico [20,000 - 200,000]")
    else:
        st.warning(f"⚠️ G·t = {Gt_total:.0f} fuera del rango recomendado")
    
    st.markdown("### 7. Pérdida de Energía Acumulada Final")
    st.info(f"⚡ **Pérdida de energía total disipada (h_total):** **{h_total:.4f} metros de columna de agua**")
    
    # --- 7. Tabla resumen ---
    st.markdown("### 8. Resumen por Cámara")
    st.table({
        "Sección": [r['seccion'] for r in resultados],
        "G (s⁻¹)": [r['G'] for r in resultados],
        "N pantallas": [r['N'] for r in resultados],
        "e (m)": [r['e'] for r in resultados],
        "v (m/s)": [f"{r['v']:.3f}" for r in resultados],
        "h (m)": [f"{r['h']:.4f}" for r in resultados],
        "1.5e (m)": [r['dist_pared'] for r in resultados]
    })
    
    # --- 8. IMAGEN DEL DIAGRAMA ---
    st.markdown("### Esquema del Floculador")
    try:
        st.image("figura4.13.jpg", caption="Figura 4.13 - Disposición en planta y perfil hidráulico de un Floculador Hidráulico Horizontal.", use_column_width=True)
    except:
        st.warning("⚠️ Recuerda añadir el archivo 'figura4.13.jpg' en la raíz de tu proyecto para renderizar el plano técnico del libro.")