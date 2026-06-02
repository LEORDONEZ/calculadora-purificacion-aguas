"""
floculador_mecanico_paletas.py
Módulo para el diseño de floculadores mecánicos de paletas de eje horizontal.
Incluye procedimiento completo paso a paso, verificación normativa y validación de resultados.
"""

import streamlit as st
import math
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from typing import Tuple, Dict

# ==========================================================
# CONSTANTES Y PARÁMETROS POR DEFECTO
# ==========================================================

# Rango óptimo para gradiente de velocidad en floculación (s⁻¹)
RANGO_G = (20, 50)

# Rango óptimo para porcentaje de área transversal (según AWWA)
RANGO_AP = (10, 25)

# Velocidad máxima recomendada para paletas (m/s)
VEL_MAX_PALETAS = 0.6

# Factor de velocidad (el agua viaja al 25% de la velocidad de las paletas → factor 0.75)
FACTOR_VELOCIDAD = 0.75


# ==========================================================
# FUNCIONES AUXILIARES
# ==========================================================

def calcular_coeficiente_arrastre(longitud_paleta: float, ancho_paleta: float) -> Tuple[float, float, str]:
    """
    Calcula el coeficiente de arrastre (CD) según la relación L/h.
    
    Tabla según Rouse:
    - L/h ≤ 1    → CD = 1.16
    - 1 < L/h ≤ 5 → CD = 1.20
    - 5 < L/h ≤ 20 → CD = 1.50
    - L/h > 20    → CD = 1.90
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


def calcular_velocidad_relativa(radio: float, rpm: float, factor: float = FACTOR_VELOCIDAD) -> float:
    """
    Calcula la velocidad relativa de la paleta.
    v = factor * (2πR * N/60)
    """
    velocidad_angular = 2 * math.pi * radio * (rpm / 60)
    return velocidad_angular * factor


def calcular_potencia(cd: float, rho: float, area_efectiva: float, v1: float, v2: float) -> float:
    """
    Calcula la potencia inyectada al agua.
    P = (CD * ρ * A_efectiva * (v1³ + v2³)) / 2
    """
    return (cd * rho * area_efectiva * (v1**3 + v2**3)) / 2


def calcular_gradiente_velocidad(potencia: float, viscosidad: float, volumen: float) -> float:
    """
    Calcula el gradiente de velocidad según Camp & Stein.
    G = √(P / (μ · V))
    """
    return math.sqrt(potencia / (viscosidad * volumen))


def verificar_parametro(valor: float, rango_min: float, rango_max: float, nombre: str) -> Dict:
    """
    Verifica si un parámetro cumple con el rango normativo.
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


