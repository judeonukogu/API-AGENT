import streamlit as st
import requests
import pandas as pd

API_URL = "http://localhost:8000"

st.title("Web Scraper Agent UI")

# Input URL to scrape
target_url = st.text_input("Enter URL to scrape:")

if st.button("Scrape URL") and target_url:
    resp = requests.post(f"{API_URL}/scrape", json={"url": target_url})
    if resp.status_code == 200:
        st.success(f"Scraped {target_url} successfully!")
    else:
        st.error(resp.json().get("error", "Failed to scrape."))

# Display scraped data
if target_url:
    if st.button("Show Data"):
        resp = requests.get(f"{API_URL}/data", params={"url": target_url})
        if resp.status_code == 200:
            data = resp.json()["data"]
            df = pd.DataFrame(data, columns=["Text"])
            st.dataframe(df)
        else:
            st.error(resp.json().get("error", "No data found."))

    # Search in data
    search_term = st.text_input("Search term:")
    if st.button("Search") and search_term:
        resp = requests.post(f"{API_URL}/search", params={"url": target_url}, json={"query": search_term})
        if resp.status_code == 200:
            results = resp.json()["results"]
            st.write(f"Found {len(results)} results:")
            st.write(results)
        else:
            st.error(resp.json().get("error", "No data found."))

    # Export data
    export_format = st.selectbox("Export format", ["csv", "json"])
    if st.button("Export Data"):
        resp = requests.get(f"{API_URL}/export", params={"url": target_url, "format": export_format})
        if resp.status_code == 200:
            if export_format == "csv":
                st.download_button("Download CSV", resp.content, file_name="data.csv")
            else:
                st.download_button("Download JSON", resp.content, file_name="data.json")
        else:
            st.error(resp.json().get("error", "Export failed."))
