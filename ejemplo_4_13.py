# ejemplo_4_13.py
import streamlit as st
import math
import matplotlib.pyplot as plt
import numpy as np

def mostrar_ejemplo_4_13():
    st.title("📖 Ejemplo 4.13: Floculador de Paletas de Eje Vertical")
    st.info("Dimensionamiento completo de una cámara de floculación mecánica usando agitadores de paletas sobre un eje vertical.")
    
    st.markdown("""
    **Enunciado base (Pág. 117):**
    Dimensionar un floculador con agitador de paletas de eje vertical para un caudal de 10.000 m³/d, 
    gradiente de velocidad de 50 s⁻¹, tiempo de retención de siete minutos y viscosidad de 1.14 x 10⁻³ Pa·s.
    """)
    
    st.markdown("---")
    st.subheader("📥 1. Datos de Entrada del Problema")
    
    col1, col2 = st.columns(2)
    with col1:
        Q_md = st.number_input("Caudal de diseño (m³/d):", value=10000.0, step=1000.0)
        G = st.number_input("Gradiente de velocidad G (s⁻¹):", value=50.0, step=5.0)
        t_min = st.number_input("Tiempo de retención por cámara t (min):", value=7.0, step=1.0)
    with col2:
        mu = st.number_input("Viscosidad dinámica μ (Pa·s):", value=0.00114, format="%.6f")
        rho = st.number_input("Densidad del agua ρ (kg/m³):", value=1000.0)
        num_paletas = st.number_input("Número de paletas (generalmente 2):", min_value=1, value=2, step=1)
    
    st.markdown("---")
    st.subheader("🛠️ 2. Valores Asumidos (Criterios de Diseño)")
    
    col3, col4 = st.columns(2)
    with col3:
        porcentaje_area_paletas = st.number_input(
            "Porcentaje del área transversal para paletas (%):", 
            min_value=5.0, max_value=30.0, value=20.0, step=1.0,
            help="Según AWWA, debe ser entre 10% y 25%, valor típico 20%"
        ) / 100.0
        velocidad_arrastre = st.number_input(
            "Velocidad de arrastre del agua (% de Vp):",
            min_value=0.10, max_value=0.50, value=0.25, step=0.05,
            help="El agua viaja a este porcentaje de la velocidad de la paleta (típico 25%)"
        )
        espacio_libre = st.number_input(
            "Holgura entre paleta y pared (m):",
            min_value=0.10, max_value=0.50, value=0.30, step=0.05,
            help="Espacio libre de seguridad (típico 0.30 m)"
        )
    
    with col4:
        st.markdown("**Nota:** El ancho de la paleta se calcula automáticamente como:")
        st.latex(r"Ancho = \frac{1}{N_{paletas}} \text{ (m)}")
        st.caption(f"Para {num_paletas} paleta(s), ancho = {1/num_paletas:.2f} m")
        
        st.markdown("**Método para profundidad asumida:**")
        modo_profundidad = st.radio(
            "Seleccione cómo definir la profundidad:",
            ["Ingresar profundidad manualmente", "Dejar que el programa calcule automáticamente"],
            horizontal=True
        )
    
    st.markdown("---")
    
    # ==========================================
    # CÁLCULOS PRELIMINARES (VOLUMEN Y POTENCIA)
    # ==========================================
    Q_m3s = Q_md / 86400.0
    t_seg = t_min * 60.0
    Volumen = Q_m3s * t_seg
    Potencia = (G**2) * Volumen * mu
    
    st.info(f"**Volumen requerido:** {Volumen:.2f} m³ | **Potencia disipada:** {Potencia:.2f} W")
    
    # ==========================================
    # FUNCIÓN PARA REDONDEAR AL VALOR PRÁCTICO MÁS CERCANO
    # ==========================================
    def redondear_lado(valor):
        """Redondea al valor práctico más cercano (0.5 m o 1 m)"""
        return round(valor * 2) / 2
    
    # ==========================================
    # SELECCIÓN DE PROFUNDIDAD ASUMIDA (a)
    # ==========================================
    if modo_profundidad == "Ingresar profundidad manualmente":
        a = st.number_input(
            "Profundidad útil asumida a (m):", 
            min_value=1.0, max_value=10.0, value=4.0, step=0.5,
            key="profundidad_asumida",
            help="Profundidad asumida para el cálculo inicial"
        )
        
        # Calcular área superficial
        A_sup = Volumen / a
        L_teorico = math.sqrt(A_sup)
        L = redondear_lado(L_teorico)
        
        # Mostrar resultados intermedios
        col_check1, col_check2, col_check3 = st.columns(3)
        with col_check1:
            st.metric("Área superficial", f"{A_sup:.2f} m²")
        with col_check2:
            st.metric("Lado teórico", f"{L_teorico:.2f} m")
        with col_check3:
            st.metric("Lado adoptado", f"{L:.2f} m")
        
        st.info(f"**Nota:** El lado se redondea al valor práctico más cercano: {L_teorico:.2f} m → {L:.2f} m")
        st.success(f"**Dimensiones del tanque:** {L:.2f} m × {L:.2f} m × {a:.2f} m (profundidad)")
        
        # Verificar que el volumen se cumple aproximadamente
        Volumen_calculado = L * L * a
        error_volumen = abs(Volumen_calculado - Volumen) / Volumen * 100
        if error_volumen > 5:
            st.warning(f"⚠️ El volumen resultante es {Volumen_calculado:.2f} m³, que difiere en {error_volumen:.1f}% del requerido ({Volumen:.2f} m³).")
    
    else:  # Modo automático
        st.markdown("### 🔄 Cálculo Automático de Profundidad")
        st.write("El programa itera diferentes profundidades asumidas para encontrar la mejor opción.")
        
        # Probar diferentes profundidades asumidas
        opciones_a = [3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0]
        resultados = []
        
        for a_test in opciones_a:
            A_sup_test = Volumen / a_test
            L_teorico = math.sqrt(A_sup_test)
            L_red = redondear_lado(L_teorico)
            Volumen_calc = L_red * L_red * a_test
            error = abs(Volumen_calc - Volumen) / Volumen * 100
            
            resultados.append({
                "a asumida (m)": a_test,
                "L teórico (m)": round(L_teorico, 2),
                "L adoptado (m)": L_red,
                "Volumen real (m³)": round(Volumen_calc, 2),
                "Error (%)": round(error, 1)
            })
        
        # Mostrar tabla de resultados
        import pandas as pd
        df_resultados = pd.DataFrame(resultados)
        st.dataframe(df_resultados, use_container_width=True, hide_index=True)
        
        # Seleccionar la opción con menor error
        mejor_opcion = min(resultados, key=lambda x: x["Error (%)"])
        
        st.success(f"**✅ Mejor opción seleccionada:**")
        st.markdown(f"""
        - Profundidad asumida a = {mejor_opcion['a asumida (m)']:.2f} m
        - Lado del tanque L = {mejor_opcion['L adoptado (m)']:.2f} m
        - Dimensiones: {mejor_opcion['L adoptado (m)']:.2f} m × {mejor_opcion['L adoptado (m)']:.2f} m × {mejor_opcion['a asumida (m)']:.2f} m
        - Volumen real = {mejor_opcion['Volumen real (m³)']:.2f} m³ (error {mejor_opcion['Error (%)']:.1f}%)
        """)
        
        a = mejor_opcion['a asumida (m)']
        L = mejor_opcion['L adoptado (m)']
    
    # ==========================================
    # CÁLCULO DEL ÁREA DE PALETAS
    # ==========================================
    # Área transversal de referencia (L × a) - usando profundidad asumida
    A_transversal_paletas = L * a * porcentaje_area_paletas
    A_paletas_total = A_transversal_paletas
    
    # ==========================================
    # DIMENSIONES DE LAS PALETAS
    # ==========================================
    # Ancho de paleta = 1 / número de paletas
    ancho_paleta = 1.0 / num_paletas
    
    # Área de una paleta
    area_una_paleta = A_paletas_total / num_paletas
    
    # Largo de cada paleta
    largo_paleta = area_una_paleta / ancho_paleta
    
    # ==========================================
    # VERIFICACIÓN GEOMÉTRICA: El largo de la paleta + 2×holgura ≤ Lado del tanque
    # ==========================================
    espacio_requerido = largo_paleta + 2 * espacio_libre
    
    if espacio_requerido > L:
        st.error(f"""
        ❌ **ERROR DE DIMENSIONAMIENTO GEOMÉTRICO**
        
        - Largo de paleta: {largo_paleta:.3f} m
        - Holgura en cada extremo: {espacio_libre:.2f} m
        - Espacio total requerido (largo + 2×holgura): {espacio_requerido:.3f} m
        - Lado disponible del tanque: {L:.2f} m
        
        **El largo de la paleta + holguras excede el ancho del tanque.**
        
        **Soluciones posibles:**
        1. Aumentar la profundidad asumida (a) para aumentar L
        2. Disminuir el porcentaje de área de paletas
        3. Aumentar el número de paletas (disminuye el ancho y largo)
        4. Aumentar la holgura (no recomendado)
        """)
        st.stop()
    else:
        st.success(f"✅ Verificación geométrica superada: {espacio_requerido:.3f} m ≤ {L:.2f} m")
    
    # ==========================================
    # CÁLCULO DE Cd SEGÚN RELACIÓN LARGO/ANCHO
    # ==========================================
    relacion = largo_paleta / ancho_paleta
    
    if relacion <= 1:
        Cd = 1.16
    elif relacion < 5:
        Cd = 1.20
    elif relacion < 20:
        Cd = 1.50
    else:
        Cd = 1.90
    
    # ==========================================
    # CÁLCULO DEL RADIO DE GIRO
    # ==========================================
    radio_eje_a_pared = L / 2
    radio_exterior_paleta = radio_eje_a_pared - espacio_libre
    radio_giro = radio_exterior_paleta - (ancho_paleta / 2)
    
    if radio_giro <= 0:
        st.error(f"❌ Error: El radio de giro calculado es {radio_giro:.2f} m. Revise la holgura o el ancho de paleta.")
        st.stop()
    
    # ==========================================
    # VELOCIDAD RELATIVA Y DE PALETAS
    # ==========================================
    v_relativa = ((2 * Potencia) / (Cd * rho * A_paletas_total)) ** (1/3)
    V_paleta = v_relativa / (1 - velocidad_arrastre)
    N_rpm = (V_paleta / (2 * math.pi * radio_giro)) * 60
    Gt = G * t_seg
    
    # ==========================================
    # BOTÓN DE CÁLCULO Y VISUALIZACIÓN
    # ==========================================
    if st.button("🚀 Calcular y Mostrar Procedimiento", type="primary"):
        
        # ==========================================
        # IMPRESIÓN DEL PROCEDIMIENTO
        # ==========================================
        st.markdown("---")
        st.subheader("📝 Procedimiento de Cálculo Detallado")
        
        # Paso 1: Volumen
        st.markdown("**Paso 1: Calcular el volumen de la cámara de floculación**")
        st.latex(r"V = Q \times t")
        st.markdown(f"$$V = \\left(\\frac{{{Q_md}}}{86400}\\right) \\times ({t_min} \\times 60) = {Q_m3s:.4f} \\times {t_seg:.1f} = {Volumen:.2f} \\text{{ m}}^3$$")
        
        # Paso 2: Potencia
        st.markdown("**Paso 2: Calcular la Potencia disipada requerida**")
        st.latex(r"P = G^2 \times V \times \mu")
        st.markdown(f"$$P = ({G:.1f})^2 \\times {Volumen:.2f} \\times {mu:.6f} = {Potencia:.2f} \\text{{ Watts}}$$")
        
        # Paso 3: Dimensiones del tanque (CORREGIDO - sin profundidad real)
        st.markdown("**Paso 3: Dimensionar el tanque (sección cuadrada)**")
        st.markdown(f"Con la profundidad asumida $a = {a:.2f} \\text{{ m}}$:")
        st.latex(r"A_{sup} = \frac{V}{a}")
        st.markdown(f"$$A_{{sup}} = \\frac{{{Volumen:.2f}}}{{{a:.2f}}} = {Volumen/a:.2f} \\text{{ m}}^2$$")
        st.latex(r"L_{teórico} = \sqrt{A_{sup}}")
        st.markdown(f"$$L_{{teórico}} = \\sqrt{{{Volumen/a:.2f}}} = {math.sqrt(Volumen/a):.2f} \\text{{ m}}$$")
        st.markdown(f"**Se redondea al valor práctico más cercano:** $L = {L:.2f} \\text{{ m}}$")
        st.markdown(f"**Dimensiones finales del tanque:**")
        st.latex(r"\text{Tanque} = L \times L \times a")
        st.markdown(f"$$\\text{{Tanque}} = {L:.2f} \\text{{ m}} \\times {L:.2f} \\text{{ m}} \\times {a:.2f} \\text{{ m}}$$")
        
        # Verificación de volumen
        Volumen_calc = L * L * a
        st.markdown(f"**Volumen resultante:** $V = {L:.2f}^2 \\times {a:.2f} = {Volumen_calc:.2f} \\text{{ m}}^3$")
        
        # Paso 4: Área de paletas
        st.markdown("**Paso 4: Calcular el área de paletas en movimiento**")
        st.markdown(f"Área transversal del tanque (con profundidad asumida $a$):")
        st.latex(r"A_{trans} = L \times a")
        st.markdown(f"$$A_{{trans}} = {L:.2f} \\times {a:.2f} = {L*a:.2f} \\text{{ m}}^2$$")
        st.markdown(f"Las paletas ocuparán el {porcentaje_area_paletas*100:.0f}% de esta área:")
        st.latex(r"A_p = A_{trans} \times 0.20")
        st.markdown(f"$$A_p = {L*a:.2f} \\times {porcentaje_area_paletas:.2f} = {A_paletas_total:.2f} \\text{{ m}}^2$$")
        
        # Paso 5: Dimensiones de paletas
        st.markdown("**Paso 5: Dimensiones individuales de las paletas**")
        st.markdown(f"Número de paletas: $N = {num_paletas}$")
        st.latex(r"A_{1p} = \frac{A_p}{N}")
        st.markdown(f"$$A_{{1p}} = \\frac{{{A_paletas_total:.2f}}}{{{num_paletas}}} = {area_una_paleta:.3f} \\text{{ m}}^2$$")
        st.markdown(f"Ancho de paleta (según especificación $w = 1/N$):")
        st.latex(r"w = \frac{1}{N}")
        st.markdown(f"$$w = \\frac{{1}}{{{num_paletas}}} = {ancho_paleta:.3f} \\text{{ m}}$$")
        st.markdown(f"**El largo de cada paleta se calcula como:**")
        st.latex(r"L_{p} = \frac{A_{1p}}{w}")
        st.markdown(f"$$L_{{p}} = \\frac{{{area_una_paleta:.3f}}}{{{ancho_paleta:.3f}}} = {largo_paleta:.3f} \\text{{ m}}$$")
        
        # Verificación geométrica
        st.markdown("**Verificación geométrica (holguras):**")
        st.markdown(f"- Largo de paleta: {largo_paleta:.3f} m")
        st.markdown(f"- Holgura en cada extremo: {espacio_libre:.2f} m")
        st.markdown(f"- Espacio total requerido: {largo_paleta:.3f} + 2×{espacio_libre:.2f} = {espacio_requerido:.3f} m")
        st.markdown(f"- Lado del tanque: {L:.2f} m")
        st.markdown(f"- **Resultado:** {espacio_requerido:.3f} ≤ {L:.2f} → **{'✅ Cumple' if espacio_requerido <= L else '❌ No cumple'}**")
        
        # Paso 6: Coeficiente de arrastre
        st.markdown("**Paso 6: Coeficiente de arrastre $C_d$**")
        st.markdown(f"Relación $L_p/w = {relacion:.2f}$")
        st.markdown("| Cd | Longitud/Ancho |")
        st.markdown("|----|----------------|")
        st.markdown("| 1.16 | 1 |")
        st.markdown("| 1.20 | 5 |")
        st.markdown("| 1.50 | 20 |")
        st.markdown("| 1.90 | ∞ |")
        st.markdown(f"**→ $C_d = {Cd}$**")
        
        # Paso 7: Radio de giro
        st.markdown("**Paso 7: Radio de giro $R$**")
        st.markdown(f"Distancia del eje a la pared:")
        st.latex(r"r_{eje-pared} = \frac{L}{2}")
        st.markdown(f"$$r_{{eje-pared}} = \\frac{{{L:.2f}}}{2} = {radio_eje_a_pared:.2f} \\text{{ m}}$$")
        st.markdown(f"Holgura asumida: $e = {espacio_libre:.2f} \\text{{ m}}$")
        st.markdown(f"Radio exterior de paleta:")
        st.latex(r"r_{ext} = r_{eje-pared} - e")
        st.markdown(f"$$r_{{ext}} = {radio_eje_a_pared:.2f} - {espacio_libre:.2f} = {radio_exterior_paleta:.2f} \\text{{ m}}$$")
        st.markdown(f"Radio de giro (centro de la paleta):")
        st.latex(r"R = r_{ext} - \frac{w}{2}")
        st.markdown(f"$$R = {radio_exterior_paleta:.2f} - {ancho_paleta/2:.3f} = {radio_giro:.2f} \\text{{ m}}$$")
        
        # Paso 8: Velocidad relativa
        st.markdown("**Paso 8: Velocidad relativa $v$**")
        st.latex(r"v = \left(\frac{2P}{C_d \cdot \rho \cdot A_p}\right)^{1/3}")
        st.markdown(f"$$v = \\left(\\frac{{2 \\times {Potencia:.2f}}}{{{Cd} \\times {rho} \\times {A_paletas_total:.2f}}}\\right)^{{1/3}} = {v_relativa:.3f} \\text{{ m/s}}$$")
        
        # Paso 9: Velocidad de paletas
        st.markdown("**Paso 9: Velocidad de las paletas $V_p$**")
        st.markdown(f"El agua viaja al {velocidad_arrastre*100:.0f}% de $V_p$ (arrastre), entonces $v = 0.75 V_p$:")
        st.latex(r"V_p = \frac{v}{1 - \text{arrastre}}")
        st.markdown(f"$$V_p = \\frac{{{v_relativa:.3f}}}{{{1-velocidad_arrastre:.2f}}} = {V_paleta:.3f} \\text{{ m/s}}$$")
        
        # Paso 10: Velocidad de rotación
        st.markdown("**Paso 10: Velocidad de rotación $N$**")
        st.latex(r"N = \frac{V_p \times 60}{2 \pi R}")
        st.markdown(f"$$N = \\frac{{{V_paleta:.3f} \\times 60}}{{2 \\pi \\times {radio_giro:.2f}}} = {N_rpm:.2f} \\text{{ RPM}}$$")
        
        # Paso 11: Parámetro de Camp
        st.markdown("**Paso 11: Parámetro Adimensional $G \\cdot t$**")
        st.latex(r"G \cdot t = G \times t_{seg}")
        st.markdown(f"$$G \\cdot t = {G:.1f} \\times {t_seg:.0f} = {Gt:,.0f}$$")
        
        # ==========================================
        # VERIFICACIÓN DE NORMATIVA
        # ==========================================
        st.markdown("---")
        st.subheader("✅ Verificación de Parámetros Normativos")
        
        verificaciones = []
        
        # Gt
        if 10000 <= Gt <= 100000:
            verificaciones.append(("Número de Camp (Gt)", f"{Gt:,.0f}", "✅ Cumple", "10,000 a 100,000"))
        else:
            verificaciones.append(("Número de Camp (Gt)", f"{Gt:,.0f}", "⚠️ No cumple", "10,000 a 100,000"))
        
        # RPM
        if 1.0 <= N_rpm <= 6.0:
            verificaciones.append(("Velocidad de rotación", f"{N_rpm:.2f} RPM", "✅ Cumple", "1 a 6 RPM"))
        else:
            verificaciones.append(("Velocidad de rotación", f"{N_rpm:.2f} RPM", "⚠️ No cumple", "1 a 6 RPM"))
        
        # Porcentaje de área de paletas
        porcentaje_real = (A_paletas_total / (L * a)) * 100
        if 10 <= porcentaje_real <= 25:
            verificaciones.append(("Área de paletas", f"{porcentaje_real:.1f}%", "✅ Cumple", "10% - 25%"))
        else:
            verificaciones.append(("Área de paletas", f"{porcentaje_real:.1f}%", "⚠️ Revisar", "10% - 25%"))
        
        # Velocidad de paletas
        if V_paleta <= 0.9:
            verificaciones.append(("Velocidad de paletas", f"{V_paleta:.2f} m/s", "✅ Cumple", "< 0.9 m/s"))
        else:
            verificaciones.append(("Velocidad de paletas", f"{V_paleta:.2f} m/s", "⚠️ No cumple", "< 0.9 m/s"))
        
        # Verificación geométrica
        if espacio_requerido <= L:
            verificaciones.append(("Verificación geométrica", f"{espacio_requerido:.2f} ≤ {L:.2f}", "✅ Cumple", "Largo + 2e ≤ L"))
        else:
            verificaciones.append(("Verificación geométrica", f"{espacio_requerido:.2f} > {L:.2f}", "❌ No cumple", "Largo + 2e ≤ L"))
        
        st.table({
            "Parámetro": [v[0] for v in verificaciones],
            "Valor": [v[1] for v in verificaciones],
            "Estado": [v[2] for v in verificaciones],
            "Norma": [v[3] for v in verificaciones]
        })
        
        # ==========================================
        # PLANO EN PERFIL
        # ==========================================
        st.markdown("---")
        st.subheader("📐 Plano en Perfil - Corte Simple")
        
        fig, ax = plt.subplots(figsize=(12, 8))
        
        # Dibujar tanque (con profundidad a)
        rect_tanque = plt.Rectangle((0, 0), L, a, linewidth=2, edgecolor='black', facecolor='lightblue', alpha=0.3)
        ax.add_patch(rect_tanque)
        ax.fill_between([0, L], 0, a, color='lightblue', alpha=0.5)
        
        # Eje vertical
        eje_x = L/2
        ax.plot([eje_x, eje_x], [0, a], 'k-', linewidth=2, label='Eje vertical')
        
        # Posición de la paleta (a media altura)
        y_paleta = a / 2
        
        # Dibujar paletas
        ancho_visual = ancho_paleta * 0.8
        largo_visual = largo_paleta
        
        # Paleta izquierda
        x_izq_inicio = eje_x - radio_giro - ancho_visual/2
        rect_paleta_izq = plt.Rectangle((x_izq_inicio, y_paleta - 0.1), ancho_visual, 0.2, 
                                         linewidth=2, edgecolor='darkred', facecolor='red', alpha=0.8)
        ax.add_patch(rect_paleta_izq)
        
        # Paleta derecha
        x_der_inicio = eje_x + radio_giro - ancho_visual/2
        rect_paleta_der = plt.Rectangle((x_der_inicio, y_paleta - 0.1), ancho_visual, 0.2, 
                                         linewidth=2, edgecolor='darkred', facecolor='red', alpha=0.8)
        ax.add_patch(rect_paleta_der)
        
        # Líneas de largo
        ax.plot([eje_x - radio_giro - largo_visual/2, eje_x - radio_giro + largo_visual/2], 
                [y_paleta + 0.15, y_paleta + 0.15], 'b-', linewidth=3, alpha=0.7)
        ax.plot([eje_x + radio_giro - largo_visual/2, eje_x + radio_giro + largo_visual/2], 
                [y_paleta + 0.15, y_paleta + 0.15], 'b-', linewidth=3, alpha=0.7)
        
        # Anotaciones
        ax.annotate('Eje vertical', xy=(eje_x, a-0.5), xytext=(eje_x + 0.3, a-0.8),
                    arrowprops=dict(arrowstyle='->'), fontsize=10)
        ax.annotate('Paleta', xy=(x_der_inicio + 0.2, y_paleta), xytext=(x_der_inicio + 0.5, y_paleta + 0.3),
                    arrowprops=dict(arrowstyle='->'), fontsize=10)
        ax.annotate(f'R = {radio_giro:.2f} m', xy=(eje_x + radio_giro/2, y_paleta), 
                    xytext=(eje_x + radio_giro/2 + 0.3, y_paleta + 0.4),
                    arrowprops=dict(arrowstyle='->'), fontsize=9)
        
        # Línea de cota para radio
        ax.plot([eje_x, eje_x + radio_giro], [y_paleta - 0.3, y_paleta - 0.3], 'k--', alpha=0.5)
        ax.plot([eje_x, eje_x], [y_paleta - 0.35, y_paleta - 0.25], 'k-', alpha=0.5)
        ax.plot([eje_x + radio_giro, eje_x + radio_giro], [y_paleta - 0.35, y_paleta - 0.25], 'k-', alpha=0.5)
        ax.text(eje_x + radio_giro/2, y_paleta - 0.4, f'R = {radio_giro:.2f} m', ha='center', fontsize=9)
        
        # Configuración
        ax.set_xlim(-0.5, L + 0.5)
        ax.set_ylim(-0.5, a + 0.5)
        ax.set_xlabel('Ancho del tanque (m)', fontsize=12)
        ax.set_ylabel('Altura (m)', fontsize=12)
        ax.set_title('Floculador de Paletas de Eje Vertical - Corte Transversal', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.legend(['Eje vertical', 'Paletas'], loc='upper right')
        
        # Cotas
        ax.annotate(f'L = {L:.2f} m', xy=(L/2, -0.15), ha='center', fontsize=10, fontweight='bold')
        ax.annotate(f'a = {a:.2f} m', xy=(L + 0.15, a/2), va='center', fontsize=10, fontweight='bold', rotation=90)
        ax.annotate(f'Holgura = {espacio_libre:.2f} m', xy=(L - 0.8, a - 0.2), fontsize=9, style='italic')
        ax.annotate(f'Distancia fondo-paleta = {y_paleta:.2f} m', xy=(-0.5, y_paleta), va='center', fontsize=9)
        ax.annotate(f'Distancia paleta-superficie = {a - y_paleta:.2f} m', xy=(-0.5, a - 0.3), fontsize=9)
        
        st.pyplot(fig)
        
        # ==========================================
        # RESUMEN FINAL
        # ==========================================
        st.markdown("---")
        st.subheader("📊 Resumen Final del Dimensionamiento")
        
        col_res1, col_res2, col_res3 = st.columns(3)
        with col_res1:
            st.metric("Volumen del tanque", f"{Volumen:.2f} m³")
            st.metric("Dimensiones tanque", f"{L:.2f} m × {L:.2f} m × {a:.2f} m")
        with col_res2:
            st.metric("Potencia disipada", f"{Potencia:.2f} W")
            st.metric("Número de paletas", f"{num_paletas}")
            st.metric("Largo de paletas", f"{largo_paleta:.3f} m")
            st.metric("Ancho de paleta", f"{ancho_paleta:.3f} m")
        with col_res3:
            st.metric("Velocidad de rotación", f"{N_rpm:.2f} RPM")
            st.metric("Velocidad de paletas", f"{V_paleta:.3f} m/s")
            st.metric("Velocidad relativa", f"{v_relativa:.3f} m/s")
            st.metric("G·t", f"{Gt:,.0f}")
        
        st.success("✅ Dimensionamiento completado exitosamente!")