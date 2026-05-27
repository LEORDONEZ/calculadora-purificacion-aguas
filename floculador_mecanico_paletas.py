"""
floculador_mecanico_paletas.py
Módulo para el diseño de floculadores mecánicos de paletas de eje horizontal.
Incluye procedimiento completo paso a paso, verificación normativa y validación de resultados.
"""

import streamlit as st
import math
from typing import Tuple, Dict

# ==========================================================
# CONSTANTES Y PARÁMETROS POR DEFECTO
# ==========================================================

# Valores de Coeficiente de Arrastre (CD) según Rouse
# Basado en la relación L/h (longitud/ancho de la paleta)
TABLA_CD = {
    "L_h <= 1": 1.16,
    "1 < L_h <= 5": 1.20,
    "5 < L_h <= 20": 1.50,
    "L_h > 20": 1.90
}

# Rango óptimo para gradiente de velocidad en floculación (s⁻¹)
RANGO_G = (20, 50)

# Rango óptimo para porcentaje de área transversal
RANGO_AP = (10, 25)

# Velocidad máxima recomendada para paletas (m/s)
VEL_MAX_PALETAS = 0.6

# ==========================================================
# FUNCIONES AUXILIARES
# ==========================================================

def calcular_coeficiente_arrastre(longitud_paleta: float, ancho_paleta: float) -> Tuple[float, float, str]:
    """
    Calcula el coeficiente de arrastre (CD) según los criterios de Rouse.
    
    Args:
        longitud_paleta: Longitud de la paleta (L) en metros
        ancho_paleta: Ancho de la paleta (h) en metros
        
    Returns:
        Tupla (CD, relación_L_h, explicación)
    """
    relacion = longitud_paleta / ancho_paleta
    
    if relacion <= 1:
        cd = 1.16
        rango = "L/h ≤ 1"
    elif relacion <= 5:
        cd = 1.20
        rango = "1 < L/h ≤ 5"
    elif relacion <= 20:
        cd = 1.50
        rango = "5 < L/h ≤ 20"
    else:
        cd = 1.90
        rango = "L/h > 20"
    
    explicacion = f"Para una relación L/h = {relacion:.2f}, según Rouse corresponde a {rango} → CD = {cd}"
    
    return cd, relacion, explicacion


def calcular_velocidad_paleta(radio: float, rpm: float, factor_velocidad: float = 0.75) -> float:
    """
    Calcula la velocidad relativa de la paleta.
    
    Args:
        radio: Radio de giro en metros
        rpm: Revoluciones por minuto
        factor_velocidad: Factor de corrección (por defecto 0.75)
        
    Returns:
        Velocidad relativa en m/s
    """
    velocidad_angular = 2 * math.pi * radio * (rpm / 60)
    return velocidad_angular * factor_velocidad


def calcular_potencia(cd: float, rho: float, area_efectiva: float, v1: float, v2: float) -> float:
    """
    Calcula la potencia inyectada al agua.
    
    Args:
        cd: Coeficiente de arrastre
        rho: Densidad del agua (kg/m³)
        area_efectiva: Área efectiva de paletas (m²)
        v1: Velocidad relativa radio externo (m/s)
        v2: Velocidad relativa radio interno (m/s)
        
    Returns:
        Potencia en Watts
    """
    return (cd * rho * area_efectiva * (v1**3 + v2**3)) / 2


def calcular_gradiente_velocidad(potencia: float, viscosidad: float, volumen: float) -> float:
    """
    Calcula el gradiente de velocidad según Camp & Stein.
    
    Args:
        potencia: Potencia inyectada (W)
        viscosidad: Viscosidad dinámica (Pa·s)
        volumen: Volumen del tanque (m³)
        
    Returns:
        Gradiente de velocidad (s⁻¹)
    """
    return math.sqrt(potencia / (viscosidad * volumen))


