"""
mezcla_rapida_mecanica.py
Módulo para el diseño de mezcladores rápidos mecánicos con turbinas.
Incluye procedimiento completo paso a paso como en el PDF de referencia.
"""

import math
import os
from typing import Tuple, Optional
from PIL import Image

# ==========================================================
# CONSTANTES Y PARÁMETROS POR DEFECTO
# ==========================================================

# Tabla de valores recomendados por AWWA para (t, G)
# Según el tiempo de retención, se define el gradiente
TABLA_AWWA = {
    "tipo_1": {"t": 20, "G": 1000, "descripcion": "Mezcla rápida estándar (recomendado para dosis normales)"},
    "tipo_2": {"t": 30, "G": 900, "descripcion": "Mezcla moderada (para floculación suave)"},
    "tipo_3": {"t": 40, "G": 790, "descripcion": "Mezcla lenta (para aguas más frías o coagulantes lentos)"},
    "tipo_4": {"t": 45, "G": 700, "descripcion": "Mezcla muy lenta (para coagulación con tiempos largos)"},
}

DENSIDAD_AGUA = 999.1  # kg/m³ a 15°C (valor aproximado)


# ==========================================================
# FUNCIONES AUXILIARES
# ==========================================================

def obtener_parametros_awwa(opcion: int) -> Tuple[int, int]:
    """
    Devuelve los parámetros (t, G) según la opción seleccionada de la tabla AWWA.
    
    Args:
        opcion: Número de 1 a 4 según la tabla
        
    Returns:
        Tupla (tiempo_retencion, gradiente_velocidad)
    """
    if opcion == 1:
        return TABLA_AWWA["tipo_1"]["t"], TABLA_AWWA["tipo_1"]["G"]
    elif opcion == 2:
        return TABLA_AWWA["tipo_2"]["t"], TABLA_AWWA["tipo_2"]["G"]
    elif opcion == 3:
        return TABLA_AWWA["tipo_3"]["t"], TABLA_AWWA["tipo_3"]["G"]
    elif opcion == 4:
        return TABLA_AWWA["tipo_4"]["t"], TABLA_AWWA["tipo_4"]["G"]
    else:
        # Valor por defecto
        return 20, 1000


def verificar_letterman(dosis_alumbre: float, t_retencion: float, gradiente_G: float) -> str:
    """
    Verifica si el producto G·t cumple con la ecuación de Letterman.
    
    La ecuación de Letterman: G·t = (5.9 × 10⁶) / (C^1.46)
    donde C es la dosis de alumbre en mg/L.
    
    Args:
        dosis_alumbre: Dosis de alumbre en mg/L
        t_retencion: Tiempo de retención en segundos
        gradiente_G: Gradiente de velocidad en s⁻¹
        
    Returns:
        Mensaje de verificación
    """
    if dosis_alumbre <= 0:
        return "⚠️ No se puede verificar Letterman: Dosis de alumbre no válida"
    
    Gt_letterman = (5.9e6) / (dosis_alumbre ** 1.46)
    Gt_actual = gradiente_G * t_retencion
    
    if Gt_letterman > 0:
        diferencia = abs(Gt_actual - Gt_letterman) / Gt_letterman * 100
    else:
        diferencia = 0
    
    if diferencia <= 20:
        return f"✅ **Verificación de Letterman:** G·t = {Gt_actual:.0f} está dentro del ±20% del valor teórico ({Gt_letterman:.0f})"
    else:
        return f"⚠️ **Verificación de Letterman:** G·t = {Gt_actual:.0f} difiere del valor teórico ({Gt_letterman:.0f}) en {diferencia:.1f}%"


# ==========================================================
# FUNCIÓN PRINCIPAL DE CÁLCULO
# ==========================================================

