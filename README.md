# Tablero ejecutivo FibraNorte (Streamlit)

Aplicación de visualización para el caso académico FibraNorte. Presenta resultados de optimización por zona, comparación de escenarios, simulación Monte Carlo y pronóstico semanal.

## Ejecutar localmente

1. Instalar Python 3.10 o superior.
2. Abrir una terminal en esta carpeta.
3. Instalar dependencias:

   ```bash
   pip install -r requirements.txt
   ```

4. Ejecutar:

   ```bash
   streamlit run app.py
   ```

## Publicar en Streamlit Community Cloud

1. Crear un repositorio en GitHub.
2. Subir `app.py`, `requirements.txt` y la carpeta `data/`.
3. Entrar a https://share.streamlit.io/ e iniciar sesión con GitHub.
4. Seleccionar **Create app**, el repositorio, la rama y `app.py` como archivo principal.
5. Pulsar **Deploy**. Al terminar, copiar el enlace público que genera Streamlit.

## Datos incluidos

- `resultados_detallados_optimizacion.csv`
- `resumen_monte_carlo.csv`
- `comparacion_costos_monte_carlo.csv`
- `pronostico_fibranorte_semana_siguiente.csv`

Los datos son resultados exportados desde Google Colab. El caso FibraNorte es académico y utiliza datos sintéticos.
