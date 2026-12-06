"""Dashboard de la Tarea 4.

Extiende el EDA de la Tarea 3 sobre el Global Power Plant Database.
Los filtros cambian la exploración y los gráficos. La comparación entre
épocas se calcula una sola vez, con la misma regla de la Tarea 3, para
que el texto no cambie al mover un filtro.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import streamlit as st
from scipy import stats

st.set_page_config(
    page_title="Plantas eléctricas del mundo",
    layout="wide",
    page_icon="⚡",
)

sns.set_theme(style="whitegrid")

PERIODOS = ["1950-1991", "1992-2007", "2008-2013", "2014-2018"]
COMBUSTIBLES_CAJA = ["Solar", "Wind", "Hydro", "Gas", "Coal", "Nuclear"]


@st.cache_data
def cargar_datos():
    """Lee el inventario. En la nube el CSV viaja junto a app.py."""
    ruta = Path(__file__).parent / "global_power_plant_database.csv"
    return pd.read_csv(ruta, low_memory=False)


def periodo(anio):
    """Cortes de la Tarea 3: cuartiles del año y la entrada de solar y eólica."""
    if anio <= 1991:
        return "1950-1991"
    if anio <= 2007:
        return "1992-2007"
    if anio <= 2013:
        return "2008-2013"
    return "2014-2018"


@st.cache_data
def resultado_de_la_tarea_3(tabla):
    """Repite la prueba t de la Tarea 3. No depende de los filtros."""
    con_anio = tabla[tabla["commissioning_year"].between(1950, 2018)].copy()
    con_anio["periodo"] = con_anio["commissioning_year"].map(periodo)
    antes = con_anio.loc[con_anio["periodo"] == "1992-2007", "capacity_mw"]
    despues = con_anio.loc[con_anio["periodo"] == "2014-2018", "capacity_mw"]
    prueba = stats.ttest_ind(antes, despues, equal_var=True)
    carbon_antes = con_anio.loc[
        (con_anio["periodo"] == "1992-2007") & (con_anio["primary_fuel"] == "Coal"),
        "capacity_mw",
    ]
    carbon_despues = con_anio.loc[
        (con_anio["periodo"] == "2014-2018") & (con_anio["primary_fuel"] == "Coal"),
        "capacity_mw",
    ]
    renovable = con_anio["primary_fuel"].isin(["Solar", "Wind"])
    parte = con_anio.assign(renovable=renovable).groupby("periodo")["renovable"].mean()
    return {
        "n_con_anio": int(len(con_anio)),
        "n_antes": int(len(antes)),
        "n_despues": int(len(despues)),
        "media_antes": float(antes.mean()),
        "media_despues": float(despues.mean()),
        "mediana_antes": float(antes.median()),
        "mediana_despues": float(despues.median()),
        "t": float(prueba.statistic),
        "p": float(prueba.pvalue),
        "carbon_antes": float(carbon_antes.median()),
        "carbon_despues": float(carbon_despues.median()),
        "solar_viento_reciente": float(parte.loc["2014-2018"]),
        "solar_viento_antiguo": float(parte.loc["1950-1991"]),
    }


def nombre_combustible(codigo):
    nombres = {
        "Solar": "Solar",
        "Wind": "Eólica",
        "Hydro": "Hidroeléctrica",
        "Gas": "Gas",
        "Coal": "Carbón",
        "Oil": "Petróleo",
        "Nuclear": "Nuclear",
        "Biomass": "Biomasa",
        "Waste": "Residuos",
        "Geothermal": "Geotermia",
        "Storage": "Almacenamiento",
        "Other": "Otras",
        "Cogeneration": "Cogeneración",
        "Petcoke": "Coque",
        "Wave and Tidal": "Olas y mareas",
    }
    return nombres.get(codigo, codigo)


plantas = cargar_datos()
estudio = resultado_de_la_tarea_3(plantas)

st.title("Qué tipo de plantas eléctricas hay en el mundo, y qué tan grandes son")
st.caption(
    "Global Power Plant Database, World Resources Institute. "
    "El mismo inventario y las mismas conclusiones de la Tarea 3."
)

with st.sidebar:
    st.header("Filtros")
    st.write("Sirven para mirar una parte del inventario. No cambian la comparación entre épocas.")
    opciones = ["Todas"] + sorted(plantas["primary_fuel"].unique())
    combustible = st.selectbox(
        "Tipo de planta",
        opciones,
        format_func=lambda valor: "Todas" if valor == "Todas" else nombre_combustible(valor),
    )
    minimo = float(plantas["capacity_mw"].min())
    maximo = float(plantas["capacity_mw"].max())
    rango = st.slider(
        "Capacidad de la planta, en megavatios",
        min_value=minimo,
        max_value=maximo,
        value=(minimo, maximo),
    )

vista = plantas[plantas["capacity_mw"].between(rango[0], rango[1])]
if combustible != "Todas":
    vista = vista[vista["primary_fuel"] == combustible]

if vista.empty:
    st.warning("Con esos filtros no queda ninguna planta. Amplía el rango de capacidad o elige Todas.")
    st.stop()

st.header("Exploración de datos")
st.write(
    "Cada fila es una planta. La capacidad es la potencia que puede entregar, "
    "medida en megavatios (MW). Un megavatio alcanza, en cifras gruesas, para unos mil hogares."
)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Plantas en esta vista", f"{len(vista):,}".replace(",", "."))
col2.metric("Capacidad media", f"{vista['capacity_mw'].mean():,.0f} MW".replace(",", "."))
col3.metric("Desviación estándar", f"{vista['capacity_mw'].std():,.0f} MW".replace(",", "."))
col4.metric("Capacidad total", f"{vista['capacity_mw'].sum() / 1000:,.0f} GW".replace(",", "."))

st.caption(
    "La media es el promedio. La desviación estándar dice qué tan distintas son las plantas "
    "entre sí: aquí es alta porque unas pocas presas y centrales son enormes y la mayoría son pequeñas."
)

tabla = vista[
    ["name", "country_long", "primary_fuel", "capacity_mw", "commissioning_year"]
].rename(
    columns={
        "name": "Planta",
        "country_long": "País",
        "primary_fuel": "Tipo",
        "capacity_mw": "Capacidad (MW)",
        "commissioning_year": "Año de entrada",
    }
)
tabla["Tipo"] = tabla["Tipo"].map(nombre_combustible)
st.dataframe(tabla, use_container_width=True, height=280)

st.header("Visualizaciones")

izquierda, derecha = st.columns(2)

with izquierda:
    conteo = vista["primary_fuel"].value_counts()
    fig, ax = plt.subplots(figsize=(7, 4.6))
    sns.barplot(
        x=conteo.values,
        y=[nombre_combustible(c) for c in conteo.index],
        color="#1f4e79",
        ax=ax,
    )
    ax.set_title("Cuántas plantas hay de cada tipo")
    ax.set_xlabel("Número de plantas")
    ax.set_ylabel("")
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
    st.caption("Esta barra cuenta plantas, no potencia. Por eso la solar se ve tan alta.")

with derecha:
    caja = vista[vista["primary_fuel"].isin(COMBUSTIBLES_CAJA)]
    if caja.empty:
        st.info("En esta vista no hay plantas de los tipos que se comparan en la caja.")
    else:
        presentes = [c for c in COMBUSTIBLES_CAJA if c in set(caja["primary_fuel"])]
        fig, ax = plt.subplots(figsize=(7, 4.6))
        sns.boxplot(
            data=caja,
            x="primary_fuel",
            y="capacity_mw",
            order=presentes,
            color="#7f9db9",
            ax=ax,
        )
        ax.set_yscale("log")
        ax.set_xticks(range(len(presentes)))
        ax.set_xticklabels([nombre_combustible(c) for c in presentes], rotation=20)
        ax.set_title("Qué tan grande es una planta típica de cada tipo")
        ax.set_xlabel("")
        ax.set_ylabel("Capacidad (MW, escala que abre los valores pequeños)")
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.caption(
            "La escala no es lineal: si lo fuera, una sola presa aplastaría el dibujo. "
            "La raya de cada caja es el tamaño del medio."
        )

puntos = vista.loc[vista["generation_gwh_2017"] >= 0, ["capacity_mw", "generation_gwh_2017"]]
st.subheader("Tamaño de la planta y energía que entregó en 2017")
if len(puntos) < 5:
    st.info("Con este filtro hay muy pocas plantas con energía reportada en 2017.")
else:
    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.scatter(
        puntos["capacity_mw"],
        puntos["generation_gwh_2017"],
        s=10,
        alpha=0.3,
        c="#1f4e79",
        linewidths=0,
    )
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_title("Las plantas más grandes suelen entregar más energía en el año")
    ax.set_xlabel("Capacidad (MW)")
    ax.set_ylabel("Energía generada en 2017 (GWh)")
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
    st.caption(
        "Cada punto es una planta que sí reportó generación en 2017. "
        "Suben juntas porque una planta más grande tiene más potencia para generar. "
        "No generan todas lo mismo: unas trabajan más horas que otras."
    )

st.header("Validación estadística")
st.write(
    "La pregunta de la Tarea 3 fue si las plantas puestas en servicio entre 1992 y 2007 "
    "tienen, en promedio, el mismo tamaño que las puestas en servicio entre 2014 y 2018. "
    "Solo entran las plantas que informan el año, entre 1950 y 2018. "
    f"Son {estudio['n_con_anio']:,} de {len(plantas):,}.".replace(",", ".")
)

c1, c2, c3 = st.columns(3)
c1.metric("Tamaño medio, 1992-2007", f"{estudio['media_antes']:.0f} MW")
c2.metric("Tamaño medio, 2014-2018", f"{estudio['media_despues']:.0f} MW")
c3.metric("Plantas en cada época", f"{estudio['n_antes']:,} y {estudio['n_despues']:,}".replace(",", "."))

st.write(
    f"La diferencia no parece obra del azar. El cálculo, llamado prueba t, "
    f"da un valor de {estudio['t']:.1f}. La probabilidad de ver una diferencia así de grande "
    f"si los dos promedios fueran en realidad el mismo es pequeñísima "
    f"({estudio['p']:.1e}). En lenguaje llano: las plantas nuevas del inventario son, "
    f"en promedio, más pequeñas."
)
st.write(
    f"Eso no quiere decir que las centrales de carbón se hayan encogido. "
    f"La planta de carbón del medio pasó de {estudio['carbon_antes']:.0f} MW "
    f"a {estudio['carbon_despues']:.0f} MW. Lo que cambió es la mezcla: "
    f"solar y eólica eran el {100 * estudio['solar_viento_antiguo']:.0f} % de las plantas "
    f"hasta 1991, y son el {100 * estudio['solar_viento_reciente']:.0f} % "
    f"entre 2014 y 2018. El promedio baja porque entraron muchas plantas pequeñas, "
    f"no porque el carbón desapareciera."
)
st.caption(
    "Esta comparación no se mueve con los filtros de la izquierda. "
    "Si se recalculara solo con el recorte visible, dejaría de ser el resultado de la Tarea 3."
)

st.header("Hallazgos")
st.subheader("¿Qué analicé?")
st.write(
    "Un inventario público de plantas eléctricas de todo el mundo, armado por el "
    "World Resources Institute. Trae el país, el tipo de combustible, la potencia "
    "que la planta puede entregar y, cuando alguien la registró, la energía que "
    "produjo en algunos años y la fecha en que empezó a funcionar."
)
st.subheader("¿Qué encontré?")
st.write(
    "Hay muchas más plantas solares que de cualquier otro tipo, pero juntas aportan "
    "poca potencia. El carbón es al revés: hay menos plantas y concentran cerca de "
    "una tercera parte de toda la potencia del inventario. La mitad de las plantas "
    "no dice en qué año entró en servicio. Entre las que sí lo dicen, las de "
    "2014 a 2018 son más pequeñas, en promedio, que las de 1992 a 2007, porque "
    "la mayoría de las nuevas son solares o eólicas."
)

solar = plantas[plantas["primary_fuel"] == "Solar"]
carbon = plantas[plantas["primary_fuel"] == "Coal"]
comparacion = pd.DataFrame(
    {
        "Qué se mide": ["Parte de las plantas", "Parte de la potencia"],
        "Solar": [
            100 * len(solar) / len(plantas),
            100 * solar["capacity_mw"].sum() / plantas["capacity_mw"].sum(),
        ],
        "Carbón": [
            100 * len(carbon) / len(plantas),
            100 * carbon["capacity_mw"].sum() / plantas["capacity_mw"].sum(),
        ],
    }
)
fig, ax = plt.subplots(figsize=(8, 4.2))
x = np.arange(2)
ancho = 0.36
ax.bar(x - ancho / 2, comparacion["Solar"], width=ancho, label="Solar", color="#e0a106")
ax.bar(x + ancho / 2, comparacion["Carbón"], width=ancho, label="Carbón", color="#6b3a2a")
ax.set_xticks(x)
ax.set_xticklabels(comparacion["Qué se mide"])
ax.set_ylabel("Porcentaje del inventario")
ax.set_title("Contar plantas y sumar potencia no cuentan la misma historia")
ax.legend()
fig.tight_layout()
st.pyplot(fig)
plt.close(fig)

serie = plantas[plantas["commissioning_year"].between(1980, 2018)].copy()
serie["anio"] = serie["commissioning_year"].astype(int)
serie["carbon"] = serie["capacity_mw"].where(serie["primary_fuel"].eq("Coal"), 0)
serie["renovable"] = serie["capacity_mw"].where(serie["primary_fuel"].isin(["Solar", "Wind"]), 0)
anual = serie.groupby("anio")[["carbon", "renovable"]].sum()
fig, ax = plt.subplots(figsize=(8.5, 4.2))
ax.plot(anual.index, anual["carbon"], label="Carbón", color="#6b3a2a")
ax.plot(anual.index, anual["renovable"], label="Solar y eólica", color="#2f6f4e")
ax.set_title("Potencia nueva registrada cada año, solo en plantas que informan la fecha")
ax.set_xlabel("Año en que la planta empezó a funcionar")
ax.set_ylabel("Potencia nueva (MW)")
ax.legend()
fig.tight_layout()
st.pyplot(fig)
plt.close(fig)

st.subheader("¿Qué significa?")
st.write(
    "Quien cuente proyectos puede creer que el sistema ya es solar. Quien sume "
    "megavatios ve que el carbón, el gas y las hidroeléctricas siguen sosteniendo "
    "la mayor parte de la potencia instalada en este inventario. Las dos lecturas "
    "pueden ser ciertas a la vez. La planta solar típica es pequeña; una central "
    "de carbón o una presa grande equivale a cientos de ellas. Tampoco se puede "
    "decir que una política haya achicado las plantas: el carbón se mantuvo grande "
    "y el promedio bajó porque cambió la mezcla."
)
st.write(
    "Si una planta entregó mucha energía en 2016, lo habitual es que también "
    "haya entregado mucha en 2017. No es que un año produzca el siguiente. "
    "Es la misma planta, del mismo tamaño, trabajando de forma parecida. "
    "Para anticipar la energía del año que viene hace falta saber cuántas horas "
    "va a operar y si va a tener agua, viento, sol o combustible, no basta con "
    "mirar el año anterior."
)
st.subheader("¿Qué se recomendaría?")
st.write(
    "Para decidir inversión o política, no usar el número de plantas como si fuera "
    "la potencia del sistema. Pedir siempre las dos cifras: cuántas plantas y cuántos "
    "megavatios. Tratar con cuidado cualquier tendencia por año, porque la mitad del "
    "inventario no trae fecha y varias presas enormes quedan fuera de esa cuenta. "
    "Y no tomar la energía de un solo año como prueba de que una planta 'produce más "
    "porque es más grande': el tamaño pone el techo, las horas de trabajo deciden "
    "cuánto de ese techo se usa."
)

st.divider()
st.caption(
    "Juan David Saavedra Reyes · Grupo 42 · Programación para el análisis de datos "
    "(203008069) · Universidad Nacional Abierta y a Distancia · 6 de diciembre de 2026. "
    "Dataset B: Global Power Plant Database."
)
