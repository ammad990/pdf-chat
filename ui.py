import requests, streamlit as st, os

API = os.getenv("API_URL", "http://localhost:8000/chat")

st.set_page_config(page_title="PDF Chat", page_icon="📄")
st.title("📄 PDF Chat (Elasticsearch)")

with st.sidebar:
    st.markdown("**Settings**")
    api_url = st.text_input("API URL", API)
    top_k = st.number_input("Top K", min_value=1, max_value=20, value=5, step=1)
    if api_url != API:
        os.environ["API_URL"] = api_url

q = st.text_input("Ask a question about your PDFs:")

if st.button("Ask") and q.strip():
    try:
        r = requests.post(api_url, json={"question": q.strip(), "k": int(top_k)}, timeout=60)
        if r.ok:
            data = r.json()
            st.write(data.get("answer") or "")
            srcs = data.get("sources", [])
            if srcs:
                with st.expander("Sources"):
                    for s in srcs:
                        st.write(f"• {s.get('filename','?')}  \n{s.get('path','')}")
        else:
            st.error(f"API error: {r.status_code} {r.text[:300]}")
    except Exception as e:
        st.error(str(e))
