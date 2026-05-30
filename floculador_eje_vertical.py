import streamlit as st
import matplotlib.pyplot as plt
import matplotlib.patches as patches

def mostrar_floculador_eje_vertical():
    st.header("⚙️ Floculadores de Eje Vertical (Diseño y Verificación)")
    st.markdown("Basado en el Ejemplo 4.9 de *Purificación del Agua* - Jairo Alberto Romero Rojas.")
    
    st.subheader("1. Datos de Entrada")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        Q = st.number_input("Caudal Máximo Diario (m³/s)", value=3.0, min_value=0.01)
        num_tanques = st.number_input("Número de Tanques", value=2, min_value=1, step=1)
        series_por_tanque = st.number_input("Series por tanque", value=2, min_value=1, step=1)
    
    with col2:
        L = st.number_input("Longitud del tanque (m)", value=26.0, min_value=1.0)
        W = st.number_input("Ancho del tanque (m)", value=17.0, min_value=1.0)
        D = st.number_input("Profundidad (m)", value=5.0, min_value=1.0)
        
    with col3:
        mu = st.number_input("Viscosidad (Pa·s)", value=0.001, format="%.5f")
        eficiencia = st.number_input("Eficiencia del motor (%)", value=80.0, min_value=1.0, max_value=100.0) / 100.0
        vel_paso = st.number_input("Vel. en pantallas (m/s)", value=0.3, help="Típico 0.3 m/s para no romper el floc")

    st.markdown("---")
    st.subheader("2. Etapas de Floculación (Mezcla Gradual)")
    num_etapas = st.number_input("¿Cuántas etapas de floculación tiene el sistema?", value=3, min_value=1, step=1)
    
    # Entradas dinámicas para los gradientes
    cols_G = st.columns(num_etapas)
    gradientes = []
    for i in range(num_etapas):
        with cols_G[i]:
            # Valores por defecto similares al libro (90, 90, 50 para 3 etapas)
            def_val = 90.0 if i < num_etapas - 1 else 50.0
            g = st.number_input(f"Gradiente Etapa {i+1} (s⁻¹)", value=float(def_val), min_value=0.0)
            gradientes.append(g)

    if st.button("🚀 Calcular y Generar Esquema", use_container_width=True):
        st.markdown("---")
        st.subheader("3. Memoria de Cálculo Paso a Paso")
        
        # Cálculos de Geometría
        total_floc_por_tanque = series_por_tanque * num_etapas
        total_floc_planta = total_floc_por_tanque * num_tanques
        largo_unidad = L / num_etapas
        ancho_unidad = W / series_por_tanque
        area_unidad = ancho_unidad * largo_unidad
        volumen_unidad = area_unidad * D
        
        st.markdown(f"**Número de floculadores:** Sobre cada tanque se localizan `{series_por_tanque}` series de `{num_etapas}` etapas.")
        st.markdown(f"Total por tanque: `{total_floc_por_tanque}`. Total en la planta: `{total_floc_planta}` floculadores.")
        st.latex(rf"\text{{Área de cada unidad}} = \left(\frac{{{W}}}{{{series_por_tanque}}}\right) \times \left(\frac{{{L}}}{{{num_etapas}}}\right) = {ancho_unidad:.2f} \times {largo_unidad:.2f} = {area_unidad:.2f} \text{{ m}}^2")
        st.latex(rf"\text{{Volumen por unidad}} (V) = {area_unidad:.2f} \times {D} = {volumen_unidad:.2f} \text{{ m}}^3")
        
        # Cálculos de Potencia
        st.markdown("**Cálculo de Potencia requerida por etapa ($P = G^2 V \mu$):**")
        
        potencias_adoptadas = []
        for i, g in enumerate(gradientes):
            P_neta = (g**2) * volumen_unidad * mu
            P_motor = P_neta / eficiencia
            potencias_adoptadas.append(P_motor)
            
            st.markdown(f"- **Etapa {i+1} ($G = {g} \\text{{ s}}^{{-1}}$):**")
            st.latex(rf"P_{{neta}} = ({g})^2 \times {volumen_unidad:.2f} \times {mu} = {P_neta:.0f} \text{{ W}}")
            st.latex(rf"P_{{motor}} = \frac{{{P_neta:.0f}}}{{{eficiencia}}} = {P_motor:.0f} \text{{ W}} \quad \approx {P_motor/1000:.1f} \text{{ kW}}")

        # Cálculo de pantallas
        caudal_por_tanque = Q / num_tanques
        area_pantalla = caudal_por_tanque / vel_paso
        
        st.markdown("**Pantallas de Separación:**")
        st.markdown(f"Se adopta una velocidad de paso de `{vel_paso} m/s` para no romper el floc.")
        st.latex(rf"A = \frac{{Q_{{tanque}}}}{{v}} = \frac{{{caudal_por_tanque:.2f}}}{{{vel_paso}}} = {area_pantalla:.2f} \text{{ m}}^2 \text{{ por tanque}}")

        st.markdown("---")
        st.subheader("4. Verificación de Normativa (RAS / Literatura)")
        
        cumple_ras = True
        
        # 1. Gradiente decreciente
        gradiente_decreciente = all(gradientes[i] >= gradientes[i+1] for i in range(len(gradientes)-1))
        if gradiente_decreciente:
            st.success("✅ **Gradiente Decreciente:** El gradiente disminuye (o se mantiene) a lo largo de las etapas, permitiendo el crecimiento del floc sin romperlo (Cumple normativa).")
        else:
            st.error("❌ **Gradiente Decreciente:** Los gradientes no son decrecientes. La turbulencia aumenta en etapas posteriores, lo cual destruirá el floc formado. Revise el diseño.")
            cumple_ras = False
            
        # 2. Rango del Gradiente
        if any(g > 100 for g in gradientes) or any(g < 10 for g in gradientes):
            st.warning("⚠️ **Rango de Gradiente:** Se recomiendan gradientes entre 10 s⁻¹ y 100 s⁻¹ para floculación. Valores fuera de este rango podrían ser ineficientes.")
        else:
            st.success("✅ **Rango de Gradiente:** Todos los gradientes están dentro del rango típico de floculación (10 - 100 s⁻¹).")
            
        # 3. Tiempo de Retención
        volumen_total_planta = L * W * D * num_tanques
        tiempo_retencion_s = volumen_total_planta / Q
        tiempo_retencion_m = tiempo_retencion_s / 60
        
        if 20 <= tiempo_retencion_m <= 40:
            st.success(f"✅ **Tiempo de Retención:** {tiempo_retencion_m:.1f} minutos. Está dentro del rango óptimo (20 a 40 minutos).")
        else:
            st.warning(f"⚠️ **Tiempo de Retención:** {tiempo_retencion_m:.1f} minutos. La normativa sugiere entre 20 y 40 minutos. Verifica las dimensiones del tanque.")
            
        st.markdown("---")
        st.subheader("5. Esquema de Planta (Vista Superior)")
        
        # Generar Esquema Dinámico con Matplotlib
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # Dibujar un tanque de ejemplo
        rect_tanque = patches.Rectangle((0, 0), L, W, linewidth=2, edgecolor='black', facecolor='aliceblue')
        ax.add_patch(rect_tanque)
        
        # Dibujar líneas divisorias de etapas (Verticales)
        for i in range(1, num_etapas):
            x_line = i * largo_unidad
            ax.plot([x_line, x_line], [0, W], color='gray', linestyle='--', linewidth=2)
            
        # Dibujar líneas divisorias de series (Horizontales)
        for j in range(1, series_por_tanque):
            y_line = j * ancho_unidad
            ax.plot([0, L], [y_line, y_line], color='gray', linestyle='--', linewidth=2)
            
        # Dibujar los floculadores (círculos)
        for i in range(num_etapas):
            for j in range(series_por_tanque):
                # Centro del compartimiento
                cx = (i * largo_unidad) + (largo_unidad / 2)
                cy = (j * ancho_unidad) + (ancho_unidad / 2)
                
                # Círculo del floculador
                radio = min(largo_unidad, ancho_unidad) * 0.35
                circ = patches.Circle((cx, cy), radio, linewidth=1.5, edgecolor='darkblue', facecolor='lightblue', alpha=0.7)
                ax.add_patch(circ)
                
                # Etiqueta de G
                ax.text(cx, cy, f"G={gradientes[i]}\nP={potencias_adoptadas[i]/1000:.1f}kW", 
                        ha='center', va='center', fontsize=8, color='black', weight='bold')

        ax.set_xlim(-1, L + 1)
        ax.set_ylim(-1, W + 1)
        ax.set_aspect('equal')
        ax.set_title(f"Esquema de 1 Tanque ({num_etapas} Etapas, {series_por_tanque} Series)", fontsize=14, pad=15)
        ax.set_xlabel("Longitud (m)")
        ax.set_ylabel("Ancho (m)")
        plt.grid(False)
        
        st.pyplot(fig)

if __name__ == "__main__":
    mostrar_floculador_eje_vertical()