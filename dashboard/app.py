"""🎨 MARKETING CAMPAIGN - ROI ATTRIBUTION DASHBOARD"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import numpy as np

st.set_page_config(page_title="Marketing Analytics", layout="wide")

C1, C2, C3, C4 = "#6a1b9a", "#8e24aa", "#ffd600", "#00e5ff"

st.markdown(f"""<style>
.header {{background: linear-gradient(135deg, {C1} 0%, {C2} 100%); padding: 40px; border-radius: 15px; color: white; margin-bottom: 30px;}}
.metric {{background: linear-gradient(135deg, #9c27b0 0%, {C1} 100%); padding: 25px; border-radius: 12px; color: white; text-align: center;}}
</style>""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    return pd.read_csv('data/marketing_data.csv')

df = load_data()
st.markdown(f'<div class="header"><h1>🎯 Marketing ROI Attribution</h1><p>Multi-Channel Performance Analysis</p></div>', unsafe_allow_html=True)

c1,c2,c3,c4 = st.columns(4)
total_spend = df['spend'].sum()
total_revenue = df['revenue'].sum()
with c1: st.markdown(f'<div class="metric"><p>Total Spend</p><h3>${total_spend:,.0f}</h3></div>', unsafe_allow_html=True)
with c2: st.markdown(f'<div class="metric"><p>Total Revenue</p><h3>${total_revenue:,.0f}</h3></div>', unsafe_allow_html=True)
with c3: st.markdown(f'<div class="metric"><p>ROI</p><h3>{((total_revenue-total_spend)/total_spend*100):.1f}%</h3></div>', unsafe_allow_html=True)
with c4: st.markdown(f'<div class="metric"><p>ROAS</p><h3>{(total_revenue/total_spend):.2f}x</h3></div>', unsafe_allow_html=True)

st.divider()

t1, t2, t3, t4 = st.tabs(["📈 Performance", "💰 ROI", "🔄 Attribution", "📊 Details"])

with t1:
    c1, c2 = st.columns(2)
    with c1:
        channel_spend = df.groupby('channel')['spend'].sum().sort_values(ascending=False)
        fig = px.bar(x=channel_spend.index, y=channel_spend.values, color=channel_spend.values,
                    color_continuous_scale='Purples', title="Spend by Channel")
        fig.update_layout(height=400, plot_bgcolor='rgba(0,0,0,.05)')
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        channel_revenue = df.groupby('channel')['revenue'].sum().sort_values(ascending=False)
        fig = px.bar(x=channel_revenue.index, y=channel_revenue.values, color=channel_revenue.values,
                    color_continuous_scale='Oranges', title="Revenue by Channel")
        fig.update_layout(height=400, plot_bgcolor='rgba(0,0,0,.05)')
        st.plotly_chart(fig, use_container_width=True)

with t2:
    df['roi'] = ((df['revenue'] - df['spend']) / df['spend'] * 100)
    roi_data = df.groupby('channel').agg({'roi': 'mean', 'spend': 'sum'}).sort_values('roi', ascending=False)
    
    fig = go.Figure()
    fig.add_trace(go.Bar(x=roi_data.index, y=roi_data['roi'], marker_color=roi_data['roi'],
                        marker_colorscale='RdYlGn', text=roi_data['roi'].round(1), textposition='auto'))
    fig.update_layout(title="ROI by Channel (%)", height=400, plot_bgcolor='rgba(0,0,0,.05)')
    st.plotly_chart(fig, use_container_width=True)

with t3:
    attribution = df.groupby('channel').agg({
        'spend': 'sum',
        'conversions': 'sum',
        'revenue': 'sum'
    }).assign(cac=lambda x: x['spend']/x['conversions'].clip(1))
    attribution['contribution_%'] = (attribution['revenue']/attribution['revenue'].sum()*100).round(1)
    
    fig = px.sunburst(
        pd.DataFrame({
            'channel': attribution.index,
            'value': attribution['revenue']
        }),
        names='channel',
        values='value',
        color='value',
        color_continuous_scale='Viridis',
        title="Revenue Attribution"
    )
    st.plotly_chart(fig, use_container_width=True)

with t4:
    display_df = df[['date', 'channel', 'campaign', 'spend', 'revenue', 'conversions', 'roi']].head(100)
    st.dataframe(display_df, use_container_width=True)
    csv = display_df.to_csv(index=False)
    st.download_button("📥 Download", csv, "marketing.csv", "text/csv")
