# Ciencia del futbolista - Equipo perfecto

App en Streamlit que arma el mejor equipo de futbol de la historia combinando
atributos fisicos (altura, velocidad, resistencia, fuerza, agilidad) con la
evidencia cientifica sobre las exigencias de cada demarcacion.

## Paginas

- **Equipo perfecto**: elige formacion (4-3-3, 4-4-2, 4-2-3-1, 3-5-2), filtra por
  epocas y pondera cada atributo. La app selecciona el mejor once disponible y lo
  dibuja sobre un campo, puntuando la altura de cada jugador contra el ideal
  cientifico de su demarcacion.
- **Ciencia del futbolista**: requisitos fisicos por posicion (altura ideal,
  VO2max, sprint maximo) con citas de la literatura (Stolen 2005, Bangsbo 2006,
  Faude 2012, Reilly 2000, Mohr 2003, Ekstrand 2011, Haugen 2014).
- **Base de jugadores**: 50 jugadores legendarios con ficha y atributos estimados.

Nota: los ratings de 0 a 100 son estimaciones basadas en rasgos documentados de
cada jugador, no mediciones directas.

## Ejecutar en local

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Desplegar en Streamlit Community Cloud

1. Sube este repositorio a GitHub.
2. En [share.streamlit.io](https://share.streamlit.io), crea una nueva app.
3. Selecciona este repositorio, la rama `main` y el archivo principal `app.py`.
4. Despliega. No requiere secrets ni variables de entorno.
