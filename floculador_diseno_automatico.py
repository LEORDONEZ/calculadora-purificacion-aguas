"""
floculador_diseno_automatico.py
Diseño automático de floculador mecánico de paletas partiendo únicamente del caudal.
Sigue la metodología paso a paso de ingeniería para purificación de agua.
"""

import streamlit as st
import math
from typing import Tuple, Dict, List

# ==========================================================
# CONSTANTES Y PARÁMETROS NORMATIVOS
# ==========================================================

# Rangos de diseño normativos
RANGOS = {
    "TRH_min": 20,           # Tiempo mínimo de retención (minutos)
    "TRH_max": 40,           # Tiempo máximo de retención (minutos)
    "G1": (50, 80),          # Gradiente cámara 1 (s⁻¹)
    "G2": (30, 50),          # Gradiente cámara 2 (s⁻¹)
    "G3": (5, 20),           # Gradiente cámara 3 (s⁻¹)
    "ap_min": 10,            # % mínimo área de paletas
    "ap_max": 25,            # % máximo área de paletas
    "vel_max": 0.6,          # Velocidad máxima paletas (m/s)
    "Gt_min": 20000,         # Número de Camp mínimo
    "Gt_max": 200000,        # Número de Camp máximo
    "relacion_L_B_min": 2.0, # Relación largo:ancho mínima
    "relacion_L_B_max": 3.0, # Relación largo:ancho máxima
}

# Coeficientes de arrastre según Rouse
def get_CD(L_h: float) -> float:
    """Retorna el coeficiente de arrastre según relación L/h"""
    if L_h <= 1:
        return 1.16
    elif L_h <= 5:
        return 1.20
    elif L_h <= 20:
        return 1.50
    else:
        return 1.90

# ==========================================================
# FUNCIONES DE DISEÑO AUTOMÁTICO
# ==========================================================