def dibujar_plano_floculador(B: float, L: float, H: float, ejes: int, R1: float, R2: float, long_paleta: float, h_paleta: float):
    """
    Dibuja un plano esquemático del floculador de paletas.
    """
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle('📐 Plano Esquemático del Floculador de Paletas', fontsize=14, fontweight='bold')
    
    # Plano 1: Vista en planta (superior)
    ax1.set_title('Vista en Planta (Superior)')
    rect = patches.Rectangle((0, 0), L, B, linewidth=2, edgecolor='black', facecolor='lightblue', alpha=0.5)
    ax1.add_patch(rect)
    
    # Posición de los ejes
    espaciado_ejes = L / (ejes + 1)
    for i in range(ejes):
        x_eje = (i + 1) * espaciado_ejes
        ax1.plot(x_eje, B/2, 'ro', markersize=8, label='Eje' if i == 0 else "")
        circulo = patches.Circle((x_eje, B/2), R1, fill=False, edgecolor='red', linestyle='--', linewidth=1)
        ax1.add_patch(circulo)
    
    ax1.set_xlim(-L*0.1, L*1.1)
    ax1.set_ylim(-B*0.1, B*1.1)
    ax1.set_xlabel('Largo (m)')
    ax1.set_ylabel('Ancho (m)')
    ax1.grid(True, alpha=0.3)
    ax1.set_aspect('equal')
    
    # Plano 2: Vista de perfil (lateral)
    ax2.set_title('Vista de Perfil (Lateral - Dirección del flujo)')
    rect_perfil = patches.Rectangle((0, 0), L, H, linewidth=2, edgecolor='black', facecolor='lightblue', alpha=0.5)
    ax2.add_patch(rect_perfil)
    
    for i in range(ejes):
        x_eje = (i + 1) * espaciado_ejes
        y_eje = 2.1
        ax2.plot(x_eje, y_eje, 'ro', markersize=8)
        y_superior = y_eje + R1
        y_inferior = y_eje - R2
        ax2.plot([x_eje, x_eje], [y_inferior, y_superior], 'b-', linewidth=2)
        paleta_sup = patches.Rectangle((x_eje - long_paleta/2, y_superior - h_paleta/2), 
                                        long_paleta, h_paleta, facecolor='gray', edgecolor='black', alpha=0.7)
        paleta_inf = patches.Rectangle((x_eje - long_paleta/2, y_inferior - h_paleta/2), 
                                        long_paleta, h_paleta, facecolor='gray', edgecolor='black', alpha=0.7)
        ax2.add_patch(paleta_sup)
        ax2.add_patch(paleta_inf)
    
    ax2.set_xlim(-L*0.1, L*1.1)
    ax2.set_ylim(-H*0.1, H*1.1)
    ax2.set_xlabel('Largo (m) - Dirección del flujo')
    ax2.set_ylabel('Altura (m)')
    ax2.grid(True, alpha=0.3)
    
    # Plano 3: Vista frontal (sección transversal)
    ax3.set_title('Vista Frontal (Sección Transversal)')
    rect_frontal = patches.Rectangle((0, 0), B, H, linewidth=2, edgecolor='black', facecolor='lightblue', alpha=0.5)
    ax3.add_patch(rect_frontal)
    
    espaciado_ejes_frontal = B / (ejes + 1)
    for i in range(ejes):
        y_eje_frontal = (i + 1) * espaciado_ejes_frontal
        x_eje_frontal = 2.1
        ax3.plot(y_eje_frontal, x_eje_frontal, 'ro', markersize=8)
        circulo_frontal = patches.Circle((y_eje_frontal, x_eje_frontal), R1, fill=False, edgecolor='red', linestyle='--')
        ax3.add_patch(circulo_frontal)
    
    ax3.set_xlim(-B*0.1, B*1.1)
    ax3.set_ylim(-H*0.1, H*1.1)
    ax3.set_xlabel('Ancho (m)')
    ax3.set_ylabel('Altura (m)')
    ax3.grid(True, alpha=0.3)
    ax3.set_aspect('equal')
    
    # Plano 4: Detalle de la rueda de paletas
    ax4.set_title('Detalle: Rueda de Paletas')
    ax4.plot(0, 0, 'ko', markersize=10, label='Eje de rotación')
    
    circulo_ext = patches.Circle((0, 0), R1, fill=False, edgecolor='red', linestyle='-', linewidth=2, label=f'Radio externo (R₁ = {R1}m)')
    circulo_int = patches.Circle((0, 0), R2, fill=False, edgecolor='blue', linestyle='--', linewidth=2, label=f'Radio interno (R₂ = {R2}m)')
    ax4.add_patch(circulo_ext)
    ax4.add_patch(circulo_int)
    
    angulos = [45, 135, 225, 315]
    for angulo in angulos:
        rad = math.radians(angulo)
        x_ext = R1 * math.cos(rad)
        y_ext = R1 * math.sin(rad)
        x_int = R2 * math.cos(rad)
        y_int = R2 * math.sin(rad)
        ax4.plot([x_int, x_ext], [y_int, y_ext], 'gray', linewidth=3)
        ancho_paleta_plot = long_paleta / 2
        alto_paleta_plot = h_paleta
        paleta = patches.Rectangle((x_ext - ancho_paleta_plot/2, y_ext - alto_paleta_plot/2), 
                                    ancho_paleta_plot, alto_paleta_plot, 
                                    facecolor='darkgray', edgecolor='black', alpha=0.8)
        ax4.add_patch(paleta)
    
    ax4.set_xlim(-R1*1.5, R1*1.5)
    ax4.set_ylim(-R1*1.5, R1*1.5)
    ax4.set_xlabel('X (m)')
    ax4.set_ylabel('Y (m)')
    ax4.grid(True, alpha=0.3)
    ax4.legend(loc='upper right', fontsize=8)
    ax4.set_aspect('equal')
    
    plt.tight_layout()
    return fig


