import streamlit as st
import pandas as pd
import plotly.express as px

# -----------------------------------
# 1️⃣ Charger le CSV
# -----------------------------------
stock_file = r"C:\Users\meria\Downloads\BTC-USD_clean.csv"
stock_df = pd.read_csv(stock_file)

# Normaliser les dates
stock_df['Date'] = pd.to_datetime(stock_df['Date'])

# Filtre de dates
st.set_page_config(page_title="Dashboard Boursier - Reliance", layout="wide")
st.title("📊 Dashboard Boursier - Reliance (Sans Courbes)")

min_date = stock_df['Date'].min()
max_date = stock_df['Date'].max()
date_range = st.date_input("Sélectionnez la période :", [min_date, max_date])

start_date = pd.to_datetime(date_range[0])
end_date = pd.to_datetime(date_range[1])
stock_filtered = stock_df[(stock_df['Date'] >= start_date) & (stock_df['Date'] <= end_date)]

# -----------------------------------
# 2️⃣ Cartes de synthèse
# -----------------------------------
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Open moyen", f"{stock_filtered['Open'].mean():.2f}")
col2.metric("Close moyen", f"{stock_filtered['Close'].mean():.2f}")
col3.metric("High moyen", f"{stock_filtered['High'].mean():.2f}")
col4.metric("Low moyen", f"{stock_filtered['Low'].mean():.2f}")
col5.metric("Volume moyen", f"{stock_filtered['Volume'].mean():,.0f}")

# -----------------------------------
# 3️⃣ Diagramme en barres : Open / Close / High / Low
# -----------------------------------
st.subheader("📊 Comparaison Open / Close / High / Low")
bar_df = stock_filtered.melt(id_vars='Date', value_vars=['Open','Close','High','Low'], 
                             var_name='Type', value_name='Prix')
fig_bar = px.bar(bar_df, x='Date', y='Prix', color='Type', barmode='group', 
                 title="Prix par Type", text='Prix', template='plotly_white')
st.plotly_chart(fig_bar, use_container_width=True)

# -----------------------------------
# 4️⃣ Histogramme du Volume
# -----------------------------------
st.subheader("📈 Volume des transactions")
fig_vol = px.histogram(stock_filtered, x='Date', y='Volume', nbins=30, 
                       title="Volume par jour", template='plotly_white', color_discrete_sequence=['#636EFA'])
st.plotly_chart(fig_vol, use_container_width=True)

# -----------------------------------
# 5️⃣ Heatmap des prix
# -----------------------------------
st.subheader("🌡️ Heatmap des prix")
heat_df = stock_filtered.set_index('Date')[['Open','Close','High','Low']]
fig_heat = px.imshow(heat_df.T, 
                     labels=dict(x="Date", y="Type", color="Prix"),
                     x=heat_df.index,
                     y=heat_df.columns,
                     color_continuous_scale='Viridis',
                     aspect="auto",
                     title="Variation des prix (Heatmap)")
st.plotly_chart(fig_heat, use_container_width=True)

# -----------------------------------
# 6️⃣ Tableau filtré
# -----------------------------------
st.subheader("🧾 Données filtrées")
st.dataframe(stock_filtered.reset_index(drop=True), use_container_width=True)