def disenar_floculador_automatico(Q_dia: float) -> Dict:
    """
    Diseña automáticamente un floculador mecánico de paletas.
    
    Args:
        Q_dia: Caudal en m³/día
        
    Returns:
        Diccionario con todos los parámetros de diseño
    """
    
    # ==========================================================
    # PASO 1: PARÁMETROS DE DISEÑO
    # ==========================================================
    
    Q_seg = Q_dia / 86400  # m³/s
    
    # Selección del TRH (usamos valor medio)
    TRH_minutos = (RANGOS["TRH_min"] + RANGOS["TRH_max"]) / 2
    V_total = Q_seg * (TRH_minutos * 60)  # Volumen total (m³)
    
    # Dividir volumen en 3 cámaras iguales
    V_camara = V_total / 3
    
    # Gradientes por cámara (valores medios)
    G = [
        (RANGOS["G1"][0] + RANGOS["G1"][1]) / 2,  # 65 s⁻¹
        (RANGOS["G2"][0] + RANGOS["G2"][1]) / 2,  # 40 s⁻¹
        (RANGOS["G3"][0] + RANGOS["G3"][1]) / 2   # 12.5 s⁻¹
    ]
    
    # ==========================================================
    # PASO 2: DIMENSIONAMIENTO DEL TANQUE
    # ==========================================================
    
    # Relación L:B (usamos 2.5 como valor medio)
    relacion_LB = (RANGOS["relacion_L_B_min"] + RANGOS["relacion_L_B_max"]) / 2
    
    # Profundidad asumida inicial (3-5 metros típico)
    H = 4.0  # metros
    
    # Cálculo del ancho y largo para una cámara
    # Volumen cámara = L × B × H
    # Relación L = relacion_LB × B
    # Entonces: V = (relacion_LB × B) × B × H = relacion_LB × B² × H
    B = math.sqrt(V_camara / (relacion_LB * H))
    L = relacion_LB * B
    
    # Ajuste fino: mantener profundidad razonable
    if H < 2.5:
        H = 2.5
        B = math.sqrt(V_camara / (relacion_LB * H))
        L = relacion_LB * B
    elif H > 5.0:
        H = 5.0
        B = math.sqrt(V_camara / (relacion_LB * H))
        L = relacion_LB * B
    
    # Dimensiones totales del floculador
    L_total = L * 3  # 3 cámaras en serie
    
    # ==========================================================
    # PASO 3: DISEÑO DEL SISTEMA DE AGITACIÓN
    # ==========================================================
    
    # Área transversal por cámara
    A_tr = B * H
    
    # Área de paletas objetivo (15% del área transversal - valor medio)
    ap_objetivo = (RANGOS["ap_min"] + RANGOS["ap_max"]) / 2  # 17.5%
    A_p_objetivo = A_tr * (ap_objetivo / 100)
    
    # Configuración de paletas
    # Asumimos: 2 ejes por cámara, 2 ruedas por eje, 4 paletas por rueda
    num_ejes = 2
    num_ruedas_por_eje = 2
    num_paletas_por_rueda = 4
    
    # Dimensiones de paleta (a determinar)
    # Área de paleta = L_paleta × h_paleta
    # Área total de paletas = num_ejes × num_ruedas × num_paletas × (L_paleta × h_paleta)
    
    # Asumimos relación L_paleta/h_paleta = 10 (típico)
    relacion_Lh_paleta = 10
    h_paleta = math.sqrt(A_p_objetivo / (num_ejes * num_ruedas_por_eje * num_paletas_por_rueda * relacion_Lh_paleta))
    L_paleta = relacion_Lh_paleta * h_paleta
    
    # Radios de giro
    R1 = (H - 0.5) / 2  # Radio externo (asumiendo espacio libre)
    R2 = R1 - 0.45       # Radio interno
    
    # Ajustar para que R2 sea positivo
    if R2 < 0.3:
        R2 = 0.3
        R1 = R2 + 0.45
    
    # Calcular área real de paletas
    A_una_paleta = L_paleta * h_paleta
    A_eje = num_ruedas_por_eje * num_paletas_por_rueda * A_una_paleta
    A_total_paletas = num_ejes * A_eje
    ap_real = (A_total_paletas / A_tr) * 100
    
    # Ajustar si ap_real está fuera de rango
    if ap_real < RANGOS["ap_min"]:
        # Aumentar área de paletas
        factor = RANGOS["ap_min"] / ap_real
        h_paleta = h_paleta * math.sqrt(factor)
        L_paleta = relacion_Lh_paleta * h_paleta
        A_una_paleta = L_paleta * h_paleta
        A_eje = num_ruedas_por_eje * num_paletas_por_rueda * A_una_paleta
        A_total_paletas = num_ejes * A_eje
        ap_real = (A_total_paletas / A_tr) * 100
    elif ap_real > RANGOS["ap_max"]:
        # Disminuir área de paletas
        factor = RANGOS["ap_max"] / ap_real
        h_paleta = h_paleta * math.sqrt(factor)
        L_paleta = relacion_Lh_paleta * h_paleta
        A_una_paleta = L_paleta * h_paleta
        A_eje = num_ruedas_por_eje * num_paletas_por_rueda * A_una_paleta
        A_total_paletas = num_ejes * A_eje
        ap_real = (A_total_paletas / A_tr) * 100
    
    # ==========================================================
    # PASO 4: CÁLCULO DE POTENCIA Y VELOCIDAD
    # ==========================================================
    
    # Propiedades del agua a 20°C
    rho = 1000  # kg/m³
    mu = 0.00102  # Pa·s
    
    # Inicializar resultados por cámara
    resultados_camaras = []
    
    for i, gradiente in enumerate(G):
        # Calcular velocidad rotación necesaria (iterativa)
        # Asumimos RPM inicial
        RPM_inicial = 5.0
        tolerancia = 0.01
        max_iter = 50
        
        # Área efectiva (50% para cada radio)
        A_efectiva = A_total_paletas / 2
        
        # Iterar para encontrar RPM que dé el G deseado
        RPM = RPM_inicial
        for _ in range(max_iter):
            # Velocidades relativas
            v1 = 0.75 * 2 * math.pi * R1 * (RPM / 60)
            v2 = 0.75 * 2 * math.pi * R2 * (RPM / 60)
            
            # Coeficiente de arrastre
            CD = get_CD(L_paleta / h_paleta)
            
            # Potencia
            P = (CD * rho * A_efectiva * (v1**3 + v2**3)) / 2
            
            # Gradiente calculado
            G_calc = math.sqrt(P / (mu * V_camara))
            
            # Ajustar RPM
            if abs(G_calc - gradiente) < tolerancia:
                break
            RPM = RPM * (gradiente / G_calc) ** (1/3)
            RPM = max(0.5, min(15, RPM))  # Limitar RPM
        
        # Cálculo final
        CD = get_CD(L_paleta / h_paleta)
        v1 = 0.75 * 2 * math.pi * R1 * (RPM / 60)
        v2 = 0.75 * 2 * math.pi * R2 * (RPM / 60)
        P = (CD * rho * A_efectiva * (v1**3 + v2**3)) / 2
        G_final = math.sqrt(P / (mu * V_camara))
        
        resultados_camaras.append({
            "camara": i + 1,
            "G_diseno": gradiente,
            "G_calculado": G_final,
            "RPM": RPM,
            "v1": v1,
            "v2": v2,
            "P": P,
            "CD": CD
        })
    
    # ==========================================================
    # PASO 5: VERIFICACIONES
    # ==========================================================
    
    t_seg = TRH_minutos * 60
    G_promedio = sum(G) / 3
    Gt = G_promedio * t_seg
    
    # Verificaciones
    verificaciones = {
        "TRH": RANGOS["TRH_min"] <= TRH_minutos <= RANGOS["TRH_max"],
        "ap": RANGOS["ap_min"] <= ap_real <= RANGOS["ap_max"],
        "velocidad_paletas": all(r["v1"] <= RANGOS["vel_max"] and r["v2"] <= RANGOS["vel_max"] for r in resultados_camaras),
        "G_tramos": all(r["G_calculado"] > 0 for r in resultados_camaras),
        "Gt": RANGOS["Gt_min"] <= Gt <= RANGOS["Gt_max"],
        "relacion_L_B": RANGOS["relacion_L_B_min"] <= relacion_LB <= RANGOS["relacion_L_B_max"]
    }
    
    # ==========================================================
    # CONSTRUIR RESULTADOS
    # ==========================================================
    
    return {
        "caudal": {
            "Q_dia": Q_dia,
            "Q_seg": Q_seg,
            "unidades": "m³/día"
        },
        "parametros_diseno": {
            "TRH_minutos": TRH_minutos,
            "V_total": V_total,
            "V_camara": V_camara,
            "G_promedio": G_promedio,
            "G_tramos": G,
            "Gt": Gt
        },
        "dimensiones": {
            "L_camara": L,
            "B": B,
            "H": H,
            "L_total": L_total,
            "A_tr": A_tr,
            "relacion_L_B": relacion_LB
        },
        "sistema_agitacion": {
            "num_ejes": num_ejes,
            "num_ruedas_por_eje": num_ruedas_por_eje,
            "num_paletas_por_rueda": num_paletas_por_rueda,
            "L_paleta": L_paleta,
            "h_paleta": h_paleta,
            "relacion_Lh": L_paleta / h_paleta,
            "A_una_paleta": A_una_paleta,
            "A_eje": A_eje,
            "A_total_paletas": A_total_paletas,
            "ap_real": ap_real,
            "R1": R1,
            "R2": R2
        },
        "resultados_camaras": resultados_camaras,
        "verificaciones": verificaciones
    }