# ==========================================================
# FUNCIÓN PRINCIPAL
# ==========================================================

def mostrar_pagina():
    """Muestra la página principal del floculador mecánico de paletas."""
    
    st.title("⚙️ Floculador Mecánico de Paletas")
    st.markdown("""
    Módulo para el cálculo, procedimiento y verificación normativa de floculadores de eje horizontal.
    Basado en los criterios de **Camp & Stein** (gradiente de velocidad).
    """)
    
    st.markdown("---")
    
    # ==========================================================
    # 1. PARÁMETROS DE ENTRADA
    # ==========================================================
    st.header("📋 1. Parámetros de Entrada")
    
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
            L = st.number_input("Largo (L) [m] (dirección del flujo)", min_value=0.1, value=18.3)
            B = st.number_input("Ancho (B) [m]", min_value=0.1, value=13.7)
            H = st.number_input("Profundidad (H) [m]", min_value=0.1, value=4.3)
            
        with col3:
            st.subheader("🔧 Configuración de Paletas")
            ejes = st.number_input("Número de ejes", min_value=1, value=4)
            ruedas = st.number_input("Ruedas por eje", min_value=1, value=4)
            paletas = st.number_input("Paletas por rueda", min_value=1, value=4)
            long_paleta = st.number_input("Longitud de paleta (L_p) [m]", min_value=0.1, value=3.05)
            h_paleta = st.number_input("Ancho de paleta (h_p) [m]", min_value=0.01, value=0.15)
            R1 = st.number_input("Radio externo (R₁) [m]", min_value=0.1, value=1.8)
            R2 = st.number_input("Radio interno (R₂) [m]", min_value=0.1, value=1.35)
            altura_eje = st.number_input("Altura del eje sobre el piso [m]", min_value=0.1, value=2.1)

    with st.expander("🌡️ Propiedades del Fluido (20°C por defecto)"):
        col_c1, col_c2 = st.columns(2)
        rho = col_c1.number_input("Densidad del agua (ρ) [kg/m³]", value=1000.0, help="A 20°C = 1000 kg/m³")
        mu = col_c2.number_input("Viscosidad dinámica (μ) [Pa·s]", value=0.00102, format="%.6f", help="A 20°C = 0.00102 Pa·s")
    
    # ==========================================================
    # 2. BOTÓN DE CÁLCULO
    # ==========================================================
    
    if st.button("🔬 Calcular Floculador", type="primary", use_container_width=True):
        
        # ==========================================================
        # 3. CÁLCULOS PRINCIPALES
        # ==========================================================
        
        # Calcular CD automáticamente según L/h
        CD, relacion_L_h, explicacion_CD = calcular_coeficiente_arrastre(long_paleta, h_paleta)
        
        A_transversal = B * H
        area_una_paleta = long_paleta * h_paleta
        area_por_rueda = paletas * area_una_paleta
        area_por_eje = ruedas * area_por_rueda
        area_total_paletas = ejes * area_por_eje
        ap_porcentaje = (area_por_eje / A_transversal) * 100
        
        v1 = calcular_velocidad_relativa(R1, RPM)
        v2 = calcular_velocidad_relativa(R2, RPM)
        
        area_efectiva = area_total_paletas / 2
        P = calcular_potencia(CD, rho, area_efectiva, v1, v2)
        
        V = H * B * L
        Q_seg = Q_dia / 86400
        t_seg = V / Q_seg
        t_min = t_seg / 60
        G = calcular_gradiente_velocidad(P, mu, V)
        Gt = G * t_seg
        
        # Verificaciones
        verif_ap = verificar_parametro(ap_porcentaje, RANGO_AP[0], RANGO_AP[1], "% Área Transversal (ap)")
        verif_v1 = verificar_parametro(v1, 0, VEL_MAX_PALETAS, "Velocidad relativa v₁")
        verif_v2 = verificar_parametro(v2, 0, VEL_MAX_PALETAS, "Velocidad relativa v₂")
        verif_G = verificar_parametro(G, RANGO_G[0], RANGO_G[1], "Gradiente de velocidad (G)")
        
        # Resultados
        st.markdown("---")
        st.header("📊 2. Resultados del Diseño")
        
        col_r1, col_r2, col_r3, col_r4 = st.columns(4)
        
        with col_r1:
            st.metric("Volumen del Tanque", f"{V:,.2f} m³")
            st.metric("Caudal", f"{Q_seg:.3f} m³/s")
            st.metric("Área Transversal", f"{A_transversal:.2f} m²")
        
        with col_r2:
            st.metric("Área por Eje", f"{area_por_eje:.2f} m²")
            st.metric("Área Total Paletas", f"{area_total_paletas:.2f} m²")
            st.metric("ap (%)", f"{ap_porcentaje:.2f} %")
        
        with col_r3:
            st.metric("Coeficiente CD", f"{CD:.2f}")
            st.metric("Relación L/h", f"{relacion_L_h:.2f}")
            st.metric("Potencia", f"{P:.2f} W ({P/1000:.3f} kW)")
        
        with col_r4:
            st.metric("Velocidad v₁", f"{v1:.3f} m/s ({v1*100:.1f} cm/s)")
            st.metric("Velocidad v₂", f"{v2:.3f} m/s ({v2*100:.1f} cm/s)")
            st.metric("Gradiente (G)", f"{G:.2f} s⁻¹")
        
        # Procedimiento paso a paso
        st.markdown("---")
        st.header("📝 3. Procedimiento de Cálculo Paso a Paso")
        
        with st.expander("📐 Paso 1: Área transversal", expanded=True):
            st.latex(rf"A_{{tr}} = B \times H = {B:.2f} \times {H:.2f} = {A_transversal:.2f} \text{{ m}}^2")
        
        with st.expander("🔄 Paso 2: Coeficiente de arrastre CD", expanded=True):
            st.markdown("**Según la relación L/h (Rouse):**")
            st.latex(rf"\frac{{L}}{{h}} = \frac{{{long_paleta:.2f}}}{{{h_paleta:.2f}}} = {relacion_L_h:.2f}")
            st.info(f"📌 **Resultado:** {explicacion_CD}")
        
        with st.expander("🔄 Paso 3: Área de paletas", expanded=True):
            st.latex(rf"A_{{paleta}} = {long_paleta:.2f} \times {h_paleta:.2f} = {area_una_paleta:.4f} \text{{ m}}^2")
            st.latex(rf"A_{{rueda}} = {paletas} \times {area_una_paleta:.4f} = {area_por_rueda:.2f} \text{{ m}}^2")
            st.latex(rf"A_{{eje}} = {ruedas} \times {area_por_rueda:.2f} = {area_por_eje:.2f} \text{{ m}}^2")
        
        with st.expander("📊 Paso 4: Porcentaje de área transversal", expanded=True):
            st.markdown("**El área que obstruye el flujo es el área de UN SOLO EJE**")
            st.latex(rf"a_p = \frac{{{area_por_eje:.2f}}}{{{A_transversal:.2f}}} \times 100 = {ap_porcentaje:.2f}\%")
        
        with st.expander("⚡ Paso 5: Velocidades relativas", expanded=True):
            st.latex(rf"v_1 = 0.75 \times 2\pi \times {R1:.2f} \times \frac{{{RPM:.2f}}}{{60}} = {v1:.3f} \text{{ m/s}}")
            st.latex(rf"v_2 = 0.75 \times 2\pi \times {R2:.2f} \times \frac{{{RPM:.2f}}}{{60}} = {v2:.3f} \text{{ m/s}}")
        
        with st.expander("💡 Paso 6: Potencia requerida", expanded=True):
            st.latex(rf"A_{{efectiva}} = \frac{{{area_total_paletas:.2f}}}{{2}} = {area_efectiva:.2f} \text{{ m}}^2")
            st.latex(rf"P = \frac{{{CD:.2f} \times {rho:.0f} \times {area_efectiva:.2f} \times ({v1:.3f}^3 + {v2:.3f}^3)}}{{2}} = {P:.2f} \text{{ W}}")
        
        with st.expander("🌊 Paso 7: Gradiente de velocidad", expanded=True):
            st.latex(rf"V = {L:.2f} \times {B:.2f} \times {H:.2f} = {V:.2f} \text{{ m}}^3")
            st.latex(rf"G = \sqrt{{\frac{{{P:.2f}}}{{{mu:.6f} \times {V:.2f}}}}} = {G:.2f} \text{{ s}}^{{-1}}")
        
        with st.expander("⏱️ Paso 8: Tiempo y G·t", expanded=True):
            st.latex(rf"t = \frac{{{V:.2f}}}{{{Q_seg:.4f}}} = {t_seg:.1f} \text{{ s}} = {t_min:.1f} \text{{ min}}")
            st.latex(rf"G \cdot t = {G:.2f} \times {t_seg:.1f} = {Gt:.0f}")
        
        # Verificación normativa
        st.markdown("---")
        st.header("✅ 4. Verificación Normativa")
        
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
        
        # Plano
        st.markdown("---")
        st.header("📐 5. Plano Esquemático del Floculador")
        
        fig = dibujar_plano_floculador(B, L, H, ejes, R1, R2, long_paleta, h_paleta)
        st.pyplot(fig)
        
        # Tabla resumen
        st.markdown("---")
        st.markdown("### 📊 Tabla Resumen de Parámetros de Diseño")
        
        resumen_data = {
            "Parámetro": [
                "Caudal (Q)",
                "Volumen del tanque (V)",
                "Tiempo de retención (t)",
                "Área transversal (Aₜᵣ)",
                "Relación L/h",
                "Coeficiente CD",
                "Área por eje (A_eje)",
                "ap (%)",
                "Velocidad v₁",
                "Velocidad v₂",
                "Potencia (P)",
                "Gradiente (G)",
                "Número de Camp (G·t)"
            ],
            "Valor": [
                f"{Q_dia:,.0f} m³/día",
                f"{V:.2f} m³",
                f"{t_min:.1f} min",
                f"{A_transversal:.2f} m²",
                f"{relacion_L_h:.2f}",
                f"{CD:.2f}",
                f"{area_por_eje:.2f} m²",
                f"{ap_porcentaje:.2f} %",
                f"{v1:.3f} m/s",
                f"{v2:.3f} m/s",
                f"{P:.2f} W",
                f"{G:.2f} s⁻¹",
                f"{Gt:.0f}"
            ]
        }
        
        st.dataframe(resumen_data, use_container_width=True, hide_index=True)
        
        # Solución completa
        st.markdown("---")
        st.markdown("### 📋 SOLUCIÓN COMPLETA")
        
        st.markdown(f"""
        **1. Relación L/h y coeficiente de arrastre:**
        - L/h = {long_paleta:.2f} / {h_paleta:.2f} = **{relacion_L_h:.2f}**
        - CD = **{CD:.2f}** (según tabla de Rouse)
        
        **2. Área transversal:** A = {B:.1f} × {H:.1f} = **{A_transversal:.2f} m²**
        
        **3. Área de paletas por eje:** A_eje = {ruedas} × {paletas} × ({long_paleta:.2f} × {h_paleta:.2f}) = **{area_por_eje:.2f} m²**
        
        **4. Porcentaje de área transversal:** aₚ = ({area_por_eje:.2f} / {A_transversal:.2f}) × 100 = **{ap_porcentaje:.2f}%**
        
        **5. Velocidades diferenciales:**
        - v₁ = **{v1:.3f} m/s = {v1*100:.1f} cm/s**
        - v₂ = **{v2:.3f} m/s = {v2*100:.1f} cm/s**
        
        **6. Potencia requerida:** P = **{P:.2f} W = {P/1000:.3f} kW**
        
        **7. Gradiente de velocidad:** G = **{G:.2f} s⁻¹**
        
        **8. Número de Camp:** G·t = **{Gt:.0f}**
        """)
        
        # Balloons
        cumplimientos = [verif_ap, verif_v1, verif_v2, verif_G]
        total_cumplen = sum(1 for v in cumplimientos if v["estado"] == "✅ CUMPLE")
        
        if total_cumplen >= 3:
            st.balloons()
            st.success(f"🎉 **¡DISEÑO EXCELENTE!** {total_cumplen}/4 parámetros cumplen las recomendaciones.")


# ==========================================================
# EJECUCIÓN DIRECTA (para pruebas)
# ==========================================================

if __name__ == "__main__":
    mostrar_pagina()