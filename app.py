import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(page_title="FibraNorte | Tablero ejecutivo", page_icon="📡", layout="wide")

BASE = Path(__file__).parent / "data"

@st.cache_data
def load_data():
    opt = pd.read_csv(BASE / "resultados_detallados_optimizacion.csv", encoding="utf-8-sig")
    mc = pd.read_csv(BASE / "resumen_monte_carlo.csv", encoding="utf-8-sig")
    comp = pd.read_csv(BASE / "comparacion_costos_monte_carlo.csv", encoding="utf-8-sig")
    forecast = pd.read_csv(BASE / "pronostico_fibranorte_semana_siguiente.csv", encoding="utf-8-sig")
    return opt, mc, comp, forecast

opt, mc, comp, forecast = load_data()

COLORS = {"P80 original":"#64748b", "Random Forest base":"#2563eb", "Random Forest conservador":"#0f766e"}
SCENARIOS = list(COLORS.keys())

st.title("📡 FibraNorte | Tablero ejecutivo de planificación operativa")
st.caption("Analítica predictiva, optimización de cuadrillas y simulación de incertidumbre · Caso académico con datos sintéticos")

with st.sidebar:
    st.header("Filtros")
    scenario = st.selectbox("Escenario de planificación", SCENARIOS, index=0)
    zone_options = ["Todas las zonas"] + sorted(opt["Zona"].unique().tolist())
    zone = st.selectbox("Zona", zone_options)
    st.divider()
    st.caption("Horizonte del pronóstico: semana del 16/11/2026")
    st.caption("Simulación Monte Carlo: 10.000 iteraciones")

sel_opt = opt[opt["Escenario"] == scenario].copy()
if zone != "Todas las zonas":
    sel_opt = sel_opt[sel_opt["Zona"] == zone]
mc_row = mc[mc["Escenario"] == scenario].iloc[0]
comp_row = comp[comp["Escenario"] == scenario].iloc[0]

# KPI row
if zone == "Todas las zonas":
    demand = int(sel_opt["Demanda"].sum())
    own = int(sel_opt["Cuadrillas propias"].sum())
    ext = int(sel_opt["Cuadrillas externas"].sum())
    capacity = int(sel_opt["Capacidad total"].sum())
    unmet = int(sel_opt["Visitas no atendidas"].sum())
    spare = int(sel_opt["Capacidad sobrante"].sum())
    deterministic_cost = float((ext * 3_000_000) + (unmet * 200_000))
else:
    demand = int(sel_opt["Demanda"].sum())
    own = int(sel_opt["Cuadrillas propias"].sum())
    ext = int(sel_opt["Cuadrillas externas"].sum())
    capacity = int(sel_opt["Capacidad total"].sum())
    unmet = int(sel_opt["Visitas no atendidas"].sum())
    spare = int(sel_opt["Capacidad sobrante"].sum())
    deterministic_cost = ext * 3_000_000 + unmet * 200_000

st.subheader("Indicadores principales")
k = st.columns(5)
k[0].metric("Demanda estimada", f"{demand:,}".replace(",", "."), help="Visitas estimadas en el escenario seleccionado")
k[1].metric("Cuadrillas propias", f"{own}")
k[2].metric("Cuadrillas externas", f"{ext}")
k[3].metric("Visitas no atendidas", f"{unmet}")
k[4].metric("Costo determinístico", f"${deterministic_cost/1e6:,.1f} M")

st.info("Los indicadores superiores corresponden a la optimización determinística. Los indicadores de Monte Carlo representan promedios y percentiles bajo los supuestos de simulación; no son garantías de cumplimiento del SLA.")

left, right = st.columns([1.15, 1])
with left:
    st.subheader("Asignación de cuadrillas por zona")
    fig = go.Figure()
    fig.add_bar(name="Propias", x=sel_opt["Zona"], y=sel_opt["Cuadrillas propias"], marker_color="#2563eb")
    fig.add_bar(name="Externas", x=sel_opt["Zona"], y=sel_opt["Cuadrillas externas"], marker_color="#0f766e")
    fig.update_layout(barmode="stack", height=370, margin=dict(l=10,r=10,t=25,b=10), yaxis_title="Número de cuadrillas", xaxis_title="Zona", legend_title="Tipo")
    st.plotly_chart(fig, use_container_width=True)
with right:
    st.subheader("Demanda y capacidad por zona")
    cap = sel_opt[["Zona","Demanda","Capacidad total"]].melt(id_vars="Zona", var_name="Indicador", value_name="Visitas")
    fig2 = px.bar(cap, x="Zona", y="Visitas", color="Indicador", barmode="group", color_discrete_map={"Demanda":"#f59e0b","Capacidad total":"#64748b"})
    fig2.update_layout(height=370, margin=dict(l=10,r=10,t=25,b=10), xaxis_title="Zona", yaxis_title="Visitas")
    st.plotly_chart(fig2, use_container_width=True)