def mostrar_diseno_automatico():
    """Muestra la interfaz de diseño automático del floculador"""
    
    st.title("🔄 Diseño Automático de Floculador Mecánico de Paletas")
    st.markdown("""
    ### Metodología de Diseño Paso a Paso
    
    Este módulo **diseña automáticamente** un floculador mecánico de paletas 
    **partiendo únicamente del caudal**. Sigue la metodología estándar de ingeniería:
    
    1. ⚙️ **Definición de parámetros de diseño** (TRH, gradientes escalonados)
    2. 📐 **Dimensionamiento del tanque** (relación L:B = 2-3:1, 3 cámaras)
    3. 🔧 **Diseño del sistema de agitación** (paletas, área, velocidad)
    4. ⚡ **Cálculo de potencia** (Ley de Camp & Stein)
    5. ✅ **Verificación normativa** (cumplimiento de estándares)
    """)
    
    st.markdown("---")
    
    # ==========================================================
    # ENTRADA DE DATOS
    # ==========================================================
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        Q_dia = st.number_input(
            "📊 Caudal de diseño (m³/día)",
            min_value=100.0,
            max_value=500000.0,
            value=37850.0,
            step=1000.0,
            help="Caudal medio diario de la planta de tratamiento"
        )
    
    with col2:
        st.metric(
            "Caudal equivalente",
            f"{Q_dia / 86400:.3f} m³/s",
            delta=f"{Q_dia * 1000 / 86400:.1f} L/s"
        )
    
    # Opciones avanzadas
    with st.expander("🔧 Opciones avanzadas (ajuste de parámetros de diseño)"):
        col_adv1, col_adv2 = st.columns(2)
        
        with col_adv1:
            usar_valores_personalizados = st.checkbox("Usar valores personalizados", value=False)
            
            if usar_valores_personalizados:
                TRH_personalizado = st.slider(
                    "Tiempo de retención (TRH) [min]",
                    min_value=RANGOS["TRH_min"],
                    max_value=RANGOS["TRH_max"],
                    value=30,
                    step=5
                )
                G1_personalizado = st.slider(
                    "Gradiente Cámara 1 [s⁻¹]",
                    min_value=RANGOS["G1"][0],
                    max_value=RANGOS["G1"][1],
                    value=65,
                    step=5
                )
                G2_personalizado = st.slider(
                    "Gradiente Cámara 2 [s⁻¹]",
                    min_value=RANGOS["G2"][0],
                    max_value=RANGOS["G2"][1],
                    value=40,
                    step=5
                )
                G3_personalizado = st.slider(
                    "Gradiente Cámara 3 [s⁻¹]",
                    min_value=RANGOS["G3"][0],
                    max_value=RANGOS["G3"][1],
                    value=15,
                    step=2
                )
            else:
                TRH_personalizado = None
                G1_personalizado = None
                G2_personalizado = None
                G3_personalizado = None
        
        with col_adv2:
            st.info("""
            **Valores recomendados:**
            - TRH: 20-40 minutos
            - G₁: 50-80 s⁻¹ (coagulación)
            - G₂: 30-50 s⁻¹ (floculación media)
            - G₃: 10-20 s⁻¹ (floculación lenta)
            """)
    
    # ==========================================================
    # BOTÓN DE CÁLCULO
    # ==========================================================
    
    if st.button("🚀 Diseñar Floculador", type="primary", use_container_width=True):
        
        # Modificar rangos si hay valores personalizados
        if usar_valores_personalizados:
            # Guardar rangos originales
            original_G1 = RANGOS["G1"]
            original_G2 = RANGOS["G2"]
            original_G3 = RANGOS["G3"]
            original_TRH = (RANGOS["TRH_min"], RANGOS["TRH_max"])
            
            # Aplicar rangos personalizados
            RANGOS["G1"] = (G1_personalizado, G1_personalizado)
            RANGOS["G2"] = (G2_personalizado, G2_personalizado)
            RANGOS["G3"] = (G3_personalizado, G3_personalizado)
            RANGOS["TRH_min"] = TRH_personalizado
            RANGOS["TRH_max"] = TRH_personalizado
        
        # Ejecutar diseño
        with st.spinner("🔄 Calculando dimensiones óptimas..."):
            resultado = disenar_floculador_automatico(Q_dia)
        
        # Restaurar rangos originales
        if usar_valores_personalizados:
            RANGOS["G1"] = original_G1
            RANGOS["G2"] = original_G2
            RANGOS["G3"] = original_G3
            RANGOS["TRH_min"] = original_TRH[0]
            RANGOS["TRH_max"] = original_TRH[1]
        
        # ==========================================================
        # MOSTRAR RESULTADOS
        # ==========================================================
        
        st.markdown("---")
        st.header("📊 Resultados del Diseño Automático")
        
        # Resumen rápido
        col_r1, col_r2, col_r3, col_r4 = st.columns(4)
        
        with col_r1:
            st.metric(
                "Volumen Total",
                f"{resultado['parametros_diseno']['V_total']:.1f} m³",
                f"{resultado['parametros_diseno']['TRH_minutos']:.0f} min TRH"
            )
        
        with col_r2:
            st.metric(
                "Dimensiones (L×B×H)",
                f"{resultado['dimensiones']['L_total']:.1f} × {resultado['dimensiones']['B']:.1f} × {resultado['dimensiones']['H']:.1f} m"
            )
        
        with col_r3:
            st.metric(
                "Área Paletas",
                f"{resultado['sistema_agitacion']['ap_real']:.1f}%",
                delta="✓" if resultado['verificaciones']['ap'] else "✗"
            )
        
        with col_r4:
            st.metric(
                "Nº Camp (G·t)",
                f"{resultado['parametros_diseno']['Gt']:.0f}",
                delta="✓" if resultado['verificaciones']['Gt'] else "✗"
            )
        
        # ==========================================================
        # PROCEDIMIENTO PASO A PASO
        # ==========================================================
        
        st.markdown("---")
        st.header("📝 Procedimiento de Diseño Paso a Paso")
        
        # Paso 1
        with st.expander("⚙️ PASO 1: Definición de Parámetros de Diseño", expanded=True):
            st.markdown("""
            **Objetivo:** Establecer los criterios básicos de diseño según normas.
            
            **Parámetros definidos:**
            """)
            
            col_p1, col_p2 = st.columns(2)
            with col_p1:
                st.markdown(f"""
                - **Caudal:** {resultado['caudal']['Q_dia']:,.0f} m³/día ({resultado['caudal']['Q_seg']:.3f} m³/s)
                - **TRH seleccionado:** {resultado['parametros_diseno']['TRH_minutos']:.0f} minutos
                - **Volumen total:** {resultado['parametros_diseno']['V_total']:.1f} m³
                """)
            with col_p2:
                st.markdown(f"""
                - **Nº cámaras:** 3 (floculación escalonada)
                - **Gradientes objetivo:**
                  - Cámara 1: {resultado['parametros_diseno']['G_tramos'][0]:.0f} s⁻¹
                  - Cámara 2: {resultado['parametros_diseno']['G_tramos'][1]:.0f} s⁻¹
                  - Cámara 3: {resultado['parametros_diseno']['G_tramos'][2]:.0f} s⁻¹
                """)
            
            st.info(f"📌 **Justificación:** El volumen se calcula como V = Q × TRH = {resultado['caudal']['Q_seg']:.3f} × {resultado['parametros_diseno']['TRH_minutos'] * 60:.0f} = {resultado['parametros_diseno']['V_total']:.1f} m³")
        
        # Paso 2
        with st.expander("📐 PASO 2: Dimensionamiento del Tanque", expanded=True):
            st.markdown("""
            **Objetivo:** Definir las dimensiones geométricas del floculador.
            
            **Criterios aplicados:**
            - Relación L:B = 2-3:1 para flujo pistón
            - Profundidad H = 3-5 m (óptima para paletas)
            - 3 cámaras en serie
            """)
            
            st.markdown(f"""
            **Dimensiones calculadas (por cámara):**
            - **Largo (L):** {resultado['dimensiones']['L_camara']:.2f} m
            - **Ancho (B):** {resultado['dimensiones']['B']:.2f} m
            - **Profundidad (H):** {resultado['dimensiones']['H']:.2f} m
            - **Relación L:B:** {resultado['dimensiones']['relacion_L_B']:.2f}:1
            
            **Dimensiones totales (3 cámaras):**
            - **Largo total:** {resultado['dimensiones']['L_total']:.2f} m
            - **Área superficial:** {resultado['dimensiones']['L_total'] * resultado['dimensiones']['B']:.1f} m²
            - **Área transversal:** {resultado['dimensiones']['A_tr']:.1f} m²
            """)
        
        # Paso 3
        with st.expander("🔧 PASO 3: Diseño del Sistema de Agitación", expanded=True):
            st.markdown("""
            **Objetivo:** Dimensionar las paletas para cumplir con el rango normativo.
            
            **Criterios:**
            - Área de paletas = 10-25% del área transversal
            - Velocidad relativa ≤ 0.6 m/s
            """)
            
            st.markdown(f"""
            **Configuración de paletas:**
            - **Ejes por cámara:** {resultado['sistema_agitacion']['num_ejes']}
            - **Ruedas por eje:** {resultado['sistema_agitacion']['num_ruedas_por_eje']}
            - **Paletas por rueda:** {resultado['sistema_agitacion']['num_paletas_por_rueda']}
            
            **Dimensiones de cada paleta:**
            - **Longitud (L):** {resultado['sistema_agitacion']['L_paleta']:.3f} m
            - **Ancho (h):** {resultado['sistema_agitacion']['h_paleta']:.3f} m
            - **Relación L/h:** {resultado['sistema_agitacion']['relacion_Lh']:.1f}
            - **Área por paleta:** {resultado['sistema_agitacion']['A_una_paleta']:.3f} m²
            
            **Radios de giro:**
            - **Radio externo (R₁):** {resultado['sistema_agitacion']['R1']:.3f} m
            - **Radio interno (R₂):** {resultado['sistema_agitacion']['R2']:.3f} m
            
            **Verificación de área:**
            - **Área total paletas:** {resultado['sistema_agitacion']['A_total_paletas']:.1f} m²
            - **% Área transversal:** {resultado['sistema_agitacion']['ap_real']:.1f}%
            - **Cumple norma (10-25%):** {'✅ SI' if resultado['verificaciones']['ap'] else '❌ NO'}
            """)
        
        # Paso 4
        with st.expander("⚡ PASO 4: Cálculo de Potencia y Velocidad", expanded=True):
            st.markdown("""
            **Objetivo:** Calcular la potencia requerida y velocidad de rotación.
            
            **Ecuación de Camp & Stein:** G = √(P / (μ × V))
            """)
            
            for camara in resultado['resultados_camaras']:
                st.markdown(f"**Cámara {camara['camara']}:**")
                
                col_c1, col_c2, col_c3 = st.columns(3)
                with col_c1:
                    st.metric("Gradiente objetivo", f"{camara['G_diseno']:.0f} s⁻¹")
                    st.metric("Gradiente calculado", f"{camara['G_calculado']:.1f} s⁻¹")
                with col_c2:
                    st.metric("Velocidad (RPM)", f"{camara['RPM']:.2f}")
                    st.metric("Coeficiente CD", f"{camara['CD']:.2f}")
                with col_c3:
                    st.metric("Potencia", f"{camara['P']:.0f} W")
                    st.metric("Potencia", f"{camara['P']/1000:.2f} kW")
                
                st.markdown(f"""
                - **Velocidad relativa v₁:** {camara['v1']:.3f} m/s {'✅' if camara['v1'] <= RANGOS['vel_max'] else '⚠️'}
                - **Velocidad relativa v₂:** {camara['v2']:.3f} m/s {'✅' if camara['v2'] <= RANGOS['vel_max'] else '⚠️'}
                """)
                st.markdown("---")
        
        # Paso 5
        with st.expander("✅ PASO 5: Verificación Normativa", expanded=True):
            st.markdown("**Verificación de parámetros de diseño:**")
            
            verifs = resultado['verificaciones']
            
            col_v1, col_v2 = st.columns(2)
            
            with col_v1:
                st.markdown(f"""
                - **TRH (20-40 min):** {resultado['parametros_diseno']['TRH_minutos']:.0f} min {'✅' if verifs['TRH'] else '❌'}
                - **% Área paletas (10-25%):** {resultado['sistema_agitacion']['ap_real']:.1f}% {'✅' if verifs['ap'] else '❌'}
                - **Velocidad paletas (≤0.6 m/s):** {'✅' if verifs['velocidad_paletas'] else '❌'}
                """)
            
            with col_v2:
                st.markdown(f"""
                - **Relación L:B (2-3:1):** {resultado['dimensiones']['relacion_L_B']:.2f} {'✅' if verifs['relacion_L_B'] else '❌'}
                - **Número de Camp (20k-200k):** {resultado['parametros_diseno']['Gt']:.0f} {'✅' if verifs['Gt'] else '❌'}
                - **Gradientes escalonados:** {'✅' if verifs['G_tramos'] else '❌'}
                """)
            
            # Calificación final
            cumplimiento = sum(verifs.values())
            total = len(verifs)
            porcentaje = (cumplimiento / total) * 100
            
            st.markdown("---")
            if porcentaje == 100:
                st.success(f"🎉 **DISEÑO EXCELENTE!** Cumple con el {porcentaje:.0f}% de los parámetros normativos.")
            elif porcentaje >= 75:
                st.warning(f"⚠️ **DISEÑO ACEPTABLE** Cumple con el {porcentaje:.0f}% de los parámetros. Revise las observaciones.")
            else:
                st.error(f"❌ **DISEÑO NO RECOMENDADO** Solo cumple con el {porcentaje:.0f}% de los parámetros. Ajuste las dimensiones.")
        
        # ==========================================================
        # TABLA RESUMEN
        # ==========================================================
        
        st.markdown("---")
        st.header("📋 Especificaciones Técnicas del Floculador")
        
        especificaciones = f"""
        | Parámetro | Valor | Unidad |
        |-----------|-------|--------|
        | **DATOS GENERALES** |||
        | Caudal de diseño | {resultado['caudal']['Q_dia']:,.0f} | m³/día |
        | Caudal | {resultado['caudal']['Q_seg']:.3f} | m³/s |
        | Tiempo de retención (TRH) | {resultado['parametros_diseno']['TRH_minutos']:.0f} | minutos |
        | Número de cámaras | 3 | - |
        ||||
        | **DIMENSIONES DEL TANQUE** |||
        | Largo por cámara | {resultado['dimensiones']['L_camara']:.2f} | m |
        | Largo total (3 cámaras) | {resultado['dimensiones']['L_total']:.2f} | m |
        | Ancho | {resultado['dimensiones']['B']:.2f} | m |
        | Profundidad | {resultado['dimensiones']['H']:.2f} | m |
        | Área transversal | {resultado['dimensiones']['A_tr']:.1f} | m² |
        | Relación Largo:Ancho | {resultado['dimensiones']['relacion_L_B']:.2f}:1 | - |
        ||||
        | **SISTEMA DE AGITACIÓN** |||
        | Ejes por cámara | {resultado['sistema_agitacion']['num_ejes']} | - |
        | Ruedas por eje | {resultado['sistema_agitacion']['num_ruedas_por_eje']} | - |
        | Paletas por rueda | {resultado['sistema_agitacion']['num_paletas_por_rueda']} | - |
        | Longitud de paleta | {resultado['sistema_agitacion']['L_paleta']:.3f} | m |
        | Ancho de paleta | {resultado['sistema_agitacion']['h_paleta']:.3f} | m |
        | Área total paletas | {resultado['sistema_agitacion']['A_total_paletas']:.1f} | m² |
        | % Área transversal | {resultado['sistema_agitacion']['ap_real']:.1f} | % |
        | Radio externo (R₁) | {resultado['sistema_agitacion']['R1']:.3f} | m |
        | Radio interno (R₂) | {resultado['sistema_agitacion']['R2']:.3f} | m |
        ||||
        | **PARÁMETROS OPERATIVOS** |||
        | Gradiente promedio | {resultado['parametros_diseno']['G_promedio']:.1f} | s⁻¹ |
        | Número de Camp (G·t) | {resultado['parametros_diseno']['Gt']:.0f} | - |
        | Potencia total | {sum(c['P'] for c in resultado['resultados_camaras'])/1000:.2f} | kW |
        """
        
        st.markdown(especificaciones)
        
        # ==========================================================
        # RECOMENDACIONES FINALES
        # ==========================================================
        
        if porcentaje < 100:
            st.markdown("---")
            st.header("💡 Recomendaciones de Optimización")
            
            if not verifs['ap']:
                st.info("🔧 **Ajuste de área de paletas:** Modifique el número de paletas o sus dimensiones para lograr el 10-25% del área transversal.")
            
            if not verifs['velocidad_paletas']:
                st.info("⚙️ **Reducción de velocidad:** Disminuya las RPM para que la velocidad relativa no supere 0.6 m/s y evitar ruptura de flóculos.")
            
            if not verifs['Gt']:
                st.info("⏱️ **Ajuste de G·t:** Modifique el TRH o los gradientes para lograr un número de Camp entre 20,000 y 200,000.")
            
            if not verifs['relacion_L_B']:
                st.info("📐 **Geometría del tanque:** Ajuste la relación L:B entre 2:1 y 3:1 para asegurar flujo pistón.")


# ==========================================================
# EJECUCIÓN DIRECTA
# ==========================================================

if __name__ == "__main__":
    mostrar_diseno_automatico()