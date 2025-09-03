import streamlit as st
import plotly.express as px
import pandas as pd

# Dados de exemplo
df = pd.DataFrame({
    "Ano": [2020, 2021, 2022, 2023],
    "Evasão (%)": [20, 25, 30, 28]
})

# Título
st.title("Dashboard de Evasão no Ensino Superior")

# Filtro
ano = st.selectbox("Selecione o ano", df["Ano"])

# Gráfico
fig = px.bar(df[df["Ano"] == ano], x="Ano", y="Evasão (%)", title="Evasão por Ano")
st.plotly_chart(fig)
