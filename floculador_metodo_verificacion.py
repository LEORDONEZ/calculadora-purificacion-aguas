import streamlit as st
import math
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, Rectangle
import numpy as np

def verificar_rangos_autores(parametro, valor, unidad=""):
    """Retorna un diccionario con los rangos de cada autor y si cumple o no."""
    rangos = {}
    
    if parametro == "G":
        rangos = {
            "Smethurst": (20, 100),
            "Arboleda": (10, 100),
            "AWWA": (5, 100),
            "Kawamura": (10, 50)
        }
    elif parametro == "Gt":
        rangos = {
            "Smethurst": (20000, 150000),
            "AWWA": (30000, 150000),
            "Kawamura": (30000, float('inf'))
        }
    elif parametro == "t_min":
        rangos = {
            "Smethurst": (10, 60),
            "Arboleda": (15, 20),
            "INSFOAPAL": (15, 60),
            "Hardenbergh & Rohde": (20, 50),
            "Fair & Geyer": (10, 90),
            "AWWA": (10, 60),
            "Kawamura": (30, 45)
        }
    elif parametro == "velocidad":
        rangos = {
            "Smethurst": (0.15, 0.5),
            "Arboleda": (0.10, 0.60),
            "INSFOAPAL": (0.15, 0.45),
            "Hardenbergh & Rohde": (0.15, 0.45),
            "Fair & Geyer": (0.1, 0.9),
            "AWWA": (0.09, 0.30),
            "Kawamura": (0, 0.9)
        }
    elif parametro == "perdida_energia":
        rangos = {
            "Smethurst": (0.15, 0.5),
            "Fair & Geyer": (0.3, 0.9)
        }
    elif parametro == "altura_minima":
        rangos = {
            "INSFOAPAL": (0.90, float('inf')),
            "Hardenbergh & Rohde": (0.90, float('inf'))
        }
    elif parametro == "separacion_tabiques":
        rangos = {
            "INSFOAPAL": (0.45, float('inf')),
            "Hardenbergh & Rohde": (0.45, float('inf'))
        }
    elif parametro == "distancia_pared":
        rangos = {
            "Hardenbergh & Rohde": (0.60, float('inf'))
        }
    elif parametro == "numero_etapas":
        rangos = {
            "Kawamura": (6, 10)
        }
    
    resultados = {}
    for autor, (min_val, max_val) in rangos.items():
        if max_val == float('inf'):
            cumple = valor >= min_val
            texto_rango = f">= {min_val}"
        else:
            cumple = min_val <= valor <= max_val
            texto_rango = f"{min_val} - {max_val}"
        resultados[autor] = {
            "rango": texto_rango,
            "cumple": cumple,
            "valor": valor
        }
    return resultados

