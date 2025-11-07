import streamlit as st
import pandas as pd
import requests
from PIL import Image
from io import BytesIO

# -----------------------------
# 🎬 APP TITLE
# -----------------------------
st.set_page_config(page_title="🎥 Movie Recommender", layout="wide")
st.title("🍿 Ultimate Movie Recommendation System")

# -----------------------------
# 📂 FILE UPLOAD
# -----------------------------
uploaded_file = st.file_uploader("Upload your movie dataset (CSV)", type=["csv"])

if uploaded_file:
    try:
        df = pd.read_csv(uploaded_file, encoding="utf-8", sep=",", on_bad_lines="skip")
    except:
        df = pd.read_csv(uploaded_file, encoding="latin1", sep=";", on_bad_lines="skip")

    # Clean and keep only the required columns
    df = df[["title", "genre", "content_rating", "income", "votes"]]

    # Drop rows with missing titles or genres
    df = df.dropna(subset=["title", "genre"]).reset_index(drop=True)

    # -----------------------------
    # 🧭 NAVIGATION BAR
    # -----------------------------
    page = st.sidebar.radio("Select a page:", ["🎥 Top 50 Movies", "🎯 User’s Choice"])

    # -----------------------------
    # 🖼️ POSTER FETCH FUNCTION
    # -----------------------------
    def fetch_poster(movie_title):
        """Fetch a movie poster using DuckDuckGo image search"""
        try:
            query = movie_title + " movie poster"
            url = f"https://duckduckgo.com/?q={query}&t=h_&iax=images&ia=images"
            headers = {"User-Agent": "Mozilla/5.0"}
            resp = requests.get(url, headers=headers)
            if resp.status_code == 200:
                import re
                matches = re.findall(r'https:\/\/external-content\.duckduckgo\.com\/iu\/\?u=.*?jpg', resp.text)
                if matches:
                    return matches[0]
        except Exception:
            pass
        # fallback
        return "https://cdn-icons-png.flaticon.com/512/4221/4221419.png"

    # -----------------------------
    # 🌍 PAGE 1: TOP 50 MOVIES
    # -----------------------------
    if page == "🎥 Top 50 Movies":
        st.subheader("🌍 Top 50 Movies in the World")

        top_movies = df.sort_values(by=["votes", "income"], ascending=False).head(50)

        cols = st.columns(5)
        for idx, row in enumerate(top_movies.itertuples()):
            col = cols[idx % 5]
            with col:
                poster = fetch_poster(row.title)
                st.image(poster, use_column_width=True)
                st.markdown(f"🎬 **{row.title}**")
                st.caption(f"🎭 {row.genre} | ⭐ Rating: {row.content_rating}")

    # -----------------------------
    # 🎯 PAGE 2: USER'S CHOICE
    # -----------------------------
    else:
        st.subheader("🎯 Find Movies by Your Favorite Genre")

        genres = sorted(df["genre"].dropna().unique())
        selected_genre = st.selectbox("Select a genre:", genres)

        if st.button("Recommend Movies"):
            filtered = df[df["genre"].str.contains(selected_genre, case=False, na=False)]
            if filtered.empty:
                st.warning("No movies found for that genre.")
            else:
                top_user = filtered.sort_values(by=["votes", "income"], ascending=False).head(50)
                st.write(f"🎬 Showing top 50 {selected_genre} movies:")
                cols = st.columns(5)
                for idx, row in enumerate(top_user.itertuples()):
                    col = cols[idx % 5]
                    with col:
                        poster = fetch_poster(row.title)
                        st.image(poster, use_column_width=True)
                        st.markdown(f"🎬 **{row.title}**")
                        st.caption(f"⭐ Rating: {row.content_rating}")

else:
    st.info("📂 Please upload your movie CSV file to get started.")

