import streamlit as st
import pandas as pd
import time
from serpapi import GoogleSearch

st.set_page_config(page_title="Google Index Checker", layout="centered")
st.title("🔎 Google Index Checker")

# --- User inputs ---
api_key = st.text_input("Enter your SerpAPI Key:", type="password")

urls_input = st.text_area(
    "Paste URLs (one per line):",
    placeholder="https://example.com/page1\nhttps://example.com/page2",
    height=150,
)

if st.button("Check Index Status"):
    if not api_key:
        st.error("Please enter your SerpAPI key.")
    elif not urls_input.strip():
        st.error("Please paste at least one URL.")
    else:
        urls = [line.strip() for line in urls_input.strip().splitlines() if line.strip()]
        results_list = []

        progress = st.progress(0)
        status_placeholder = st.empty()

        for idx, url in enumerate(urls, start=1):
            params = {
                "engine": "google",
                "q": f"site:{url}",
                "api_key": api_key,
            }
            try:
                search = GoogleSearch(params)
                results = search.get_dict()
                if results.get("organic_results"):
                    status = "✅ Indexed"
                else:
                    status = "❌ Not Indexed"
            except Exception as e:
                status = f"⚠️ Error: {e}"

            results_list.append({"URL": url, "Status": status})

            # update progress
            progress.progress(idx / len(urls))
            status_placeholder.text(f"Checking {idx}/{len(urls)}")

            time.sleep(1.5)  # avoid throttling

        progress.empty()
        status_placeholder.empty()

        df = pd.DataFrame(results_list)

        st.subheader("Results")
        st.dataframe(df, use_container_width=True)

        # --- Download CSV ---
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Download CSV",
            data=csv,
            file_name="index_status.csv",
            mime="text/csv",
        )