def ejecutar_calculos_turbina(
    caudal_L_s: float,
    viscosidad_mu: float,
    dosis_alumbre: float,
    k_seleccionado: float,
    eficiencia_motor: float,
    opcion_awwa: int = 1,
    t_personalizado: Optional[float] = None,
    G_personalizado: Optional[float] = None
) -> Tuple[str, Optional[Image.Image]]:
    """
    Ejecuta el diseño completo de un mezclador rápido mecánico.
    
    Args:
        caudal_L_s: Caudal en litros por segundo
        viscosidad_mu: Viscosidad dinámica en Pa·s (kg/m·s)
        dosis_alumbre: Dosis de alumbre en mg/L
        k_seleccionado: Constante K del impulsor
        eficiencia_motor: Eficiencia del motor en porcentaje (0-100)
        opcion_awwa: Opción de la tabla AWWA (1-4)
        t_personalizado: Tiempo personalizado (si se usa en lugar de tabla)
        G_personalizado: Gradiente personalizado (si se usa en lugar de tabla)
        
    Returns:
        Tupla (texto_markdown, imagen_opcional)
    """
    
    # ==========================================================
    # 1. SELECCIÓN DE PARÁMETROS (t, G)
    # ==========================================================
    
    if t_personalizado is not None and G_personalizado is not None:
        # Usar valores personalizados
        t_retencion = t_personalizado
        gradiente_G = G_personalizado
        fuente_parametros = "personalizada por el usuario"
        descripcion_tabla = "Valores ingresados manualmente"
    else:
        # Usar valores de la tabla AWWA
        t_retencion, gradiente_G = obtener_parametros_awwa(opcion_awwa)
        descripcion_tabla = TABLA_AWWA[f"tipo_{opcion_awwa}"]["descripcion"]
        fuente_parametros = f"tabla AWWA (Opción {opcion_awwa})"
    
    # ==========================================================
    # 2. CONVERSIONES INICIALES
    # ==========================================================
    
    caudal_m3_s = caudal_L_s / 1000.0
    volumen_V = caudal_m3_s * t_retencion  # m³
    eficiencia_decimal = eficiencia_motor / 100.0
    
    # ==========================================================
    # 3. DIMENSIONAMIENTO DEL TANQUE
    # ==========================================================
    
    # Tanque cilíndrico con H = D
    D_tanque = (4 * volumen_V / math.pi) ** (1/3)  # diámetro en m
    H_tanque = D_tanque  # altura en m
    
    # ==========================================================
    # 4. DIMENSIONAMIENTO DE LA TURBINA (Proporciones de Richter CORREGIDAS)
    # ==========================================================
    
    d_impulsor = D_tanque / 3                    # diámetro del impulsor
    h_fondo = d_impulsor                         # altura sobre el fondo
    ancho_aleta = d_impulsor / 5                 # ancho de la aleta (w)
    largo_aleta = d_impulsor / 4                 # largo de la paleta (l)
    s_disco = D_tanque / 4                       # diámetro del disco central (CORREGIDO: D/4)
    
    # Dimensionamiento de pantallas (bafles)
    e_bafle = D_tanque / 10                      # ancho del bafle (e)
    num_pantallas = 4                            # número estándar
    espesor_bafle = e_bafle / 10 if e_bafle > 0 else 0.01  # espesor típico
    
    # ==========================================================
    # 5. CÁLCULO DE POTENCIA (Camp & Stein)
    # ==========================================================
    
    potencia_neta = (gradiente_G ** 2) * viscosidad_mu * volumen_V  # Watts
    
    # ==========================================================
    # 6. CÁLCULO DE VELOCIDAD DE ROTACIÓN (Rushton)
    # ==========================================================
    
    # Velocidad basada en potencia neta
    n_rps_neta = (potencia_neta / (k_seleccionado * DENSIDAD_AGUA * (d_impulsor ** 5))) ** (1/3)
    n_rpm_neta = n_rps_neta * 60
    
    # ==========================================================
    # 7. POTENCIA Y VELOCIDAD DEL MOTOR
    # ==========================================================
    
    potencia_motor = potencia_neta / eficiencia_decimal  # Watts
    
    n_rps_motor = (potencia_motor / (k_seleccionado * DENSIDAD_AGUA * (d_impulsor ** 5))) ** (1/3)
    n_rpm_motor = n_rps_motor * 60
    
    # ==========================================================
    # 8. VERIFICACIÓN DE REYNOLDS
    # ==========================================================
    
    Re = (DENSIDAD_AGUA * n_rps_neta * (d_impulsor ** 2)) / viscosidad_mu
    
    if Re > 10000:
        regimen = "🟢 **Turbulento** (Re > 10000) - Condición ideal para mezcla rápida"
    elif Re > 2000:
        regimen = "🟡 **Transición** (2000 < Re < 10000) - Verificar diseño"
    else:
        regimen = "🔴 **Laminar** (Re < 2000) - NO RECOMENDADO para mezcla rápida"
    
    # ==========================================================
    # 9. EVALUACIÓN DE VIABILIDAD TÉCNICA
    # ==========================================================
    
    advertencia_html = ""
    if caudal_L_s < 15.0:
        advertencia_html = f"""
> ⚠️ **ADVERTENCIA TÉCNICA DE DISEÑO:**
> El caudal ingresado ({caudal_L_s:.1f} L/s) es muy bajo para un sistema de mezcla mecánica. 
> En la práctica real (caudales < 15 L/s), el costo de un motor, la obra civil y el consumo 
> eléctrico continuo **no se justifican**. Se recomienda evaluar un **Mezclador Hidráulico**.
> 
> *Caudal mínimo recomendado para mezcla mecánica: 15-20 L/s*
"""
    
    # ==========================================================
    # 10. VERIFICACIÓN DE LETTERMAN
    # ==========================================================
    
    letterman_msg = verificar_letterman(dosis_alumbre, t_retencion, gradiente_G)
    
    # ==========================================================
    # 11. REDACCIÓN DEL PROCEDIMIENTO COMPLETO
    # ==========================================================
    
    procedimiento_md = f"""
### 📝 PROCEDIMIENTO DE CÁLCULO COMPLETO
### (Según el método del PDF de referencia - Versión corregida)

---

#### ⚙️ **DATOS DE ENTRADA DEL PROYECTO**

| Parámetro | Valor | Unidad |
|-----------|-------|--------|
| Caudal (Q) | {caudal_L_s:.2f} | L/s |
| Caudal (Q) | {caudal_m3_s:.4f} | m³/s |
| Viscosidad (μ) | {viscosidad_mu:.6f} | Pa·s (kg/m·s) |
| Dosis de alumbre (C) | {dosis_alumbre:.1f} | mg/L |
| Tipo de turbina | Constante K = {k_seleccionado:.2f} | - |
| Eficiencia del motor | {eficiencia_motor:.1f} | % |

---

#### 📋 **SELECCIÓN DE PARÁMETROS DE MEZCLA (t y G)**

| Parámetro | Valor | Fuente |
|-----------|-------|--------|
| Tiempo de retención (t) | **{t_retencion}** s | {fuente_parametros} |
| Gradiente de velocidad (G) | **{gradiente_G}** s⁻¹ | {fuente_parametros} |
| Producto G·t | **{gradiente_G * t_retencion:.0f}** | - |
| Descripción | {descripcion_tabla} | - |

{letterman_msg}

---

#### 🔢 **PASO 1: CÁLCULO DEL VOLUMEN DE LA CÁMARA (V)**

**Fórmula:** V = Q × t

**Sustitución:**  
V = {caudal_m3_s:.5f} m³/s × {t_retencion} s

**Resultado:**  
V = **{volumen_V:.4f} m³** ({volumen_V * 1000:.1f} litros)

---

#### 📐 **PASO 2: DIMENSIONAMIENTO DEL TANQUE CILÍNDRICO**

**Condición:** H = D (tanque cilíndrico con altura igual al diámetro)

**Fórmula:** V = (π × D³) / 4

**Despejando D:** D = (4 × V / π)^{1/3}

**Sustitución:**  
D = (4 × {volumen_V:.4f} / π)^{1/3}

**Resultados:**  
- Diámetro del tanque (D) = **{D_tanque:.3f} m**
- Altura del tanque (H) = **{H_tanque:.3f} m**
- Relación H/D = **{H_tanque/D_tanque:.2f}** (✓ cumple H = D)

---

#### 🔧 **PASO 3: DIMENSIONAMIENTO DEL IMPULSOR (Proporciones de Richter)**

| Componente | Fórmula | Sustitución | Resultado |
|------------|---------|-------------|------------|
| **Diámetro del impulsor (d)** | d = D/3 | {D_tanque:.3f} / 3 | **{d_impulsor:.3f} m** |
| **Altura sobre el fondo (h)** | h = d | = {d_impulsor:.3f} | **{h_fondo:.3f} m** |
| **Ancho de la aleta (w)** | w = d/5 | {d_impulsor:.3f} / 5 | **{ancho_aleta:.3f} m** |
| **Longitud de la paleta (l)** | l = d/4 | {d_impulsor:.3f} / 4 | **{largo_aleta:.3f} m** |
| **Diámetro del disco central (s)** | s = D/4 | {D_tanque:.3f} / 4 | **{s_disco:.3f} m** |

---

#### 🧱 **PASO 3b: DIMENSIONAMIENTO DE PANTALLAS (BAFLES)**

**Según Richter:** 4 pantallas verticales desde el fondo hasta la superficie.

| Parámetro | Fórmula | Sustitución | Resultado |
|-----------|---------|-------------|------------|
| Número de pantallas | 4 | - | **{num_pantallas} unidades** |
| Ancho de cada pantalla (e) | e = D/10 | {D_tanque:.3f} / 10 | **{e_bafle:.3f} m** |
| Espesor típico | e/10 | {e_bafle:.3f} / 10 | **{espesor_bafle:.4f} m** |
| Ubicación | Vertical, desde fondo hasta H | - | **{H_tanque:.3f} m de altura** |

---

#### ⚡ **PASO 4: CÁLCULO DE POTENCIA REQUERIDA (Camp & Stein)**

**Fórmula de Camp y Stein:** P = G² × μ × V

**Sustitución:**  
P = ({gradiente_G})² × {viscosidad_mu:.6f} × {volumen_V:.4f}

**Resultado:**  
P = **{potencia_neta:.2f} W** ({potencia_neta/1000:.3f} kW)

---

#### 🔄 **PASO 5: CÁLCULO DE VELOCIDAD DE ROTACIÓN (Rushton)**

**Fórmula de Rushton:** P = K × ρ × N³ × d⁵

**Despejando N:** N = [P / (K × ρ × d⁵)]^{1/3}

**Datos:**  
- K = {k_seleccionado:.2f}
- ρ = {DENSIDAD_AGUA:.1f} kg/m³
- d⁵ = {d_impulsor:.3f}⁵ = {d_impulsor**5:.5f} m⁵

**Sustitución (con potencia neta):**  
N = [{potencia_neta:.2f} / ({k_seleccionado} × {DENSIDAD_AGUA:.1f} × {d_impulsor**5:.5f})]^{1/3}

**Resultados:**  
- Velocidad angular = **{n_rps_neta:.2f} rps**
- Velocidad en RPM = **{n_rpm_neta:.1f} RPM**

---

#### 🏭 **PASO 6: REQUERIMIENTOS DEL MOTOR ELÉCTRICO**

**Potencia del motor:** P_motor = P_neta / η

**Sustitución:**  
P_motor = {potencia_neta:.2f} W / {eficiencia_decimal:.2f}

**Resultado:**  
P_motor = **{potencia_motor:.2f} W** ({potencia_motor/1000:.3f} kW)

**Velocidad teórica del motor:**  
N_motor = [{potencia_motor:.2f} / ({k_seleccionado} × {DENSIDAD_AGUA:.1f} × {d_impulsor**5:.5f})]^{1/3}

N_motor = **{n_rps_motor:.2f} rps** = **{n_rpm_motor:.1f} RPM**

---

#### ✅ **PASO 7: VERIFICACIÓN DEL RÉGIMEN DE MEZCLA (Número de Reynolds)**

**Fórmula:** Re = (ρ × N × d²) / μ

**Sustitución:**  
Re = ({DENSIDAD_AGUA:.1f} × {n_rps_neta:.2f} × {d_impulsor:.3f}²) / {viscosidad_mu:.6f}

**Resultado:**  
Re = **{Re:.0f}**

**Régimen de flujo:** {regimen}

---

#### 📊 **RESUMEN DE RESULTADOS FINALES**

| Parámetro | Valor | Unidad |
|-----------|-------|--------|
| **Dimensiones del tanque** | | |
| Diámetro (D) | {D_tanque:.3f} | m |
| Altura (H) | {H_tanque:.3f} | m |
| Volumen (V) | {volumen_V:.4f} | m³ |
| | | |
| **Dimensiones del impulsor** | | |
| Diámetro del impulsor (d) | {d_impulsor:.3f} | m |
| Altura sobre fondo (h) | {h_fondo:.3f} | m |
| Ancho de aleta (w) | {ancho_aleta:.3f} | m |
| Largo de paleta (l) | {largo_aleta:.3f} | m |
| Diámetro del disco central (s) | {s_disco:.3f} | m |
| | | |
| **Dimensiones de pantallas** | | |
| Número de pantallas | {num_pantallas} | - |
| Ancho de pantalla (e) | {e_bafle:.3f} | m |
| | | |
| **Parámetros de operación** | | |
| Gradiente (G) | {gradiente_G} | s⁻¹ |
| Tiempo (t) | {t_retencion} | s |
| Potencia neta | {potencia_neta:.2f} | W |
| Potencia del motor | {potencia_motor:.2f} | W |
| Velocidad (RPM) | {n_rpm_neta:.1f} | RPM |
| Número de Reynolds | {Re:.0f} | - |
| Producto G·t | {gradiente_G * t_retencion:.0f} | - |

---

{advertencia_html}

---

*📌 **Nota:** Los cálculos siguen el procedimiento estándar basado en las ecuaciones de Camp & Stein (potencia) y Rushton (número de potencia), así como las proporciones geométricas de Richter para mezcladores rápidos de turbina.*

*✅ **Correcciones aplicadas:** El diámetro del disco central ahora es D/4 (no d-2l), y se ha agregado explícitamente el dimensionamiento completo de las pantallas (4 pantallas de ancho D/10).*
"""
    
    # ==========================================================
    # 12. CARGA DE IMAGEN DE REFERENCIA
    # ==========================================================
    
    ruta_imagen = "esquema_turbina.jpg"
    imagen_generada = None
    
    if os.path.exists(ruta_imagen):
        try:
            imagen_generada = Image.open(ruta_imagen)
        except Exception as e:
            procedimiento_md += f"\n\n⚠️ **Error al cargar la imagen:** {str(e)}"
    else:
        procedimiento_md += "\n\nℹ️ **Nota:** No se encontró el archivo 'esquema_turbina.jpg'. Para ver el esquema de dimensiones, coloque esta imagen en el mismo directorio."
    
    return procedimiento_md, imagen_generada