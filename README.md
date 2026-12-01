# ⚽ Ciencia del Futbolista Pro

> Plataforma de análisis deportivo basada en evidencia científica para entrenadores que quieren tomar decisiones con datos.

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://share.streamlit.io)
![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)

---

## 🎯 ¿Qué es esto?

**Ciencia del Futbolista Pro** combina la literatura científica sobre fisiología del fútbol con visualización de datos interactiva. Permite a entrenadores y analistas deportivos:

- Construir el mejor once posible basado en atributos físicos medibles
- Analizar el perfil físico de su propio equipo frente al ideal científico por posición
- Detectar déficits individuales y recibir recomendaciones de ejercicios específicos
- Exportar informes en PDF listos para presentar

Los ratings (0–100) son estimaciones basadas en rasgos documentados públicamente, no mediciones de laboratorio.

---

## 🖥️ Páginas

| Página | Descripción |
|--------|-------------|
| 📊 **Dashboard** | KPIs globales, distribución de atributos, ranking interactivo y jugador del día |
| 🏆 **Equipo Perfecto** | Arma el mejor once histórico eligiendo formación, época y ponderación de atributos |
| 🔬 **Ciencia del Futbolista** | Perfil físico ideal por posición con heatmaps, radares y referencias científicas |
| ⚔️ **Duelo de Jugadores** | Compara hasta 3 jugadores en un radar superpuesto |
| 📋 **Mi Equipo** | Sube tu CSV, analiza gaps vs. ideal y exporta informe PDF |
| 💪 **Plan de Mejora** | Déficits por atributo → ejercicios específicos por posición |
| 🗂️ **Base de Jugadores** | 54 jugadores legendarios con ficha completa y atributos |

---

## 📐 Evidencia científica utilizada

| Autor | Año | Hallazgo clave |
|-------|-----|----------------|
| Stolen et al. | 2005 | Demandas fisiológicas generales del fútbol |
| Bangsbo et al. | 2006 | Metabolismo energético en competición |
| Faude et al. | 2012 | Sprints y acciones decisivas |
| Reilly et al. | 2000 | Perfil antropométrico por posición |
| Mohr et al. | 2003 | Distancia e intensidad por demarcación |
| Ekstrand et al. | 2011 | Epidemiología de lesiones |
| Haugen et al. | 2014 | Velocidad máxima en fútbol profesional |

---

## 🚀 Ejecutar en local

```bash
git clone https://github.com/AngelTroncoso/Ciencia-del-futbolista.git
cd Ciencia-del-futbolista
pip install -r requirements.txt
streamlit run app.py
```

Abre `http://localhost:8501` en tu navegador.

---

## ☁️ Desplegar en Streamlit Community Cloud

1. Haz fork o usa este repositorio directamente.
2. Ve a [share.streamlit.io](https://share.streamlit.io) e inicia sesión con GitHub.
3. Clic en **New app** → selecciona este repositorio, rama `main`, archivo `app.py`.
4. Clic en **Deploy**. No requiere secrets ni variables de entorno.

---

## 📂 Estructura del proyecto

```
├── app.py                  # Entrada principal
├── app_pages/
│   ├── dashboard.py        # Dashboard con KPIs y rankings
│   ├── ciencia.py          # Ciencia del futbolista
│   ├── duelo.py            # Comparador de jugadores
│   ├── equipo.py           # Constructor del equipo perfecto
│   ├── jugadores.py        # Base de jugadores
│   ├── mi_equipo.py        # Análisis del equipo propio
│   └── plan_mejora.py      # Recomendaciones de ejercicios
├── utils/
│   ├── data.py             # Base de datos de jugadores
│   ├── engine.py           # Motor de selección y perfiles ideales
│   ├── geo.py              # Utilidades geográficas
│   ├── i18n.py             # Internacionalización (ES/EN)
│   ├── pdf_export.py       # Generación de informes PDF
│   ├── players.py          # Helpers de jugadores
│   ├── stats.py            # Estadísticas y métricas
│   └── styles.py           # CSS personalizado
├── .streamlit/
│   └── config.toml         # Tema oscuro profesional
└── requirements.txt
```

---

## 🛠️ Stack tecnológico

- **[Streamlit](https://streamlit.io)** — interfaz web interactiva
- **[Plotly](https://plotly.com/python/)** — visualizaciones interactivas (radar, violin, heatmap, bar)
- **[fpdf2](https://py-pdf.github.io/fpdf2/)** — generación de informes PDF
- **[Pandas](https://pandas.pydata.org)** — manipulación de datos
- **[Matplotlib](https://matplotlib.org)** — campo de fútbol y gráficos estáticos

---

## 👤 Autor

**Ángel Troncoso**  
Analista de datos deportivos | Ciencia del rendimiento físico

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Conectar-0A66C2?logo=linkedin)](https://www.linkedin.com/in/angeltroncoso)
[![GitHub](https://img.shields.io/badge/GitHub-AngelTroncoso-181717?logo=github)](https://github.com/AngelTroncoso)

---

*Los ratings de 0 a 100 son estimaciones basadas en rasgos documentados de cada jugador, no mediciones directas de laboratorio.*
