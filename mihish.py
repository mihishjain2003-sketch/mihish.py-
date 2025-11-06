# streamlit_app.py

import streamlit as st
import requests
from bs4 import BeautifulSoup
import pandas as pd
import time

def fetch_stock_data(symbol: str, exchange: str = "NSE") -> dict:
    """
    Fetch key data for a given stock symbol from Moneycontrol.
    symbol: e.g. "RELIANCE" or "INFY"
    exchange: "NSE" or "BSE"
    Returns a dict of e.g. price, change, %change, volume etc.
    """
    # construct URL – you’ll need to inspect Moneycontrol’s URL pattern for each stock
    # Example for “Apis India”: https://www.moneycontrol.com/india/stockpricequote/agriculture/apisindia/AI65
    url = f"https://www.moneycontrol.com/india/stockpricequote/{symbol.lower()}/{symbol.upper()}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
    }
    resp = requests.get(url, headers=headers, timeout=10)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "lxml")

    data = {}
    # Example: find current price – the selector may differ, inspect the page
    price_tag = soup.find("div", {"id": "nsecp"})
    if price_tag:
        data["price"] = price_tag.text.strip()
    # find other data: maybe span classes, tables etc
    change_tag = soup.find("span", {"id": "netchg"})
    if change_tag:
        data["change"] = change_tag.text.strip()
    pct_tag = soup.find("span", {"id": "perchg"})
    if pct_tag:
        data["pct_change"] = pct_tag.text.strip()
    # You can extend to volume, day high/low, 52wk high/low, etc.
    return data

def main():
    st.title("Live Stock Data Viewer")

    st.sidebar.header("Settings")
    symbol = st.sidebar.text_input("Stock Symbol (Moneycontrol)", value="RELIANCE")
    exchange = st.sidebar.selectbox("Exchange", ["NSE", "BSE"])

    if st.sidebar.button("Fetch Data"):
        with st.spinner(f"Fetching data for {symbol}..."):
            try:
                stock_data = fetch_stock_data(symbol, exchange)
                st.success("Data fetched!")
                st.json(stock_data)
            except Exception as e:
                st.error(f"Error fetching data: {e}")

    st.write("""
    _Note: This app scrapes publicly available data from Moneycontrol. 
    Ensure you comply with the website’s Terms of Service, and be aware of request-rate limits, blocking, IP bans, etc._
    """)

if __name__ == "__main__":
    main()
