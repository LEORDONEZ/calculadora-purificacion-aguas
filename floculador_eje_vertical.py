import streamlit as st
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import math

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
            def_val = 90.0 if i < num_etapas - 1 else 50.0
            g = st.number_input(f"Gradiente Etapa {i+1} (s⁻¹)", value=float(def_val), min_value=0.0, key=f"grad_{i}")
            gradientes.append(g)

    if st.button("🚀 Calcular y Generar Esquema", use_container_width=True):
        st.markdown("---")
        st.subheader("3. Memoria de Cálculo Paso a Paso")
        
        # ==========================================================
        # CÁLCULOS CORREGIDOS - Área de cada unidad
        # Fórmula CORRECTA: (Ancho / Número de tanques) × (Largo / Número de etapas)
        # ==========================================================
        
        # Dimensiones de cada unidad floculadora
        ancho_unidad = W / num_tanques           # CORREGIDO: Ancho ÷ Número de tanques
        largo_unidad = L / num_etapas            # Largo ÷ Número de etapas
        
        # Área de cada unidad (floculador individual)
        area_unidad = ancho_unidad * largo_unidad
        
        # Volumen de cada unidad
        volumen_unidad = area_unidad * D
        
        # Número total de floculadores
        floc_por_serie = num_etapas
        floc_por_tanque = series_por_tanque * num_etapas
        floc_planta = floc_por_tanque * num_tanques
        
        st.markdown("**Distribución geométrica de los floculadores:**")
        st.markdown(f"""
        - Ancho total del tanque: **{W} m**
        - Número de tanques: **{num_tanques}**
        - **Ancho de cada unidad:** {W} / {num_tanques} = **{ancho_unidad:.3f} m**
        
        - Largo total del tanque: **{L} m**
        - Número de etapas: **{num_etapas}**
        - **Largo de cada unidad:** {L} / {num_etapas} = **{largo_unidad:.3f} m**
        """)
        
        st.markdown(f"**Área de cada unidad floculadora:**")
        st.latex(rf"A_{{unidad}} = \frac{{{W}}}{{{num_tanques}}} \times \frac{{{L}}}{{{num_etapas}}} = {ancho_unidad:.3f} \times {largo_unidad:.3f} = {area_unidad:.3f} \text{{ m}}^2")
        
        # Verificación con el ejemplo
        if W == 17 and num_tanques == 2 and L == 26 and num_etapas == 3:
            st.info(f"📌 **Ejemplo 4.9:** (17/2) × (26/3) = 8.5 × 8.667 = **{area_unidad:.2f} m²** ✓")
        
        st.markdown(f"**Volumen de cada unidad:**")
        st.latex(rf"V = A \times D = {area_unidad:.3f} \times {D} = {volumen_unidad:.3f} \text{{ m}}^3")
        
        st.markdown(f"""
        **Resumen de unidades:**
        - Floculadores por serie: {num_etapas}
        - Floculadores por tanque: {series_por_tanque} × {num_etapas} = **{floc_por_tanque}**
        - Floculadores en planta: {num_tanques} × {floc_por_tanque} = **{floc_planta}**
        """)
        
        # ==========================================================
        # Cálculo de Potencia por etapa
        # ==========================================================
        
        st.markdown("**Cálculo de Potencia requerida por etapa (Camp & Stein):**")
        st.latex(r"P = G^2 \cdot \mu \cdot V")
        
        potencias_neta = []
        potencias_motor = []
        
        for i, g in enumerate(gradientes):
            P_neta = (g ** 2) * volumen_unidad * mu
            P_motor = P_neta / eficiencia
            potencias_neta.append(P_neta)
            potencias_motor.append(P_motor)
            
            st.markdown(f"- **Etapa {i+1}** (G = {g} s⁻¹):")
            st.latex(rf"P_{{neta}} = ({g})^2 \times {volumen_unidad:.3f} \times {mu} = {P_neta:.1f} \text{{ W}}")
            st.latex(rf"P_{{motor}} = \frac{{{P_neta:.1f}}}{{{eficiencia:.2f}}} = {P_motor:.1f} \text{{ W}} = {P_motor/1000:.2f} \text{{ kW}}")

        # ==========================================================
        # Cálculo de pantallas de separación
        # ==========================================================
        
        caudal_por_tanque = Q / num_tanques
        area_pantalla = caudal_por_tanque / vel_paso
        
        st.markdown("**Pantallas de Separación entre etapas:**")
        st.markdown(f"Se adopta una velocidad de paso de `{vel_paso} m/s` para evitar la rotura del floc.")
        st.latex(rf"Q_{{tanque}} = \frac{{{Q}}}{{{num_tanques}}} = {caudal_por_tanque:.3f} \text{{ m}}^3/\text{{s}}")
        st.latex(rf"A_{{pantalla}} = \frac{{Q_{{tanque}}}}{{v}} = \frac{{{caudal_por_tanque:.3f}}}{{{vel_paso}}} = {area_pantalla:.3f} \text{{ m}}^2")
        
        st.info(f"💡 **Nota:** Esta área ({area_pantalla:.2f} m²) corresponde al área de orificios o ventanas en las pantallas que comunican las etapas.")
        
        # ==========================================================
        # Verificación normativa
        # ==========================================================
        
        st.markdown("---")
        st.subheader("4. Verificación de Normativa (RAS / Literatura)")
        
        cumple_ras = True
        
        # 1. Gradiente decreciente
        gradiente_decreciente = all(gradientes[i] >= gradientes[i+1] for i in range(len(gradientes)-1))
        if gradiente_decreciente:
            st.success("✅ **Gradiente Decreciente:** El gradiente disminuye (o se mantiene) a lo largo de las etapas, permitiendo el crecimiento del floc sin romperlo.")
        else:
            st.error("❌ **Gradiente Decreciente:** Los gradientes no son decrecientes. La turbulencia aumenta en etapas posteriores, lo cual destruirá el floc formado.")
            cumple_ras = False
            
        # 2. Rango del Gradiente (10 - 100 s⁻¹)
        gradientes_fuera = [g for g in gradientes if g < 10 or g > 100]
        if gradientes_fuera:
            st.warning(f"⚠️ **Rango de Gradiente:** Los valores {gradientes_fuera} están fuera del rango recomendado (10 - 100 s⁻¹) para floculación.")
        else:
            st.success("✅ **Rango de Gradiente:** Todos los gradientes están dentro del rango típico de floculación (10 - 100 s⁻¹).")
            
        # 3. Tiempo de Retención (20 - 40 minutos)
        volumen_total_planta = L * W * D * num_tanques
        tiempo_retencion_s = volumen_total_planta / Q
        tiempo_retencion_m = tiempo_retencion_s / 60
        
        if 20 <= tiempo_retencion_m <= 40:
            st.success(f"✅ **Tiempo de Retención:** {tiempo_retencion_m:.1f} minutos. Está dentro del rango óptimo (20 a 40 minutos).")
        elif tiempo_retencion_m < 20:
            st.warning(f"⚠️ **Tiempo de Retención:** {tiempo_retencion_m:.1f} minutos. Es MENOR al mínimo recomendado (20 minutos). Aumente las dimensiones del tanque.")
        else:
            st.warning(f"⚠️ **Tiempo de Retención:** {tiempo_retencion_m:.1f} minutos. Es MAYOR al máximo recomendado (40 minutos). Reduzca las dimensiones del tanque.")
            
        # 4. Potencia por unidad de volumen
        st.markdown("---")
        st.markdown("**Potencia por unidad de volumen (P/V):**")
        for i, g in enumerate(gradientes):
            P_volumen = potencias_neta[i] / volumen_unidad
            st.markdown(f"- Etapa {i+1}: P/V = {P_volumen:.2f} W/m³")
            
            if 5 <= P_volumen <= 15:
                st.success(f"  ✓ Adecuado para floculación (rango típico: 5-15 W/m³)")
            else:
                st.info(f"  ℹ️ Fuera del rango típico, verifique el diseño.")
        
        # ==========================================================
        # Generación del esquema
        # ==========================================================
        
        st.markdown("---")
        st.subheader("5. Esquema de Planta (Vista Superior)")
        st.markdown(f"Dimensiones de cada unidad: **{ancho_unidad:.2f} m × {largo_unidad:.2f} m**")
        st.markdown(f"*(Ancho: {W}/{num_tanques} = {ancho_unidad:.2f} m | Largo: {L}/{num_etapas} = {largo_unidad:.2f} m)*")
        
        # Generar Esquema Dinámico con Matplotlib
        fig, ax = plt.subplots(figsize=(12, 8))
        
        # Dibujar el tanque completo
        rect_tanque = patches.Rectangle((0, 0), L, W, linewidth=3, edgecolor='black', facecolor='aliceblue', linestyle='-')
        ax.add_patch(rect_tanque)
        
        # Dibujar líneas divisorias verticales (etapas)
        for i in range(1, num_etapas):
            x_line = i * largo_unidad
            ax.plot([x_line, x_line], [0, W], color='gray', linestyle='--', linewidth=2)
            ax.text(x_line - largo_unidad/2, W + 0.3, f"Etapa {i}", ha='center', fontsize=10, weight='bold')
        
        # Etiqueta de la última etapa
        ax.text(L - largo_unidad/2, W + 0.3, f"Etapa {num_etapas}", ha='center', fontsize=10, weight='bold')
        
        # Dibujar líneas divisorias horizontales (series)
        # NOTA: Las series dividen el ANCHO, no el largo
        ancho_serie = W / series_por_tanque
        for j in range(1, series_por_tanque):
            y_line = j * ancho_serie
            ax.plot([0, L], [y_line, y_line], color='gray', linestyle='--', linewidth=2)
            ax.text(-0.5, y_line - ancho_serie/2, f"Serie {j+1}", va='center', fontsize=10, weight='bold', rotation=90)
        
        # Etiqueta de la primera serie
        ax.text(-0.5, ancho_serie/2, f"Serie 1", va='center', fontsize=10, weight='bold', rotation=90)
        
        # Dibujar los floculadores (círculos) en cada unidad
        for i in range(num_etapas):                 # i = etapa (columna)
            for j in range(series_por_tanque):      # j = serie (fila)
                # Centro del compartimiento
                cx = (i * largo_unidad) + (largo_unidad / 2)
                cy = (j * ancho_serie) + (ancho_serie / 2)
                
                # Círculo del agitador
                radio = min(largo_unidad, ancho_serie) * 0.30
                circ = patches.Circle((cx, cy), radio, linewidth=2, edgecolor='darkblue', facecolor='lightblue', alpha=0.8)
                ax.add_patch(circ)
                
                # Texto con G y potencia
                ax.text(cx, cy, f"G = {gradientes[i]} s⁻¹\nP = {potencias_motor[i]/1000:.1f} kW", 
                        ha='center', va='center', fontsize=8, color='black', weight='bold')
                
                # Aspas del agitador
                angulos = [0, 60, 120, 180, 240, 300]
                for ang in angulos:
                    rad = math.radians(ang)
                    x_end = cx + radio * 0.7 * math.cos(rad)
                    y_end = cy + radio * 0.7 * math.sin(rad)
                    ax.plot([cx, x_end], [cy, y_end], color='navy', linewidth=1.5)
        
        # Flecha de dirección del flujo
        ax.annotate('Dirección del flujo →', xy=(L - 2, W/2), xytext=(L + 2, W/2),
                    arrowprops=dict(arrowstyle='->', color='red', lw=2),
                    fontsize=10, color='red', ha='left')
        
        # Configuración del gráfico
        ax.set_xlim(-2, L + 4)
        ax.set_ylim(-1, W + 1)
        ax.set_aspect('equal')
        ax.set_title(f"Esquema de Floculadores de Eje Vertical\nTanque: {L} m × {W} m | {num_etapas} etapas × {series_por_tanque} series | {num_tanques} tanques", 
                     fontsize=14, pad=20, fontweight='bold')
        ax.set_xlabel("Longitud (m)", fontsize=12)
        ax.set_ylabel("Ancho (m)", fontsize=12)
        ax.grid(False)
        ax.set_facecolor('#f0f8ff')
        
        st.pyplot(fig)
        
        # ==========================================================
        # Tabla resumen
        # ==========================================================
        
        st.markdown("---")
        st.markdown("### 📊 Tabla Resumen de Parámetros de Diseño")
        
        resumen_data = {
            "Parámetro": [
                "Caudal total (Q)",
                "Número de tanques",
                "Series por tanque",
                "Etapas por serie",
                "Total floculadores en planta",
                "Dimensiones del tanque",
                "Dimensiones por unidad",
                "Volumen por unidad",
                "Área de pantallas",
                "Tiempo de retención"
            ],
            "Valor": [
                f"{Q} m³/s",
                f"{num_tanques}",
                f"{series_por_tanque}",
                f"{num_etapas}",
                f"{floc_planta}",
                f"{L} m × {W} m × {D} m",
                f"{ancho_unidad:.2f} m × {largo_unidad:.2f} m",
                f"{volumen_unidad:.2f} m³",
                f"{area_pantalla:.2f} m²",
                f"{tiempo_retencion_m:.1f} min"
            ]
        }
        
        st.dataframe(resumen_data, use_container_width=True, hide_index=True)
        
        # Tabla de potencias por etapa
        st.markdown("### ⚡ Potencias por Etapa")
        
        potencias_data = {
            "Etapa": [f"{i+1}" for i in range(num_etapas)],
            "Gradiente G (s⁻¹)": gradientes,
            "P_neta (W)": [f"{p:.1f}" for p in potencias_neta],
            "P_motor (kW)": [f"{p/1000:.2f}" for p in potencias_motor],
            "P/V (W/m³)": [f"{p/volumen_unidad:.2f}" for p in potencias_neta]
        }
        
        st.dataframe(potencias_data, use_container_width=True, hide_index=True)
        
        # Mensaje final
        if gradiente_decreciente and (20 <= tiempo_retencion_m <= 40):
            st.balloons()
            st.success("🎉 **¡DISEÑO EXCELENTE!** El floculador cumple con todos los criterios de diseño.")
        elif gradiente_decreciente:
            st.warning("⚠️ **DISEÑO ACEPTABLE** El gradiente es decreciente, pero revise el tiempo de retención.")
        else:
            st.error("❌ **DISEÑO NO RECOMENDADO** El gradiente no es decreciente. Ajuste los valores de G por etapa.")


if __name__ == "__main__":
    mostrar_floculador_eje_vertical()