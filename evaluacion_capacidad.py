import math

def calcular_capacidad_inversa(diametro_d, viscosidad_mu, k_seleccionado, reynolds, gradiente_G, tiempo_min, eficiencia):
    # ---------------------------------------------------------
    # 1. PARÁMETROS BASE
    # ---------------------------------------------------------
    densidad_rho = 1000.0  # kg/m3 (Asumida estándar)
    tiempo_s = tiempo_min * 60.0 # Convertir minutos a segundos

    # ---------------------------------------------------------
    # 2. CÁLCULOS PASO A PASO (Ejemplo 3.11)
    # ---------------------------------------------------------
    # Paso 1: Velocidad de rotación
    n_rps = (reynolds * viscosidad_mu) / (densidad_rho * (diametro_d ** 2))
    n_rpm = n_rps * 60

    # Paso 2: Potencia neta (Ecuación de Rushton)
    potencia_P = k_seleccionado * densidad_rho * (n_rps ** 3) * (diametro_d ** 5)

    # Paso 3: Volumen (Despejado de Camp y Stein)
    volumen_V = potencia_P / ((gradiente_G ** 2) * viscosidad_mu)

    # Paso 4: Caudal
    caudal_m3_s = volumen_V / tiempo_s
    caudal_L_s = caudal_m3_s * 1000

    # Paso 5: Potencia del Motor
    potencia_motor = potencia_P / eficiencia

    # ---------------------------------------------------------
    # 3. REDACCIÓN DEL PROCEDIMIENTO Y FÓRMULAS
    # ---------------------------------------------------------
    procedimiento_md = f"""
    ### 📝 Memoria de Cálculo: Evaluación de Capacidad

    **Paso 1: Velocidad de rotación del agitador ($N$)**
    * **Fórmula:** $N = \\frac{{N_{{RE}} \\cdot \\mu}}{{\\rho \\cdot d^2}}$
    * **Sustitución:** $N = \\frac{{{reynolds:,.0f} \\cdot {viscosidad_mu}}}{{1000 \\cdot ({diametro_d})^2}}$
    * **Resultado:** **{n_rps:.2f} r.p.s.** (equivalente a **{n_rpm:.0f} RPM**)

    **Paso 2: Potencia requerida para la mezcla ($P$)**
    * **Fórmula:** $P = K \\cdot \\rho \\cdot N^3 \\cdot d^5$
    * **Sustitución:** $P = {k_seleccionado} \\cdot 1000 \\cdot ({n_rps:.2f})^3 \\cdot ({diametro_d})^5$
    * **Resultado:** **{potencia_P:.0f} W**

    **Paso 3: Volumen del mezclador ($V$)**
    * **Fórmula:** $V = \\frac{{P}}{{G^2 \\cdot \\mu}}$
    * **Sustitución:** $V = \\frac{{{potencia_P:.0f}}}{{({gradiente_G})^2 \\cdot {viscosidad_mu}}}$
    * **Resultado:** **{volumen_V:.2f} m³**

    **Paso 4: Caudal máximo a tratar ($Q$)**
    * **Fórmula:** $Q = \\frac{{V}}{{t}}$
    * **Sustitución:** $Q = \\frac{{{volumen_V:.2f}}}{{{tiempo_s:.0f} \\text{{ s}}}}$
    * **Resultado:** {caudal_m3_s:.4f} m³/s $\\rightarrow$ **{caudal_L_s:.2f} L/s**

    **Paso 5: Potencia del motor ($P_{{motor}}$)**
    * **Fórmula:** $P_{{motor}} = \\frac{{P}}{{\\text{{Eficiencia}}}}$
    * **Sustitución:** $P_{{motor}} = \\frac{{{potencia_P:.0f}}}{{{eficiencia}}}$
    * **Resultado:** **{potencia_motor:.0f} W**
    """

    return procedimiento_md