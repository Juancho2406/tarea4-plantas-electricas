# Plantas eléctricas del mundo: contar plantas no es lo mismo que sumar potencia

Dashboard de la Tarea 4 del curso Programación para el análisis de datos (203008069), Universidad Nacional Abierta y a Distancia.

![Dashboard funcionando](captura-dashboard.png)

**Código:** https://github.com/Juancho2406/tarea4-plantas-electricas

**Dashboard publicado:** el repositorio está listo. La dirección de Streamlit Community Cloud se agrega aquí en cuanto quede el despliegue (Create app, repositorio `tarea4-plantas-electricas`, rama `main`, archivo `app.py`).

## De qué trata

El proyecto comunica el análisis exploratorio de la Tarea 3 a alguien que no trabaja con estadística. El inventario es el Global Power Plant Database, del World Resources Institute: una fila por planta, con el combustible, la potencia en megavatios, el país y, cuando existe, el año en que empezó a funcionar y la energía generada.

Se eligió este archivo porque el Dataset A del grupo ya estaba reservado. Tiene combustible, potencia, fecha y coordenadas, que es lo que el análisis necesitaba para comparar tipos de planta, ver el cambio en el tiempo y ubicar las centrales.

La aplicación no recalcula otro estudio. Muestra el mismo inventario y la misma comparación entre las plantas de 1992-2007 y las de 2014-2018. Los filtros de la izquierda sirven para recorrer una parte del inventario. La comparación entre épocas queda fija, para que el texto no cambie al mover un control.

## Hallazgos

- Hay 34.936 plantas y cerca de 5.707 GW de potencia. La planta típica es pequeña (mediana de unos 17 MW) y la media es 163 MW, porque unas pocas centrales son enormes.
- La solar es el tipo con más plantas y solo aporta cerca del 3 % de la potencia. El carbón, con muchas menos plantas, concentra cerca del 34 %.
- La mitad de las plantas no trae año de entrada. Entre las que sí lo traen, la media baja de 306 MW en 1992-2007 a 126 MW en 2014-2018.
- Esa baja no es un encogimiento del carbón. La planta de carbón del medio sigue alrededor de 650 a 700 MW. Cambia la mezcla: solar y eólica pasan a ser la mayoría de las plantas nuevas.
- La energía de 2016 y la de 2017 se parecen porque es la misma planta dos años seguidos, no porque un año cause el otro.

## Cómo ejecutarlo en este computador

1. Tener Python 3.10 o superior.
2. Abrir una terminal en esta carpeta.
3. Crear un entorno e instalar las librerías:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

4. Arrancar el dashboard:

```bash
streamlit run app.py
```

5. Abrir la dirección que muestra la terminal, normalmente http://localhost:8501.

El archivo `global_power_plant_database.csv` ya está en la carpeta. Si faltara, se descarga del repositorio público del World Resources Institute: https://github.com/wri/global-power-plant-database

## Autor

Juan David Saavedra Reyes  
Grupo 42  
Programación para el análisis de datos (203008069)  
Universidad Nacional Abierta y a Distancia — UNAD  
6 de diciembre de 2026
