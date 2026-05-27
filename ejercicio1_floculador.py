# ejercicio1_floculador.py - Versión COMPATIBLE con app.py
import streamlit as st
import math
import pandas as pd
from datetime import datetime

# ==========================================================
# CONSTANTES Y PARÁMETROS NORMATIVOS
# ==========================================================
RANGO_G = (20, 50)
RANGO_T = (20, 40)
RANGO_CAMP = (10000, 100000)
RANGO_AP = (10, 25)
VEL_MAX_PALETAS = 0.6

# ==========================================================
# FUNCIONES AUXILIARES
# ==========================================================

def calcular_viscosidad(temperatura: float) -> float:
    """Calcula la viscosidad dinámica del agua según temperatura."""
    return 0.001779 / (1 + 0.03368 * temperatura + 0.000221 * (temperatura ** 2))

def calcular_densidad(temperatura: float) -> float:
    """Calcula la densidad del agua según temperatura."""
    return 1000 * (1 - (temperatura + 288.9414) * (temperatura - 3.9863)**2 / (508929.2 * (temperatura + 68.12963)))

def verificar_parametro(valor, rango_min, rango_max, nombre, unidad=""):
    """Evalúa un parámetro contra los criterios normativos."""
    if valor <= 0:
        return {
            "estado": "❌ ERROR",
            "mensaje": f"El valor de {nombre} no es válido.",
            "recomendacion": "Verifique los datos de entrada.",
            "color": "gray"
        }
    elif valor < rango_min:
        return {
            "estado": "⚠️ BAJO",
            "mensaje": f"{nombre} = {valor:.2f} {unidad} es MENOR al mínimo ({rango_min} {unidad})",
            "recomendacion": f"Sugerencia: Aumente {nombre}",
            "color": "orange"
        }
    elif valor > rango_max:
        return {
            "estado": "⚠️ ALTO",
            "mensaje": f"{nombre} = {valor:.2f} {unidad} es MAYOR al máximo ({rango_max} {unidad})",
            "recomendacion": f"Sugerencia: Reduzca {nombre}",
            "color": "red"
        }
    else:
        return {
            "estado": "✅ CUMPLE",
            "mensaje": f"{nombre} = {valor:.2f} {unidad} está en rango óptimo",
            "recomendacion": "Parámetro óptimo",
            "color": "green"
        }

# ==========================================================
# FUNCIÓN PRINCIPAL PARA APP.PY
# ==========================================================