st.subheader("Detalle de optimización por zona")
display = sel_opt.rename(columns={"Demanda":"Demanda", "Cuadrillas propias":"Propias", "Cuadrillas externas":"Externas", "Capacidad total":"Capacidad", "Visitas no atendidas":"No atendidas", "Capacidad sobrante":"Sobrante"})
st.dataframe(display, use_container_width=True, hide_index=True)

st.divider()
st.header("Evaluación de incertidumbre · Monte Carlo")
mc_cols = st.columns(4)
mc_cols[0].metric("Costo promedio", f"${mc_row['Costo promedio COP']/1e6:,.2f} M")
mc_cols[1].metric("Costo P95", f"${mc_row['Percentil 95 COP']/1e6:,.2f} M")
mc_cols[2].metric("Visitas no atendidas promedio", f"{mc_row['Visitas no atendidas promedio']:.2f}")
mc_cols[3].metric("Prob. de alguna visita pendiente", f"{mc_row['Probabilidad de visitas no atendidas (%)']:.2f}%")

mc_chart = mc.copy()
fig3 = px.bar(mc_chart, x="Escenario", y="Costo promedio COP", color="Escenario", color_discrete_map=COLORS, title="Costo promedio semanal por escenario")
fig3.update_layout(showlegend=False, yaxis_title="COP", xaxis_title="", height=330, margin=dict(l=10,r=10,t=50,b=10))
st.plotly_chart(fig3, use_container_width=True)

st.subheader("Comparación frente a la asignación actual")
comp_view = comp.copy()
comp_view["Ahorro / (sobrecosto) millones COP"] = comp_view["Ahorro promedio COP"] / 1e6
fig4 = px.bar(comp_view, x="Escenario", y="Ahorro / (sobrecosto) millones COP", color="Escenario", color_discrete_map=COLORS, title="Ahorro promedio frente al escenario actual")
fig4.add_hline(y=0, line_dash="dash", line_color="#475569")
fig4.update_layout(showlegend=False, yaxis_title="Millones de COP por semana", xaxis_title="", height=330, margin=dict(l=10,r=10,t=50,b=10))
st.plotly_chart(fig4, use_container_width=True)
st.dataframe(comp[["Escenario","Costo actual promedio COP","Costo optimizado promedio COP","Ahorro promedio COP","Reducción porcentual (%)"]].style.format({c:"${:,.0f}" for c in ["Costo actual promedio COP","Costo optimizado promedio COP","Ahorro promedio COP"]}).format({"Reducción porcentual (%)":"{:.2f}%"}), use_container_width=True, hide_index=True)

st.divider()
st.header("Pronóstico de demanda · Semana del 16 de noviembre de 2026")
forecast_view = forecast.rename(columns={"pronostico_rf":"Pronóstico RF", "demanda_base_entera":"Demanda RF base", "demanda_conservadora_entera":"Demanda conservadora", "margen_seguridad_p80_error_subestimacion":"Margen de seguridad"})
if zone != "Todas las zonas":
    forecast_view = forecast_view[forecast_view["zona"] == zone]
fig5 = px.bar(forecast_view, x="zona", y=["Demanda RF base","Demanda conservadora"], barmode="group", color_discrete_sequence=["#2563eb","#0f766e"], labels={"zona":"Zona","value":"Visitas","variable":"Escenario"})
fig5.update_layout(height=350, margin=dict(l=10,r=10,t=25,b=10), xaxis_title="Zona", yaxis_title="Visitas")
st.plotly_chart(fig5, use_container_width=True)
st.dataframe(forecast_view[["zona","Pronóstico RF","Margen de seguridad","Demanda RF base","Demanda conservadora"]].rename(columns={"zona":"Zona"}).style.format({"Pronóstico RF":"{:.1f}","Margen de seguridad":"{:.1f}"}), use_container_width=True, hide_index=True)

st.caption("Nota metodológica: los resultados proceden de archivos CSV exportados desde Google Colab. Monte Carlo utiliza una distribución común de demanda y productividad para comparar asignaciones fijas; no reoptimiza en cada iteración ni modela incertidumbre específica por pronóstico. FibraNorte es un caso académico con datos sintéticos.")

with st.expander("Descargar datos del tablero"):
    for filename, label in [
        ("resultados_detallados_optimizacion.csv", "Resultados de optimización"),
        ("resumen_monte_carlo.csv", "Resumen Monte Carlo"),
        ("comparacion_costos_monte_carlo.csv", "Comparación de costos"),
        ("pronostico_fibranorte_semana_siguiente.csv", "Pronóstico por zona")]:
        data = (BASE / filename).read_bytes()
        st.download_button(f"Descargar {label}", data=data, file_name=filename, mime="text/csv")
