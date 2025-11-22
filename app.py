import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Load data
df = pd.read_csv(r"C:\Users\admin\OneDrive\문서\AIML\AIML PROJECT-2\all_data.csv")
df['date'] = pd.to_datetime(df['date'])
df = df.sort_values(['Ticker', 'date']) 
df['month_year'] = df['date'].dt.to_period('M')

# Add new columns
df['daily_return'] = df.groupby('Ticker')['close'].pct_change()
df['cumulative_return'] = df.groupby('Ticker')['daily_return'].transform(
    lambda x: (1 + x).cumprod() - 1
)

# Dashboard title
st.title("Stock Performance Dashboard")

# Market Summary
st.header("Market Summary")
yearly_return = df.groupby('Ticker').apply(
    lambda x: (x['close'].iloc[-1] - x['close'].iloc[0]) / x['close'].iloc[0]
).reset_index(name='yearly_return')

green_count = (yearly_return['yearly_return'] > 0).sum()
red_count = (yearly_return['yearly_return'] < 0).sum()
avg_price = df['close'].mean()
avg_volume = df['volume'].mean()

st.write(f"**Green stocks:** {green_count} | **Red stocks:** {red_count}")
st.write(f"**Average Closing Price:** {avg_price:.2f}")
st.write(f"**Average Volume:** {avg_volume:.0f}")

# Per-Ticker Analysis
st.header("Per-Ticker Analysis")
tickers = df['Ticker'].unique()
selected_ticker = st.selectbox("Select Ticker", tickers)
df_ticker = df[df['Ticker'] == selected_ticker]

st.subheader(f"{selected_ticker} Stock Data")
st.dataframe(df_ticker)

# Cumulative Return Plot
st.subheader("Cumulative Return Over Time")
fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(df_ticker['date'], df_ticker['cumulative_return'], label=selected_ticker)
ax.set_xlabel("Date")
ax.set_ylabel("Cumulative Return")
ax.set_title(f"Cumulative Return - {selected_ticker}")
ax.legend()
fig.tight_layout()
st.pyplot(fig)

# Volatility Analysis
st.header("Volatility Analysis")
volatility = df.groupby('Ticker')['daily_return'].std().reset_index()
top_10_volatile = volatility.sort_values('daily_return', ascending=False).head(10)

fig2, ax2 = plt.subplots(figsize=(10, 5))
ax2.bar(top_10_volatile['Ticker'], top_10_volatile['daily_return'], color='orange')
ax2.set_xlabel("Ticker")
ax2.set_ylabel("Volatility (Std Dev of Daily Returns)")
ax2.set_title("Top 10 Most Volatile Stocks")
ax2.set_xticklabels(ax2.get_xticklabels(), rotation=45, ha='right')
fig2.tight_layout()
st.pyplot(fig2)

# Top 10 Gainers / Losers
st.header("Top 10 Gainers & Losers")
top_10_green = yearly_return.sort_values('yearly_return', ascending=False).head(10)
top_10_red = yearly_return.sort_values('yearly_return', ascending=True).head(10)

st.subheader("Top 10 Gainers")
st.dataframe(top_10_green)

st.subheader("Top 10 Losers")
st.dataframe(top_10_red)

# Monthly Top 5 Gainers / Losers (fixed formula)
st.header("Monthly Top 5 Gainers & Losers")
monthly_returns = df.groupby(['month_year', 'Ticker']).apply(
    lambda x: (x['close'].iloc[-1] - x['close'].iloc[0]) / x['close'].iloc[0]
).reset_index(name='monthly_return')

top5_monthly = monthly_returns.groupby('month_year').apply(
    lambda x: x.nlargest(5, 'monthly_return')
).reset_index(drop=True)

bottom5_monthly = monthly_returns.groupby('month_year').apply(
    lambda x: x.nsmallest(5, 'monthly_return')
).reset_index(drop=True)

st.subheader("Top 5 Monthly Gainers")
st.dataframe(top5_monthly)

st.subheader("Top 5 Monthly Losers")
st.dataframe(bottom5_monthly)

# Correlation Heatmap
st.header("Stock Price Correlation Heatmap")
pivot_close = df.pivot(index='date', columns='Ticker', values='close')
corr = pivot_close.corr()

fig3, ax3 = plt.subplots(figsize=(12, 10))
sns.heatmap(corr, cmap='coolwarm', ax=ax3)
ax3.set_title("Correlation Heatmap of Stock Closing Prices")
fig3.tight_layout()
st.pyplot(fig3)
