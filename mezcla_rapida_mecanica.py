import math
import os
from PIL import Image

def ejecutar_calculos_turbina(caudal_L_s, temp_agua, dosis_alumbre, k_seleccionado):
    # ---------------------------------------------------------
    # 1. PARÁMETROS BASE Y PROPIEDADES DEL AGUA (Aprox. 15°C)
    # ---------------------------------------------------------
    t_retencion = 20       # Tiempo de retención sugerido AWWA (s)
    gradiente_G = 1000     # Gradiente de velocidad (s^-1)
    densidad_rho = 999.1   # Densidad del agua (kg/m3)
    viscosidad_mu = 0.001139 # Viscosidad dinámica (kg/m.s)

    # ---------------------------------------------------------
    # 2. CÁLCULOS GEOMÉTRICOS Y DE POTENCIA
    # ---------------------------------------------------------
    caudal_m3 = caudal_L_s / 1000
    volumen_V = caudal_m3 * t_retencion
    
    # Dimensionamiento del Tanque (H = D)
    D = (4 * volumen_V / math.pi) ** (1/3)
    H = D
    
    # Proporciones de Richter y estándares de Turbina
    d = D / 3                    # Diámetro de la turbina
    h = d                        # Altura de turbina sobre el fondo
    w = d / 5                    # Ancho de la paleta
    r = d / 4                    # Longitud de la paleta del impulsor
    s_disco = d - (2 * r)        # Diámetro del disco central (S)
    
    # Pantallas (Bafles)
    e_bafle = D / 10             # Ancho de la pantalla
    num_pantallas = 4            # Número de pantallas estándar
    
    # Potencia y Velocidad
    potencia_P = (gradiente_G ** 2) * viscosidad_mu * volumen_V
    n_rps = (potencia_P / (k_seleccionado * densidad_rho * (d ** 5))) ** (1/3)
    n_rpm = n_rps * 60

    # ---------------------------------------------------------
    # 3. REDACCIÓN DEL PROCEDIMIENTO Y FÓRMULAS
    # ---------------------------------------------------------
    procedimiento_md = f"""
    ### 📝 Memoria de Cálculo Paso a Paso

    **1. Cálculo del Volumen (V)**
    * **Fórmula:** V = Q * t
    * **Sustitución:** V = {caudal_m3:.3f} * {t_retencion} = **{volumen_V:.2f} m³**

    **2. Dimensionamiento del Tanque (Asumiendo H = D)**
    * **Fórmula:** D = (4 * V / π)^(1/3)
    * **Sustitución:** D = (4 * {volumen_V:.2f} / 3.1416)^(1/3) = **{D:.2f} m**
    * **Altura del fluido:** H = D = **{H:.2f} m**

    **3. Dimensionamiento del Impulsor y Pantallas (Proporciones de Richter)**
    * **Diámetro impulsor (d):** d = D / 3 = {D:.2f} / 3 = **{d:.2f} m**
    * **Altura sobre el fondo (h):** h = d = **{h:.2f} m**
    * **Ancho de paleta (w):** w = d / 5 = {d:.2f} / 5 = **{w:.2f} m**
    * **Longitud de paleta (r):** r = d / 4 = {d:.2f} / 4 = **{r:.2f} m**
    * **Disco central (s):** s = d - (2 * r) = {d:.2f} - (2 * {r:.2f}) = **{s_disco:.2f} m**
    * **Pantallas:** {num_pantallas} unidades montadas verticalmente.
    * **Ancho de pantallas (e):** e = D / 10 = {D:.2f} / 10 = **{e_bafle:.2f} m**

    **4. Requerimientos de Potencia y Rotación**
    * **Potencia (P):** P = G² * μ * V
    * **Sustitución P:** P = {gradiente_G}² * {viscosidad_mu} * {volumen_V:.2f} = **{potencia_P:.2f} W**
    
    * **Velocidad (N en rps):** N = (P / (K * ρ * d⁵))^(1/3)
    * **Sustitución N:** N = ({potencia_P:.2f} / ({k_seleccionado} * {densidad_rho} * {d:.2f}⁵))^(1/3) = **{n_rps:.2f} rps**
    * **Velocidad en RPM:** N * 60 = {n_rps:.2f} * 60 = **{n_rpm:.2f} RPM**
    """

    # ---------------------------------------------------------
    # 4. CARGAR IMAGEN ESTÁTICA DE REFERENCIA
    # ---------------------------------------------------------
    ruta_imagen = "esquema_turbina.jpg" 
    imagen_generada = None
    
    if os.path.exists(ruta_imagen):
        imagen_generada = Image.open(ruta_imagen)
    else:
        procedimiento_md += "\n\n⚠️ **Advertencia:** No se encontró la imagen base. Asegúrate de que el archivo 'esquema_turbina.jpg' esté en tu carpeta."

    return procedimiento_md, imagen_generada