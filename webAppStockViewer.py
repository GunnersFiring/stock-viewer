import streamlit as st
import yfinance as yf
import pandas as pd

st.set_page_config(page_title="7-Day Stock Viewer", layout="wide")
st.title("📈 7-Day Stock Price Viewer")

# Input
tickers_input = st.text_input(
    "Enter stock tickers (comma separated)", 
    "AAPL, GOOGL, TSLA"
).strip().upper()

tickers = [t.strip() for t in tickers_input.split(",") if t.strip()]

# === THREE BUTTONS ===
col1, col2, col3 = st.columns(3)
with col1:
    show_7days = st.button("Fetch 7-Day Data")
with col2:
    show_14days = st.button("Fetch 14-Day Data")
with col3:
    show_30days = st.button("Fetch 30-Day Data")

if show_7days or show_14days or show_30days or tickers:
    if not tickers:
        st.warning("Please enter at least one ticker.")
    else:
        # Decide number of days
        if show_30days:
            days = 30
        elif show_14days:
            days = 14
        else:
            days = 7
        
        # Collect data for all tickers
        table_data = []
        dates = None

        for ticker in tickers:
            data = yf.download(ticker, period=f"{days}d", progress=False)
            
            if data.empty:
                st.warning(f"No data for {ticker}")
                continue

            # Get company name
            try:
                name = yf.Ticker(ticker).info.get("longName", ticker)
            except:
                name = ticker

            # Take only Open and Close, round to 2 decimals
            df = data[['Open', 'Close']].round(2)
            
            # Get list of dates (only once)
            if dates is None:
                dates = df.index.strftime('%Y-%m-%d').tolist()

            # Build one row for this stock
            row = [ticker, name]
            for i in range(len(df)):
                row.append(float(df['Open'].iloc[i]))
                row.append(float(df['Close'].iloc[i]))
            
            table_data.append(row)

        if table_data:
            # Create column headers
            columns = ['Ticker', 'Company Name']
            for date in dates:
                columns.extend([f"🔵 {date}\nOpening", f"🔴 {date}\nClosing"])

            # Create the big table
            result_df = pd.DataFrame(table_data, columns=columns)

            # COLOR CODING (unchanged)
            def highlight_cells(row):
                styles = [''] * len(row)
                
                for i in range(2, len(row), 2):
                    col_open = i
                    col_close = i + 1
                    
                    opening_price = row[col_open]
                    closing_price = row[col_close]
                    
                    # Color for Opening
                    if col_open > 3:
                        prev_close = row[col_open - 1]
                        if opening_price < prev_close:
                            styles[col_open] = 'background-color: #FFCCCC'
                        else:
                            styles[col_open] = 'background-color: #90EE90'
                    
                    # Color for Closing
                    if closing_price < opening_price:
                        styles[col_close] = 'background-color: #FFCCCC'
                    else:
                        styles[col_close] = 'background-color: #90EE90'
                
                return styles

            styled_df = result_df.style.apply(highlight_cells, axis=1)

            # Display
            st.subheader(f"STOCK DETAILS - Last {days} Trading Days")
            st.dataframe(
                styled_df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Ticker":        st.column_config.TextColumn(width=100),
                    "Company Name":  st.column_config.TextColumn(width=220),
                }
            )
            
            st.caption("Green = Positive movement • Red = Negative movement")
        else:
            st.error("No data found for any ticker.")

st.caption("Data from Yahoo Finance")