def generar_diagrama_floculador(W_total, L_camara, N_canales, ancho_canal, espacio_libre, gradientes, n_secciones):
    """
    Genera un diagrama técnico 2D del floculador con los valores calculados
    """
    # Crear figura y ejes
    fig, ax = plt.subplots(1, 1, figsize=(14, 10))
    
    # Configurar estilo de dibujo técnico
    ax.set_facecolor('white')
    ax.grid(False)
    
    # Dimensiones del tanque total
    ancho_total = W_total
    largo_total = L_camara
    
    # Calcular ancho de cada cámara
    ancho_camara = ancho_total / n_secciones
    
    # Dibujar el rectángulo principal del tanque
    tanque = Rectangle((0, 0), largo_total, ancho_total, 
                       fill=False, edgecolor='black', linewidth=2)
    ax.add_patch(tanque)
    
    # Dibujar divisiones entre cámaras
    for i in range(1, n_secciones):
        x_div = 0
        y_div = i * ancho_camara
        ax.axhline(y=y_div, color='black', linewidth=2, linestyle='-')
    
    # Determinar número de pantallas por cámara basado en la relación de espaciamiento
    # Usamos los gradientes como proxy para la densidad de pantallas
    pantallas_por_camara = []
    
    for i, G in enumerate(gradientes):
        # Relación inversa: mayor G = más pantallas (menor espaciamiento)
        # Normalizamos entre 5 y 30 pantallas
        if G >= 70:
            n_pantallas = 28
        elif G >= 40:
            n_pantallas = 19
        elif G >= 20:
            n_pantallas = 12
        else:
            n_pantallas = 8
        
        # Ajustar según el ancho disponible
        max_posibles = int(ancho_camara / 0.3)  # máximo asumiendo 0.3m mínimo
        n_pantallas = min(n_pantallas, max_posibles)
        pantallas_por_camara.append(n_pantallas)
    
    # Dibujar cámaras y pantallas
    for i in range(n_secciones):
        # Posición Y de la cámara
        y_inicio = i * ancho_camara
        y_fin = (i + 1) * ancho_camara
        
        # Altura de la cámara
        altura_camara = ancho_camara
        
        # Número de pantallas en esta cámara
        n_pantallas = pantallas_por_camara[i]
        
        if n_pantallas > 0:
            # Espaciamiento entre pantallas
            spacing = altura_camara / (n_pantallas + 1)
            
            # Dibujar pantallas alternadas
            for j in range(n_pantallas):
                # Posición Y de la pantalla
                y_pantalla = y_inicio + (j + 1) * spacing
                
                # Alternar la longitud de la pantalla (entrantes desde izquierda o derecha)
                if j % 2 == 0:  # Pantalla desde la izquierda
                    x_start = 0
                    x_end = largo_total * 0.85  # 85% del largo total
                else:  # Pantalla desde la derecha
                    x_start = largo_total * 0.15  # 15% del largo total
                    x_end = largo_total
                
                # Dibujar línea de la pantalla
                ax.plot([x_start, x_end], [y_pantalla, y_pantalla], 
                       'k-', linewidth=1.5)
        
        # Etiqueta de la cámara con G y número de pantallas
        ax.text(largo_total / 2, y_inicio + altura_camara / 2, 
               f'Cámara {i+1}\nG = {gradientes[i]} s⁻¹\nN = {n_pantallas} pantallas',
               ha='center', va='center', fontsize=9, 
               bbox=dict(boxstyle='round', facecolor='lightgray', alpha=0.7))
    
    # Dibujar flechas de flujo (serpentín)
    # Flecha de entrada
    ax.annotate('', xy=(0, ancho_total), xytext=(-0.5, ancho_total),
                arrowprops=dict(arrowstyle='->', lw=2, color='blue'))
    ax.text(-1.2, ancho_total + 0.2, 'AGUA CRUDA', 
           ha='center', va='bottom', fontsize=10, fontweight='bold', color='blue')
    
    # Flechas de salida
    ax.annotate('', xy=(largo_total, 0), xytext=(largo_total + 0.5, 0),
                arrowprops=dict(arrowstyle='->', lw=2, color='green'))
    ax.text(largo_total + 1.2, 0, 'SEDIMENTACIÓN', 
           ha='center', va='center', fontsize=10, fontweight='bold', color='green')
    
    # Dibujar flechas serpentín dentro de cada cámara
    for i in range(n_secciones):
        y_centro = i * ancho_camara + ancho_camara / 2
        
        if i == 0:
            # Primera cámara: flujo descendente
            for j in range(3):
                y_flecha = y_centro - ancho_camara/4 + j * ancho_camara/4
                ax.annotate('', xy=(largo_total * 0.9, y_flecha), 
                           xytext=(largo_total * 0.1, y_flecha),
                           arrowprops=dict(arrowstyle='->', lw=1, color='gray', alpha=0.5))
        else:
            # Cámaras siguientes: flujo ascendente
            for j in range(3):
                y_flecha = y_centro + ancho_camara/4 - j * ancho_camara/4
                ax.annotate('', xy=(largo_total * 0.1, y_flecha), 
                           xytext=(largo_total * 0.9, y_flecha),
                           arrowprops=dict(arrowstyle='->', lw=1, color='gray', alpha=0.5))
    
    # Agregar dimensiones
    # Dimensión horizontal
    ax.annotate('', xy=(0, -0.2), xytext=(largo_total, -0.2),
                arrowprops=dict(arrowstyle='<->', lw=1, color='black'))
    ax.text(largo_total / 2, -0.5, f'L = {largo_total} m', 
           ha='center', va='top', fontsize=9)
    
    # Dimensión vertical
    ax.annotate('', xy=(-0.3, 0), xytext=(-0.3, ancho_total),
                arrowprops=dict(arrowstyle='<->', lw=1, color='black'))
    ax.text(-0.8, ancho_total / 2, f'W = {ancho_total:.2f} m', 
           ha='center', va='center', fontsize=9, rotation=90)
    
    # Agregar escala gráfica
    escala_x = largo_total / 5
    ax.plot([largo_total - escala_x, largo_total], [-0.8, -0.8], 'k-', linewidth=2)
    ax.plot([largo_total - escala_x, largo_total - escala_x], [-0.75, -0.85], 'k-', linewidth=1)
    ax.plot([largo_total, largo_total], [-0.75, -0.85], 'k-', linewidth=1)
    ax.text(largo_total - escala_x/2, -1.0, f'{escala_x:.1f} m', 
           ha='center', va='top', fontsize=8)
    
    # Configurar ejes
    ax.set_xlim(-2, largo_total + 2)
    ax.set_ylim(-1.5, ancho_total + 1)
    ax.set_aspect('equal')
    ax.axis('off')
    
    # Título
    ax.set_title('DIAGRAMA TÉCNICO - FLOCULADOR HIDRÁULICO HORIZONTAL\nVista en Planta', 
                fontsize=14, fontweight='bold', pad=20)
    
    # Información técnica en la parte inferior
    info_text = f"""DIMENSIONES PRINCIPALES:
• Longitud total: {largo_total} m
• Ancho total: {ancho_total:.2f} m
• Número de cámaras: {n_secciones}
• Espaciamiento entre pantallas: {ancho_canal:.3f} m
• Distancia a pared: {espacio_libre:.3f} m
• Gradientes: {', '.join([f'G{i+1}={g}' for i,g in enumerate(gradientes)])}
    """
    
    ax.text(0, -1.2, info_text, transform=ax.transData,
           fontsize=8, verticalalignment='top',
           bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
    
    plt.tight_layout()
    return fig

def calcular_floculador_hidraulico():
    """
    Función principal que muestra la interfaz y realiza los cálculos
    del floculador hidráulico horizontal
    """
    
    st.title("🧪 Diseño de Cámara de Floculación Hidráulica")
    st.markdown("**Flujo horizontal - Método de Romero Rojas**")
    st.markdown("---")
    
    # ============================================
    # ENTRADA DE DATOS POR EL USUARIO
    # ============================================
    st.header("📥 Datos de Entrada")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Parámetros hidráulicos:**")
        
        # Caudal
        Q_val = st.number_input("Caudal (Q)", value=10000.0, step=500.0, key="q_floc")
        Q_unit = st.selectbox("Unidad del caudal", ["m³/d", "L/s", "m³/s"], key="q_unit_floc")
        
        # Gradiente y tiempo
        G = st.number_input("Gradiente de velocidad (G) [s⁻¹]", value=50.0, step=5.0, key="g_floc")
        t_min = st.number_input("Tiempo de retención (t) [minutos]", value=7.0, step=1.0, key="t_floc")
        
        # Viscosidad
        st.markdown("**Viscosidad dinámica (μ):**")
        opcion_visc = st.radio("Método:", ["Calcular por temperatura", "Ingresar manualmente"], key="visc_opc")
        
        temp = 20.0
        mu_input = 1.14e-3
        
        if opcion_visc == "Calcular por temperatura":
            temp = st.number_input("Temperatura del agua [°C]", value=20.0, step=1.0, key="temp_floc")
            mu_calculada = 0.001779 / (1 + 0.03368 * temp + 0.000221 * (temp ** 2))
            st.caption(f"μ calculado: {mu_calculada:.6f} Pa·s")
        else:
            mu_input = st.number_input("Viscosidad (μ) [Pa·s]", value=1.14e-3, format="%.6f", key="mu_floc")
    
    with col2:
        st.markdown("**Parámetros geométricos:**")
        
        n_manning = st.number_input("Coeficiente de Manning (n)", value=0.013, step=0.001, format="%.4f", key="n_floc")
        L_camara = st.number_input("Longitud de la cámara (L) [m]", value=10.0, step=1.0, key="l_camara")
        profundidad = st.number_input("Profundidad asumida (H) [m]", value=1.0, step=0.1, key="prof_floc")
        v_asumida = st.number_input("Velocidad de flujo asumida (v) [m/s]", value=0.20, step=0.01, key="v_floc")
        
        # Número de secciones (cámaras)
        n_secciones = st.number_input("Número de cámaras (secciones)", value=3, min_value=1, max_value=6, step=1, key="n_secciones")
    
    st.markdown("---")
    
    # Botón para calcular
    if st.button("🚀 Calcular Floculador Hidráulico", type="primary", use_container_width=True):
        
        # ============================================
        # CONVERSIONES INICIALES
        # ============================================
        # Convertir caudal a m³/s
        if Q_unit == "m³/d":
            Q_m3s = Q_val / 86400.0
            Q_m3d = Q_val
            Q_Ls = Q_m3s * 1000
        elif Q_unit == "L/s":
            Q_m3s = Q_val / 1000.0
            Q_m3d = Q_m3s * 86400
            Q_Ls = Q_val
        else:  # m³/s
            Q_m3s = Q_val
            Q_m3d = Q_m3s * 86400
            Q_Ls = Q_m3s * 1000
        
        # Calcular viscosidad
        if opcion_visc == "Calcular por temperatura":
            mu = 0.001779 / (1 + 0.03368 * temp + 0.000221 * (temp ** 2))
        else:
            mu = mu_input
        
        gamma = 9800  # peso específico del agua (N/m³)
        t_seg = t_min * 60  # tiempo en segundos
        
        st.markdown("---")
        
        # ============================================
        # VALIDACIÓN CON AUTORES (PARÁMETROS INICIALES)
        # ============================================
        st.header("📚 Verificación con Recomendaciones de Autores")
        
        col_aut1, col_aut2, col_aut3 = st.columns(3)
        
        with col_aut1:
            st.markdown("**⏱️ Tiempo de floculación (t)**")
            t_resultados = verificar_rangos_autores("t_min", t_min)
            for autor, info in t_resultados.items():
                if info["cumple"]:
                    st.success(f"✅ {autor}: {info['valor']} min → [{info['rango']}]")
                else:
                    st.warning(f"⚠️ {autor}: {info['valor']} min → [{info['rango']}]")
        
        with col_aut2:
            st.markdown("**🔄 Gradiente de velocidad (G)**")
            g_resultados = verificar_rangos_autores("G", G)
            for autor, info in g_resultados.items():
                if info["cumple"]:
                    st.success(f"✅ {autor}: {info['valor']} s⁻¹ → [{info['rango']}]")
                else:
                    st.warning(f"⚠️ {autor}: {info['valor']} s⁻¹ → [{info['rango']}]")
        
        with col_aut3:
            st.markdown("**🚀 Velocidad de flujo (v)**")
            v_resultados = verificar_rangos_autores("velocidad", v_asumida)
            for autor, info in v_resultados.items():
                if info["cumple"]:
                    st.success(f"✅ {autor}: {info['valor']} m/s → [{info['rango']}]")
                else:
                    st.warning(f"⚠️ {autor}: {info['valor']} m/s → [{info['rango']}]")
        
        # Verificar altura
        st.markdown("**📏 Altura de flujo (H)**")
        h_resultados = verificar_rangos_autores("altura_minima", profundidad)
        for autor, info in h_resultados.items():
            if info["cumple"]:
                st.success(f"✅ {autor}: H = {info['valor']:.2f} m → mínimo {info['rango']}")
            else:
                st.error(f"❌ {autor}: H = {info['valor']:.2f} m → debe ser ≥ {info['rango']}")
        
        st.markdown("---")
        
        # ============================================
        # CÁLCULOS PASO A PASO
        # ============================================
        st.header("📐 Desarrollo del Diseño (Paso a Paso)")
        
        # 1. Volumen de la cámara de floculación
        st.subheader("1️⃣ Volumen de la cámara de floculación")
        st.latex(r"V = Q \cdot t")
        
        V = Q_m3s * t_seg
        
        st.write(f"**Cálculo:**")
        st.write(f"$V = {Q_m3s:.4f} \\times {t_seg} = {V:.2f} \\text{{ m}}^3$")
        st.info(f"✅ **Volumen requerido: {V:.2f} m³**")
        
        # 2. Dimensiones generales (Ancho)
        st.subheader("2️⃣ Dimensiones generales (Ancho)")
        st.latex(r"W = \frac{V}{H \cdot L}")
        
        W = V / (profundidad * L_camara)
        W_redondeado = math.ceil(W * 10) / 10
        
        st.write(f"**Cálculo:**")
        st.write(f"$W = \\frac{{{V:.2f}}}{{{profundidad} \\times {L_camara}}} = {W:.3f} \\text{{ m}}$")
        st.write(f"**Ancho adoptado:** ${W_redondeado:.1f} \\text{{ m}}$")
        st.info(f"✅ **Ancho total: {W_redondeado:.1f} m**")
        
        # 3. Área de la sección transversal y dimensiones del canal
        st.subheader("3️⃣ Área de la sección transversal y dimensiones del canal")
        st.latex(r"a = \frac{Q}{v}")
        
        a_seccion = Q_m3s / v_asumida
        ancho_canal = a_seccion / profundidad
        espacio_libre = 1.5 * ancho_canal
        
        st.write(f"**Cálculo:**")
        st.write(f"$a = \\frac{{{Q_m3s:.4f}}}{{{v_asumida}}} = {a_seccion:.4f} \\text{{ m}}^2$")
        st.write(f"**Ancho de cada canal:** {ancho_canal:.3f} m")
        st.write(f"**Espacio libre entre tabique y pared:** $1.5 \\times {ancho_canal:.3f} = {espacio_libre:.3f} \\text{{ m}}$")
        
        # Verificar separación mínima entre tabiques
        sep_verif = verificar_rangos_autores("separacion_tabiques", ancho_canal)
        for autor, info in sep_verif.items():
            if info["cumple"]:
                st.success(f"✅ {autor}: e = {ancho_canal:.3f} m ≥ {info['rango']}")
            else:
                st.error(f"❌ {autor}: e = {ancho_canal:.3f} m debe ser ≥ {info['rango']}")
        
        # Verificar distancia a la pared
        dist_verif = verificar_rangos_autores("distancia_pared", espacio_libre)
        for autor, info in dist_verif.items():
            if info["cumple"]:
                st.success(f"✅ {autor}: 1.5e = {espacio_libre:.3f} m ≥ {info['rango']}")
            else:
                st.error(f"❌ {autor}: 1.5e = {espacio_libre:.3f} m debe ser ≥ {info['rango']}")
        
        # Relación profundidad/separación (recomendación Hardenbergh)
        if ancho_canal > 0:
            relacion_H_e = profundidad / ancho_canal
            if 2 <= relacion_H_e <= 3:
                st.success(f"✅ Profundidad/separación = {relacion_H_e:.2f} (ideal 2-3 según Hardenbergh & Rohde)")
            else:
                st.warning(f"⚠️ Profundidad/separación = {relacion_H_e:.2f} (ideal 2-3 según Hardenbergh & Rohde)")
        
        st.info(f"✅ **Ancho de canal: {ancho_canal:.3f} m | Espacio libre: {espacio_libre:.3f} m**")
        
        # 4. Longitud total de flujo
        st.subheader("4️⃣ Longitud total de flujo")
        st.latex(r"L = v \cdot t")
        
        L_flujo = v_asumida * t_seg
        
        st.write(f"**Cálculo:**")
        st.write(f"$L = {v_asumida} \\times {t_seg} = {L_flujo:.1f} \\text{{ m}}$")
        st.info(f"✅ **Longitud total de flujo: {L_flujo:.1f} m**")
        
        # 5. Longitud efectiva de cada canal
        st.subheader("5️⃣ Longitud efectiva de cada canal")
        
        l_efectiva = W_redondeado - espacio_libre
        if l_efectiva <= 0:
            st.error("❌ Error: El espacio libre es mayor que el ancho total. Ajuste la profundidad o el ancho.")
            l_efectiva = 0.1  # valor mínimo para evitar división por cero
        
        st.write(f"**Cálculo:**")
        st.write(f"$l = {W_redondeado:.1f} - {espacio_libre:.3f} = {l_efectiva:.3f} \\text{{ m}}$")
        st.info(f"✅ **Longitud efectiva por canal: {l_efectiva:.3f} m**")
        
        # 6. Número requerido de canales
        st.subheader("6️⃣ Número requerido de canales")
        st.latex(r"N = \frac{L}{l}")
        
        N_canales = int(math.ceil(L_flujo / l_efectiva))
        
        st.write(f"**Cálculo:**")
        st.write(f"$N = \\frac{{{L_flujo:.1f}}}{{{l_efectiva:.3f}}} = {L_flujo / l_efectiva:.1f} \\approx {N_canales}$ canales")
        
        # Verificar número de etapas según Kawamura
        etapas_verif = verificar_rangos_autores("numero_etapas", N_canales)
        for autor, info in etapas_verif.items():
            if info["cumple"]:
                st.success(f"✅ {autor}: {N_canales} etapas → dentro de {info['rango']}")
            else:
                st.warning(f"⚠️ {autor}: {N_canales} etapas → recomendado {info['rango']}")
        
        st.info(f"✅ **Número de canales: {N_canales}**")
        
        # 7. Gradientes por cámara (distribución)
        st.subheader("7️⃣ Distribución de gradientes por cámara")
        
        # Generar gradientes decrecientes para cada cámara
        gradientes_camaras = []
        for i in range(n_secciones):
            # Gradiente decreciente: primera cámara = G, última = G/5 aproximadamente
            factor = 1 - (i / n_secciones) * 0.8
            G_camara = G * factor
            gradientes_camaras.append(round(G_camara, 1))
        
        for i, G_cam in enumerate(gradientes_camaras):
            st.write(f"**Cámara {i+1}:** G = {G_cam} s⁻¹")
        
        # 8. Pérdida de energía por cámara
        st.subheader("8️⃣ Pérdida de energía por cámara")
        
        h_total = 0
        perdidas_camaras = []
        
        for i, G_cam in enumerate(gradientes_camaras):
            t_camara = t_seg / n_secciones
            h_camara = (G_cam**2 * mu * t_camara) / gamma
            perdidas_camaras.append(h_camara)
            h_total += h_camara
            st.write(f"**Cámara {i+1}:** h = {h_camara:.4f} m")
        
        st.info(f"✅ **Pérdida total de energía: {h_total:.4f} m**")
        
        # Verificar pérdida de energía según autores
        perdida_verif = verificar_rangos_autores("perdida_energia", h_total)
        for autor, info in perdida_verif.items():
            if info["cumple"]:
                st.success(f"✅ {autor}: h total = {h_total:.3f} m → [{info['rango']}]")
            else:
                st.warning(f"⚠️ {autor}: h total = {h_total:.3f} m → [{info['rango']}]")
        
        # 9. Número de Camp (Adimensional)
        st.subheader("9️⃣ Número de Camp (Adimensional)")
        st.latex(r"Gt = G \cdot t")
        
        Gt = G * t_seg
        
        st.write(f"**Cálculo:**")
        st.write(f"$Gt = {G} \\times {t_seg} = {Gt:,.0f}$")
        
        # Verificar Gt según autores
        st.markdown("**Verificación G·t según autores:**")
        gt_resultados = verificar_rangos_autores("Gt", Gt)
        for autor, info in gt_resultados.items():
            if info["cumple"]:
                st.success(f"✅ {autor}: G·t = {info['valor']:,.0f} → {info['rango']}")
            else:
                st.warning(f"⚠️ {autor}: G·t = {info['valor']:,.0f} → fuera de {info['rango']}")
        
        if 20000 <= Gt <= 300000:
            st.success(f"✅ **Gt = {Gt:,.0f}** está dentro del rango recomendado [20,000 - 300,000]")
        else:
            st.warning(f"⚠️ **Gt = {Gt:,.0f}** está fuera del rango óptimo")
        
        # ============================================
        # GENERAR DIAGRAMA
        # ============================================
        st.markdown("---")
        st.header("📐 Diagrama Técnico del Floculador")
        
        try:
            fig = generar_diagrama_floculador(
                W_total=W_redondeado,
                L_camara=L_camara,
                N_canales=N_canales,
                ancho_canal=ancho_canal,
                espacio_libre=espacio_libre,
                gradientes=gradientes_camaras,
                n_secciones=n_secciones
            )
            st.pyplot(fig)
            plt.close(fig)
            st.caption("📐 Vista en planta - Dimensiones en metros | Las pantallas se muestran esquemáticamente")
        except Exception as e:
            st.error(f"❌ Error al generar el diagrama: {str(e)}")
            st.info("💡 Verifica que tengas instalado matplotlib. Si no, ejecuta: pip install matplotlib")
        
        # ============================================
        # RESUMEN FINAL
        # ============================================
        st.markdown("---")
        st.header("📋 Resumen de Resultados")
        
        # Crear tabla de resultados
        resultados = {
            "Parámetro": [
                "Caudal (Q)",
                "Gradiente de velocidad (G)",
                "Tiempo de retención (t)",
                "Volumen de la cámara (V)",
                "Ancho total (W)",
                "Profundidad (H)",
                "Longitud (L)",
                "Número de canales",
                "Ancho de canal",
                "Espacio libre a pared",
                "Velocidad de flujo (v)",
                "Pérdida de energía total",
                "Número de Camp (Gt)"
            ],
            "Valor": [
                f"{Q_m3d:.2f} m³/d ({Q_Ls:.1f} L/s)",
                f"{G} s⁻¹",
                f"{t_min} minutos",
                f"{V:.2f} m³",
                f"{W_redondeado:.2f} m",
                f"{profundidad} m",
                f"{L_camara} m",
                f"{N_canales} canales",
                f"{ancho_canal:.3f} m",
                f"{espacio_libre:.3f} m",
                f"{v_asumida} m/s",
                f"{h_total:.4f} m",
                f"{Gt:,.0f}"
            ]
        }
        
        # Mostrar tabla
        df_resultados = pd.DataFrame(resultados)
        st.table(df_resultados)
        
        # Tabla de verificación de autores
        st.markdown("---")
        st.markdown("### 📊 Resumen de Verificación con Autores")
        
        verif_data = {
            "Autor": ["Smethurst", "Arboleda", "INSFOAPAL", "Hardenbergh & Rohde", "Fair & Geyer", "AWWA", "Kawamura"],
            "G (s⁻¹)": [
                "20-100" if 20 <= G <= 100 else "⚠️",
                "10-100" if 10 <= G <= 100 else "⚠️",
                "-",
                "-",
                "-",
                "5-100" if 5 <= G <= 100 else "⚠️",
                "10-50" if 10 <= G <= 50 else "⚠️"
            ],
            "t (min)": [
                "10-60" if 10 <= t_min <= 60 else "⚠️",
                "15-20" if 15 <= t_min <= 20 else "⚠️",
                "15-60" if 15 <= t_min <= 60 else "⚠️",
                "20-50" if 20 <= t_min <= 50 else "⚠️",
                "10-90" if 10 <= t_min <= 90 else "⚠️",
                "10-60" if 10 <= t_min <= 60 else "⚠️",
                "30-45" if 30 <= t_min <= 45 else "⚠️"
            ],
            "v (m/s)": [
                "0.15-0.5" if 0.15 <= v_asumida <= 0.5 else "⚠️",
                "0.10-0.60" if 0.10 <= v_asumida <= 0.60 else "⚠️",
                "0.15-0.45" if 0.15 <= v_asumida <= 0.45 else "⚠️",
                "0.15-0.45" if 0.15 <= v_asumida <= 0.45 else "⚠️",
                "0.1-0.9" if 0.1 <= v_asumida <= 0.9 else "⚠️",
                "0.09-0.30" if 0.09 <= v_asumida <= 0.30 else "⚠️",
                "<0.9" if v_asumida < 0.9 else "⚠️"
            ],
            "G·t": [
                "20k-150k" if 20000 <= Gt <= 150000 else "⚠️",
                "-",
                "-",
                "-",
                "-",
                "30k-150k" if 30000 <= Gt <= 150000 else "⚠️",
                ">30k" if Gt >= 30000 else "⚠️"
            ]
        }
        
        df_verif = pd.DataFrame(verif_data)
        st.table(df_verif)
        
        st.caption("📖 Diseño basado en Romero Rojas - Floculadores hidráulicos horizontales")
        st.caption("📚 Referencias: Smethurst, Arboleda, INSFOAPAL, Hardenbergh & Rohde, Fair & Geyer, AWWA, Kawamura")


# Esta es la función que espera tu app.py
def calcular_floculador_verificacion():
    """Wrapper para mantener compatibilidad con app.py"""
    calcular_floculador_hidraulico()


# Punto de entrada principal
if __name__ == "__main__":
    calcular_floculador_hidraulico()