def mostrar_ejercicio():
    """Función principal para mostrar el ejercicio 1 en app.py"""
    
    st.markdown("### 📚 Ejercicio 1 - Floculador de Paletas (María Paula)")
    st.markdown("---")
    
    # ==========================================================
    # ENTRADA DE DATOS
    # ==========================================================
    st.markdown("### 📋 Datos de Entrada")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**🏭 Datos del Proyecto**")
        Q_input = st.number_input(
            "Caudal de diseño (m³/s)", 
            min_value=0.001, 
            value=0.05, 
            step=0.01,
            format="%.3f"
        )
        
        temp = st.slider(
            "Temperatura del agua (°C)", 
            min_value=0.0, 
            max_value=40.0, 
            value=20.0
        )
        
        st.markdown("**📐 Dimensiones del Tanque**")
        L_tanque = st.number_input("Largo (m)", min_value=1.0, value=10.0, step=0.5)
        B_tanque = st.number_input("Ancho (m)", min_value=1.0, value=3.0, step=0.5)
        H_tanque = st.number_input("Profundidad (m)", min_value=0.5, value=3.0, step=0.5)
    
    with col2:
        st.markdown("**⚙️ Configuración del Agitador**")
        
        # Cálculo automático de CD basado en Rouse
        L_paleta_cd = st.number_input("Longitud de paleta (m)", value=2.5, step=0.1)
        W_paleta_cd = st.number_input("Ancho de paleta (m)", value=0.3, step=0.05)
        
        relacion = L_paleta_cd / W_paleta_cd
        if relacion <= 1:
            cd = 1.16
        elif relacion <= 5:
            cd = 1.20
        elif relacion <= 20:
            cd = 1.50
        else:
            cd = 1.90
        
        st.info(f"CD calculado = {cd:.2f} (Relación L/h = {relacion:.2f})")
        
        rpm = st.number_input("Velocidad de rotación (RPM)", min_value=0.1, value=3.0, step=0.5)
        
        st.markdown("**🔧 Detalle de Paletas:**")
        num_ruedas = st.number_input("Ruedas por eje", min_value=1, value=3, step=1)
        num_paletas_rueda = st.number_input("Paletas por rueda", min_value=1, value=2, step=1)
        L_paleta = st.number_input("Longitud paleta (m)", min_value=0.1, value=2.5, step=0.1)
        W_paleta = st.number_input("Ancho paleta (m)", min_value=0.01, value=0.3, step=0.05)
        radio_giro = st.number_input("Radio de giro (m)", min_value=0.1, value=1.0, step=0.1)
    
    # ==========================================================
    # BOTÓN DE CÁLCULO
    # ==========================================================
    
    if st.button("🚀 Calcular Floculador", type="primary", use_container_width=True):
        
        # Calcular propiedades del fluido
        rho = calcular_densidad(temp)
        mu = calcular_viscosidad(temp)
        
        # ==========================================================
        # CÁLCULOS
        # ==========================================================
        
        # Volumen y tiempo
        V_tanque = L_tanque * B_tanque * H_tanque
        t_retencion_s = V_tanque / Q_input
        t_retencion_min = t_retencion_s / 60.0
        
        # Área de paletas
        A_paleta_unitaria = L_paleta * W_paleta
        A_paletas_total = num_ruedas * num_paletas_rueda * A_paleta_unitaria
        A_transversal = B_tanque * H_tanque
        porcentaje_area = (A_paletas_total / A_transversal) * 100
        
        # Velocidades
        v_paleta = 2 * math.pi * radio_giro * (rpm / 60.0)
        v_relativa = 0.75 * v_paleta
        
        # Potencia
        potencia = (cd * rho * A_paletas_total * (v_relativa ** 3)) / 2.0
        
        # Gradiente y número de Camp
        gradiente_G = math.sqrt(potencia / (mu * V_tanque))
        numero_camp = gradiente_G * t_retencion_s
        
        # Mostrar resultados
        st.markdown("---")
        st.header("📊 Resultados del Cálculo")
        
        # Métricas
        col_metricas = st.columns(4)
        with col_metricas[0]:
            st.metric("Volumen", f"{V_tanque:.1f} m³")
        with col_metricas[1]:
            st.metric("Tiempo retención", f"{t_retencion_min:.1f} min")
        with col_metricas[2]:
            st.metric("Gradiente G", f"{gradiente_G:.1f} s⁻¹")
        with col_metricas[3]:
            st.metric("Potencia", f"{potencia:.1f} W")
        
        # Verificación normativa
        st.markdown("---")
        st.header("✅ Verificación Normativa")
        
        check_t = verificar_parametro(t_retencion_min, RANGO_T[0], RANGO_T[1], "Tiempo de retención", "min")
        check_ap = verificar_parametro(porcentaje_area, RANGO_AP[0], RANGO_AP[1], "% Área Transversal", "%")
        check_v = verificar_parametro(v_relativa, 0, VEL_MAX_PALETAS, "Velocidad de paletas", "m/s")
        check_G = verificar_parametro(gradiente_G, RANGO_G[0], RANGO_G[1], "Gradiente G", "s⁻¹")
        check_Camp = verificar_parametro(numero_camp, RANGO_CAMP[0], RANGO_CAMP[1], "Número de Camp", "")
        
        # Mostrar verificaciones
        for check in [check_t, check_ap, check_v, check_G, check_Camp]:
            if check["estado"] == "✅ CUMPLE":
                st.success(f"{check['estado']} - {check['mensaje']}")
            elif check["estado"] == "⚠️ BAJO":
                st.warning(f"{check['estado']} - {check['mensaje']}")
            else:
                st.error(f"{check['estado']} - {check['mensaje']}")
        
        # Tabla de resultados
        st.markdown("---")
        st.header("📋 Tabla de Resultados")
        
        resultados_df = pd.DataFrame({
            "Parámetro": [
                "Volumen del tanque", "Tiempo de retención", "Área transversal",
                "Área total de paletas", "% Área transversal", "Velocidad relativa",
                "Potencia inyectada", "Gradiente G", "Número de Camp"
            ],
            "Valor": [
                f"{V_tanque:.2f} m³", f"{t_retencion_min:.1f} min", f"{A_transversal:.2f} m²",
                f"{A_paletas_total:.2f} m²", f"{porcentaje_area:.1f} %", f"{v_relativa:.3f} m/s",
                f"{potencia:.2f} W", f"{gradiente_G:.2f} s⁻¹", f"{numero_camp:.0f}"
            ],
            "Rango Normativo": [
                "-", "20-40 min", "-", "-", "10-25 %", "≤ 0.6 m/s", "-", "20-50 s⁻¹", "10⁴-10⁵"
            ],
            "Estado": [
                "✓", check_t["estado"], "✓", "✓", check_ap["estado"], 
                check_v["estado"], "✓", check_G["estado"], check_Camp["estado"]
            ]
        })
        
        st.dataframe(resultados_df, use_container_width=True, hide_index=True)
        
        # Resumen final
        cumplen = sum(1 for c in [check_t, check_ap, check_v, check_G, check_Camp] if c["estado"] == "✅ CUMPLE")
        
        if cumplen >= 4:
            st.success(f"🎉 **DISEÑO APROBADO** - {cumplen}/5 parámetros cumplen")
        else:
            st.warning(f"⚠️ **DISEÑO REQUIERE AJUSTES** - {cumplen}/5 parámetros cumplen")
        # ==========================================================
        # IMAGEN DEL PLANO - AL FINAL DE TODO
        # ==========================================================
        st.markdown("---")
        st.header("📐 Plano Esquemático del Floculador")
        
        # Opción 1: Imagen local (recomendada)
        try:
            st.image(
                "img-1.jpg",  # Nombre de tu archivo de imagen
                caption="Figura 1: Floculador mecánico de paletas - Vista en planta",
                use_column_width=True
            )
            st.caption("📌 *Esquema del floculador de eje horizontal con paletas*")
        except Exception as e:
            # Opción 2: Mostrar mensaje si no encuentra la imagen
            st.warning("⚠️ No se encontró la imagen 'img-1.jpg' en el directorio actual.")
            st.info("💡 Asegúrese de tener el archivo de imagen en la misma carpeta que el script.")
            
            # Opción 3: Texto alternativo explicativo
            with st.expander("📝 Ver descripción del plano"):
                st.markdown("""
                **El plano debe mostrar:**
                - Vista en planta del floculador
                - Eje horizontal con ruedas de paletas
                - Dimensiones principales (Largo, Ancho)
                - Ubicación de los ejes
                - Detalle de las paletas
                
                **Dimensiones calculadas:**
                - Largo total: {:.2f} m
                - Ancho: {:.2f} m
                - Profundidad: {:.2f} m
                - Radio de giro: {:.2f} m
                """.format(L_tanque, B_tanque, H_tanque, radio_giro))

# ==========================================================
# NOTA: NO usar st.set_page_config() aquí porque app.py ya lo tiene
# ==========================================================