def verificar_parametro(valor: float, rango_min: float, rango_max: float, nombre: str) -> Dict:
    """
    Verifica si un parámetro cumple con el rango normativo.
    
    Args:
        valor: Valor a verificar
        rango_min: Valor mínimo aceptable
        rango_max: Valor máximo aceptable
        nombre: Nombre del parámetro para el mensaje
        
    Returns:
        Diccionario con estado, mensaje y color
    """
    if rango_min <= valor <= rango_max:
        return {
            "estado": "✅ CUMPLE",
            "mensaje": f"{nombre} = {valor:.2f} está dentro del rango [{rango_min} - {rango_max}]",
            "color": "green"
        }
    elif valor < rango_min:
        return {
            "estado": "⚠️ BAJO",
            "mensaje": f"{nombre} = {valor:.2f} es MENOR al mínimo recomendado ({rango_min})",
            "color": "orange"
        }
    else:
        return {
            "estado": "⚠️ ALTO",
            "mensaje": f"{nombre} = {valor:.2f} es MAYOR al máximo recomendado ({rango_max})",
            "color": "red"
        }


# ==========================================================
# FUNCIÓN PRINCIPAL
# ==========================================================

def mostrar_pagina():
    """Muestra la página principal del floculador mecánico de paletas."""
    
    st.title("⚙️ Floculador Mecánico de Paletas")
    st.markdown("""
    Módulo para el cálculo, procedimiento y verificación normativa de floculadores de eje horizontal.
    Basado en los criterios de **Rouse** (coeficiente de arrastre) y **Camp & Stein** (gradiente de velocidad).
    """)
    
    st.markdown("---")
    
    # ==========================================================
    # 1. PARÁMETROS DE ENTRADA
    # ==========================================================
    st.header("📋 1. Parámetros de Entrada")
    st.image("floculacion.jpeg", caption="Esquema del floculador mecánico de paletas", use_column_width=True)
    
    
    with st.expander("📌 Complete los datos del proyecto", expanded=True):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.subheader("🏭 Datos Generales")
            Q_dia = st.number_input(
                "Caudal a tratar (m³/día)", 
                min_value=0.1, 
                value=37850.0,
                help="Caudal medio diario de la planta"
            )
            RPM = st.number_input(
                "Velocidad de rotación (RPM)", 
                min_value=0.1, 
                value=3.0,
                help="Revoluciones por minuto del eje"
            )
            
        with col2:
            st.subheader("📐 Dimensiones del Tanque")
            L = st.number_input("Largo (L) [m]", min_value=0.1, value=18.3)
            B = st.number_input("Ancho (B) [m]", min_value=0.1, value=13.7)
            H = st.number_input("Profundidad (H) [m]", min_value=0.1, value=4.3)
            
        with col3:
            st.subheader("🔧 Configuración de Paletas")
            ejes = st.number_input("Número de ejes", min_value=1, value=4)
            ruedas = st.number_input("Ruedas por eje", min_value=1, value=4)
            paletas = st.number_input("Paletas por rueda", min_value=1, value=4)
            long_paleta = st.number_input("Longitud de paleta (L) [m]", min_value=0.1, value=3.05)
            h_paleta = st.number_input("Ancho de paleta (h) [m]", min_value=0.01, value=0.15)
            R1 = st.number_input("Radio externo (R₁) [m]", min_value=0.1, value=1.8)
            R2 = st.number_input("Radio interno (R₂) [m]", min_value=0.1, value=1.35)

    with st.expander("🌡️ Propiedades del Fluido (20°C por defecto)"):
        col_c1, col_c2 = st.columns(2)
        rho = col_c1.number_input("Densidad del agua (ρ) [kg/m³]", value=1000.0, help="A 20°C = 1000 kg/m³")
        mu = col_c2.number_input("Viscosidad dinámica (μ) [Pa·s]", value=0.00102, format="%.6f", help="A 20°C = 0.00102 Pa·s")
        st.info("💡 **Nota:** El Coeficiente de Arrastre (CD) se calculará automáticamente según la relación L/h de las paletas (criterios de Rouse).")
    
    # ==========================================================
    # 2. BOTÓN DE CÁLCULO
    # ==========================================================
    
    if st.button("🔬 Calcular Floculador", type="primary", use_container_width=True):
        
        # ==========================================================
        # 3. CÁLCULOS PRINCIPALES
        # ==========================================================
        
        # --- Paso 1: Coeficiente de Arrastre ---
        CD, relacion_L_h, explicacion_CD = calcular_coeficiente_arrastre(long_paleta, h_paleta)
        
        # --- Paso 2: Volumen y caudal ---
        V = H * B * L  # Volumen del tanque (m³)
        Q_seg = Q_dia / 86400  # Caudal en m³/s
        Atr = H * B  # Área transversal (m²)
        
        # --- Paso 3: Área de paletas ---
        area_una_paleta = long_paleta * h_paleta
        a_eje = ruedas * paletas * area_una_paleta  # Área por eje (m²)
        ap = (a_eje / Atr) * 100  # Porcentaje de área transversal (%)
        
        # --- Paso 4: Potencia ---
        Ap_total = ejes * a_eje  # Área total de paletas (m²)
        A_radio = Ap_total / 2  # Área efectiva (50% para cada radio)
        
        v1 = calcular_velocidad_paleta(R1, RPM)  # Velocidad relativa radio externo
        v2 = calcular_velocidad_paleta(R2, RPM)  # Velocidad relativa radio interno
        
        P = calcular_potencia(CD, rho, A_radio, v1, v2)
        
        # --- Paso 5: Gradiente y tiempo ---
        G = calcular_gradiente_velocidad(P, mu, V)
        t_seg = V / Q_seg  # Tiempo de retención (s)
        t_min = t_seg / 60  # Tiempo de retención (min)
        Gt = G * t_seg  # Número de Camp
        
        # ==========================================================
        # 4. VERIFICACIONES NORMATIVAS
        # ==========================================================
        
        verif_ap = verificar_parametro(ap, RANGO_AP[0], RANGO_AP[1], "% Área Transversal (ap)")
        verif_v1 = verificar_parametro(v1, 0, VEL_MAX_PALETAS, "Velocidad relativa v₁")
        verif_v2 = verificar_parametro(v2, 0, VEL_MAX_PALETAS, "Velocidad relativa v₂")
        verif_G = verificar_parametro(G, RANGO_G[0], RANGO_G[1], "Gradiente de velocidad (G)")
        
        # ==========================================================
        # 5. DASHBOARD DE RESULTADOS
        # ==========================================================
        
        st.markdown("---")
        st.header("📊 2. Resultados del Diseño")
        
        # Métricas principales
        col_r1, col_r2, col_r3, col_r4 = st.columns(4)
        
        with col_r1:
            st.metric("Volumen del Tanque", f"{V:,.2f} m³")
            st.metric("Caudal", f"{Q_seg:.3f} m³/s")
        
        with col_r2:
            st.metric("Potencia Inyectada", f"{P:.2f} W")
            st.metric("Potencia", f"{P/1000:.3f} kW")
        
        with col_r3:
            st.metric("Gradiente (G)", f"{G:.2f} s⁻¹", 
                     delta="✓" if RANGO_G[0] <= G <= RANGO_G[1] else "✗")
            st.metric("Tiempo (t)", f"{t_min:.2f} min")
        
        with col_r4:
            st.metric("Número de Camp (G·t)", f"{Gt:.0f}")
            st.metric("Coeficiente CD", f"{CD:.2f}")
        
        # ==========================================================
        # 6. PROCEDIMIENTO PASO A PASO
        # ==========================================================
        
        st.markdown("---")
        st.header("📝 3. Procedimiento de Cálculo Paso a Paso")
        st.markdown("*Según el método descrito en el libro 'Purificación del Agua'*")
        
        # Paso 1: Coeficiente de arrastre
        with st.expander("🔬 Paso 1: Cálculo del Coeficiente de Arrastre (CD)", expanded=True):
            st.markdown("**Fórmula:** Según la relación L/h (longitud/ancho de la paleta)")
            st.latex(rf"\frac{{L}}{{h}} = \frac{{{long_paleta:.2f}}}{{{h_paleta:.2f}}} = {relacion_L_h:.2f}")
            st.info(f"📌 **Resultado:** {explicacion_CD}")
        
        # Paso 2: Dimensiones del tanque
        with st.expander("📐 Paso 2: Dimensionamiento del Tanque", expanded=True):
            st.markdown("**Volumen del floculador:**")
            st.latex(rf"V = L \times B \times H = {L:.2f} \times {B:.2f} \times {H:.2f} = {V:.2f} \text{{ m}}^3")
            
            st.markdown("**Área transversal:**")
            st.latex(rf"A_{{tr}} = B \times H = {B:.2f} \times {H:.2f} = {Atr:.2f} \text{{ m}}^2")
            
            st.markdown("**Tiempo de retención hidráulica:**")
            st.latex(rf"t = \frac{{V}}{{Q}} = \frac{{{V:.2f}}}{{{Q_seg:.4f}}} = {t_seg:.1f} \text{{ s}} = {t_min:.1f} \text{{ min}}")
        
        # Paso 3: Área de paletas y porcentaje de obstrucción
        with st.expander("🔄 Paso 3: Área de Paletas y Porcentaje de Obstrucción", expanded=True):
            st.markdown("**Área de una paleta:**")
            st.latex(rf"A_{{paleta}} = L \times h = {long_paleta:.2f} \times {h_paleta:.2f} = {area_una_paleta:.4f} \text{{ m}}^2")
            
            st.markdown("**Área por eje:**")
            st.latex(rf"A_{{eje}} = \text{{Ruedas}} \times \text{{Paletas}} \times A_{{paleta}} = {ruedas} \times {paletas} \times {area_una_paleta:.4f} = {a_eje:.2f} \text{{ m}}^2")
            
            st.markdown("**Porcentaje de área transversal:**")
            st.latex(rf"a_p = \frac{{A_{{eje}}}}{{A_{{tr}}}} \times 100 = \frac{{{a_eje:.2f}}}{{{Atr:.2f}}} \times 100 = {ap:.1f}\%")
        
        # Paso 4: Velocidades relativas
        with st.expander("⚡ Paso 4: Velocidades Relativas de las Paletas", expanded=True):
            st.markdown("**Velocidad angular de las paletas:**")
            st.latex(rf"\omega = 2\pi R \left(\frac{{RPM}}{{60}}\right)")
            
            st.markdown("**Velocidad relativa (se asume que el agua viaja al 25% de la velocidad de las paletas → factor 0.75):**")
            st.latex(rf"v = 0.75 \times \omega")
            
            st.markdown(f"**Radio externo (R₁ = {R1:.2f} m):**")
            st.latex(rf"v_1 = 0.75 \times 2\pi \times {R1:.2f} \times \left(\frac{{{RPM:.2f}}}{{60}}\right) = {v1:.3f} \text{{ m/s}}")
            
            st.markdown(f"**Radio interno (R₂ = {R2:.2f} m):**")
            st.latex(rf"v_2 = 0.75 \times 2\pi \times {R2:.2f} \times \left(\frac{{{RPM:.2f}}}{{60}}\right) = {v2:.3f} \text{{ m/s}}")
        
        # Paso 5: Potencia requerida
        with st.expander("💡 Paso 5: Cálculo de la Potencia Requerida", expanded=True):
            st.markdown("**Área total de paletas:**")
            st.latex(rf"A_T = \text{{Ejes}} \times A_{{eje}} = {ejes} \times {a_eje:.2f} = {Ap_total:.2f} \text{{ m}}^2")
            
            st.markdown("**Área efectiva (50% para cada radio):**")
            st.latex(rf"A_{{parcial}} = \frac{{A_T}}{{2}} = \frac{{{Ap_total:.2f}}}{{2}} = {A_radio:.2f} \text{{ m}}^2")
            
            st.markdown("**Fórmula de potencia (para floculadores de paletas):**")
            st.latex(r"P = \frac{C_D \cdot \rho \cdot A_{parcial} \cdot (v_1^3 + v_2^3)}{2}")
            
            st.markdown("**Sustitución:**")
            st.latex(rf"P = \frac{{{CD:.2f} \times {rho:.1f} \times {A_radio:.2f} \times ({v1:.3f}^3 + {v2:.3f}^3)}}{{2}} = {P:.2f} \text{{ W}}")
        
        # Paso 6: Gradiente de velocidad
        with st.expander("🌊 Paso 6: Gradiente de Velocidad (Ecuación de Camp & Stein)", expanded=True):
            st.markdown("**Fórmula de Camp & Stein:**")
            st.latex(r"G = \sqrt{\frac{P}{\mu \cdot V}}")
            
            st.markdown("**Sustitución:**")
            st.latex(rf"G = \sqrt{{\frac{{{P:.2f}}}{{{mu:.6f} \times {V:.2f}}}}} = {G:.2f} \text{{ s}}^{{-1}}")
            
            st.markdown("**Número de Camp (G·t):**")
            st.latex(rf"G \cdot t = {G:.2f} \times {t_seg:.1f} = {Gt:.0f}")
        
        # ==========================================================
        # 7. VERIFICACIÓN NORMATIVA
        # ==========================================================
        
        st.markdown("---")
        st.header("✅ 4. Verificación Normativa")
        st.markdown("*Comparación con estándares de diseño para floculadores mecánicos*")
        
        # Tabla de verificación
        col_v1, col_v2, col_v3, col_v4 = st.columns(4)
        
        with col_v1:
            if verif_ap["estado"] == "✅ CUMPLE":
                st.success(f"**{verif_ap['estado']}**\n\n{verif_ap['mensaje']}")
            else:
                st.warning(f"**{verif_ap['estado']}**\n\n{verif_ap['mensaje']}")
        
        with col_v2:
            if verif_v1["estado"] == "✅ CUMPLE":
                st.success(f"**{verif_v1['estado']}**\n\n{verif_v1['mensaje']}")
            else:
                st.warning(f"**{verif_v1['estado']}**\n\n{verif_v1['mensaje']}")
        
        with col_v3:
            if verif_v2["estado"] == "✅ CUMPLE":
                st.success(f"**{verif_v2['estado']}**\n\n{verif_v2['mensaje']}")
            else:
                st.warning(f"**{verif_v2['estado']}**\n\n{verif_v2['mensaje']}")
        
        with col_v4:
            if verif_G["estado"] == "✅ CUMPLE":
                st.success(f"**{verif_G['estado']}**\n\n{verif_G['mensaje']}")
            else:
                st.warning(f"**{verif_G['estado']}**\n\n{verif_G['mensaje']}")
        
        # Resumen de verificación
        st.markdown("---")
        st.markdown("### 📋 Resumen de Cumplimiento Normativo")
        
        cumplimientos = [verif_ap, verif_v1, verif_v2, verif_G]
        total_cumplen = sum(1 for v in cumplimientos if v["estado"] == "✅ CUMPLE")
        
        if total_cumplen == 4:
            st.balloons()
            st.success(f"🎉 **¡DISEÑO EXCELENTE!** Todos los parámetros cumplen con las recomendaciones normativas. ({total_cumplen}/4)")
        elif total_cumplen >= 2:
            st.warning(f"⚠️ **DISEÑO ACEPTABLE** {total_cumplen}/4 parámetros cumplen. Revise las advertencias.")
        else:
            st.error(f"❌ **DISEÑO NO RECOMENDADO** Solo {total_cumplen}/4 parámetros cumplen. Ajuste las dimensiones o velocidades.")
        
        # ==========================================================
        # 8. RECOMENDACIONES DE OPTIMIZACIÓN
        # ==========================================================
        
        if total_cumplen < 4:
            st.markdown("---")
            st.markdown("### 💡 Recomendaciones de Optimización")
            
            recomendaciones = []
            
            if verif_ap["estado"] != "✅ CUMPLE":
                if ap < RANGO_AP[0]:
                    recomendaciones.append(f"- Aumente el área de paletas (actual {ap:.1f}% < mínimo {RANGO_AP[0]}%). Considere agregar más ruedas o aumentar dimensiones.")
                else:
                    recomendaciones.append(f"- Reduzca el área de paletas (actual {ap:.1f}% > máximo {RANGO_AP[1]}%). Disminuya el número de ruedas o paletas.")
            
            if verif_v1["estado"] != "✅ CUMPLE" and v1 > VEL_MAX_PALETAS:
                recomendaciones.append(f"- Reduzca la velocidad de rotación (RPM) para disminuir v₁ (actual {v1:.2f} m/s > {VEL_MAX_PALETAS} m/s).")
            
            if verif_v2["estado"] != "✅ CUMPLE" and v2 > VEL_MAX_PALETAS:
                recomendaciones.append(f"- Reduzca la velocidad de rotación (RPM) para disminuir v₂ (actual {v2:.2f} m/s > {VEL_MAX_PALETAS} m/s).")
            
            if verif_G["estado"] != "✅ CUMPLE":
                if G < RANGO_G[0]:
                    recomendaciones.append(f"- Aumente la potencia (actual G = {G:.1f} s⁻¹ < mínimo {RANGO_G[0]} s⁻¹). Incremente RPM o área de paletas.")
                else:
                    recomendaciones.append(f"- Reduzca la potencia (actual G = {G:.1f} s⁻¹ > máximo {RANGO_G[1]} s⁻¹). Disminuya RPM o área de paletas.")
            
            for rec in recomendaciones:
                st.info(rec)
        
        # ==========================================================
        # 9. TABLA DE RESÚMEN
        # ==========================================================
        
        st.markdown("---")
        st.markdown("### 📊 Tabla Resumen de Parámetros de Diseño")
        
        resumen_data = {
            "Parámetro": [
                "Volumen del tanque (V)",
                "Caudal (Q)", 
                "Tiempo de retención (t)",
                "Área transversal (Aₜᵣ)",
                "% Área transversal (aₚ)",
                "Coeficiente de arrastre (CD)",
                "Velocidad relativa v₁",
                "Velocidad relativa v₂",
                "Potencia inyectada (P)",
                "Gradiente de velocidad (G)",
                "Número de Camp (G·t)"
            ],
            "Valor": [
                f"{V:.2f} m³",
                f"{Q_seg:.3f} m³/s",
                f"{t_min:.1f} min ({t_seg:.0f} s)",
                f"{Atr:.2f} m²",
                f"{ap:.1f} %",
                f"{CD:.2f}",
                f"{v1:.3f} m/s",
                f"{v2:.3f} m/s",
                f"{P:.2f} W ({P/1000:.3f} kW)",
                f"{G:.2f} s⁻¹",
                f"{Gt:.0f}"
            ],
            "Norma": [
                "Según dimensiones",
                "Dato de entrada",
                "> 20 min (recomendado)",
                "-",
                "10 - 25 %",
                "Según Rouse",
                "≤ 0.6 m/s",
                "≤ 0.6 m/s",
                "-",
                "20 - 50 s⁻¹",
                "10⁴ - 10⁵"
            ],
            "Cumple": [
                "✓",
                "✓",
                "✓" if t_min >= 20 else "⚠️",
                "-",
                verif_ap["estado"],
                "✓",
                verif_v1["estado"],
                verif_v2["estado"],
                "-",
                verif_G["estado"],
                "✓" if 10000 <= Gt <= 100000 else "⚠️"
            ]
        }
        
        st.table(resumen_data)


# ==========================================================
# EJECUCIÓN DIRECTA (para pruebas)
# ==========================================================

if __name__ == "__main__":
    mostrar_pagina()