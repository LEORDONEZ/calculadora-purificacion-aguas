import math
import streamlit as st

def calcular_desempeno_3132(d_impulsor, D_tanque, H_agua, rpm, k_turbina, viscosidad):
    # 1. Conversiones iniciales
    rps = rpm / 60
    densidad = 1000 # kg/m3
    
    # 2. Volumen del tanque
    # V = (pi * D^2 / 4) * H
    volumen = (math.pi * (D_tanque ** 2) / 4) * H_agua
    
    # 3. Cálculo de Potencia (Ecuación de Rushton)
    # P = K * rho * N^3 * d^5
    potencia = k_turbina * densidad * (rps ** 3) * (d_impulsor ** 5)
    
    # 4. Cálculo del Gradiente de Velocidad (G) de Camp y Stein
    # G = sqrt(P / (mu * V))
    gradiente = math.sqrt(potencia / (viscosidad * volumen))
    
    # 5. Cálculo del Número de Reynolds
    # N_RE = (rho * N * d^2) / mu
    reynolds = (densidad * rps * (d_impulsor ** 2)) / viscosidad
    
    # Mostrar resultados en Streamlit
    st.success("✅ Cálculos de Evaluación de Desempeño Completados")
    st.markdown("### 📝 Procedimiento y Resultados")
    
    st.markdown(f"""
    * **1. Velocidad de rotación en r.p.s. ($N$):**
      * Fórmula: $N = RPM / 60$
      * $N = {rpm} / 60 = {rps:.2f} \text{{ r.p.s.}}$
      
    * **2. Volumen del tanque ($V$):**
      * Fórmula: $V = (\pi \cdot D^2 / 4) \cdot H$
      * $V = (\pi \cdot {D_tanque}^2 / 4) \cdot {H_agua} = {volumen:.2f} \text{{ m}}^3$
      
    * **3. Consumo de Potencia en Mezcla ($P$):**
      * Fórmula: $P = K \cdot \\rho \cdot N^3 \cdot d^5$
      * Sustitución: $P = {k_turbina} \cdot {densidad} \cdot ({rps:.2f})^3 \cdot ({d_impulsor})^5$
      * **Resultado: $P = {potencia:.2f} \text{{ W}}$** ({(potencia/1000):.2f} kW)
      
    * **4. Gradiente de Velocidad ($G$):**
      * Fórmula: $G = \sqrt{{P / (\mu \cdot V)}}$
      * Sustitución: $G = \sqrt{{{potencia:.2f} / ({viscosidad:.6f} \cdot {volumen:.2f})}}$
      * **Resultado: $G = {gradiente:.2f} \text{{ s}}^{{-1}}$**
      
    * **5. Número de Reynolds ($N_{{RE}}$):**
      * Fórmula: $N_{{RE}} = (\\rho \cdot N \cdot d^2) / \mu$
      * Sustitución: $N_{{RE}} = ({densidad} \cdot {rps:.2f} \cdot ({d_impulsor})^2) / {viscosidad:.6f}$
      * **Resultado: $N_{{RE}} = {reynolds:,.0f}$** (Régimen Turbulento)
    """)