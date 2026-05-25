import math
import streamlit as st

def calcular_potencia_reynolds_3134(G, volumen, diametro, eficiencia, viscosidad, k_turbina):
    densidad = 1000 # kg/m3 (Densidad estándar del agua)
    
    # 1. Cálculo de la Potencia Neta en mezcla (P)
    # Despejada de la ecuación de Camp y Stein: G = sqrt(P / (mu * V)) -> P = G^2 * mu * V
    potencia_neta = (G ** 2) * viscosidad * volumen
    
    # 2. Cálculo de la Potencia del Motor
    potencia_motor = potencia_neta / eficiencia
    
    # 3. Cálculo de la Velocidad de Rotación (N) en r.p.s.
    # Despejada de la ecuación de Rushton: P = K * rho * N^3 * d^5 -> N = (P / (K * rho * d^5))^(1/3)
    n_cubo = potencia_neta / (k_turbina * densidad * (diametro ** 5))
    rps = n_cubo ** (1/3)
    rpm = rps * 60
    
    # 4. Cálculo del Número de Reynolds
    # N_RE = (rho * N * d^2) / mu
    reynolds = (densidad * rps * (diametro ** 2)) / viscosidad
    
    # Imprimir los resultados estructurados en Streamlit
    st.success("✅ Cálculos del Problema 3.13.4 Completados")
    st.markdown("### 📝 Procedimiento y Resultados")
    
    st.markdown(f"""
    * **1. Potencia Neta Requerida ($P$):**
      * Fórmula: $P = G^2 \cdot \mu \cdot V$
      * Sustitución: $P = ({G})^2 \cdot {viscosidad:.6f} \cdot {volumen}$
      * **Resultado: $P = {potencia_neta:,.2f} \text{{ W}}$**
      
    * **2. Potencia del Motor:**
      * Fórmula: $P_{{motor}} = P / \text{{Eficiencia}}$
      * Sustitución: $P_{{motor}} = {potencia_neta:,.2f} / {eficiencia}$
      * **Resultado: $P_{{motor}} = {potencia_motor:,.2f} \text{{ W}}$** ({potencia_motor/1000:.2f} kW)
      
    * **3. Velocidad de Rotación ($N$):**
      * Fórmula: $N = [P / (K \cdot \\rho \cdot d^5)]^{{1/3}}$
      * Sustitución: $N = [{potencia_neta:,.2f} / ({k_turbina} \cdot {densidad} \cdot {diametro}^5)]^{{1/3}}$
      * **Resultado: $N = {rps:.3f} \text{{ r.p.s.}}$** ({rpm:.1f} r.p.m.)
      
    * **4. Número de Reynolds ($N_{{RE}}$):**
      * Fórmula: $N_{{RE}} = (\\rho \cdot N \cdot d^2) / \mu$
      * Sustitución: $N_{{RE}} = ({densidad} \cdot {rps:.3f} \cdot {diametro}^2) / {viscosidad:.6f}$
      * **Resultado: $N_{{RE}} = {reynolds:,.0f}$** (Régimen Turbulento)
    """)