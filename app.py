from flask import Flask, render_template, request
import pandas as pd
import requests
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import urllib.parse
import os

app = Flask(__name__)

# ---------------- Load Movies Dataset ----------------
CSV_PATH = "ml-latest-small/movies.csv"
if not os.path.exists(CSV_PATH):
    raise FileNotFoundError(f"❌ CSV file not found at {CSV_PATH}")

df = pd.read_csv(CSV_PATH)
df["title"] = df["title"].fillna("")
df["genres"] = df["genres"].fillna("")
df["combined_features"] = df["title"] + " " + df["genres"]

# ---------------- TF-IDF Vectorization ----------------
tfidf = TfidfVectorizer(stop_words="english")
tfidf_matrix = tfidf.fit_transform(df["combined_features"])

# ---------------- Helper: Fetch Movie Poster ----------------
def get_movie_poster(title):
    """Fetch poster dynamically using Google Books API as a free image source"""
    try:
        query = urllib.parse.quote_plus(f"{title} movie poster")
        url = f"https://www.googleapis.com/books/v1/volumes?q={query}&maxResults=1"
        r = requests.get(url, timeout=5).json()
        if "items" in r:
            info = r["items"][0]["volumeInfo"]
            image = info.get("imageLinks", {}).get("thumbnail", None)
            if image:
                return image.replace("http://", "https://")
    except:
        pass
    return "https://via.placeholder.com/200x300?text=No+Image"

# =========================================================
# ROUTE 1 → HOME PAGE
# =========================================================
@app.route("/")
def home():
    return render_template("index.html")

# =========================================================
# ROUTE 2 → TOP MOVIES PAGE
# =========================================================
@app.route("/top", methods=["GET", "POST"])
def top_movies():
    top_n = 10  # default
    if request.method == "POST":
        top_n = int(request.form.get("count", 10))

    top_df = df.head(top_n)
    movies = []
    for _, row in top_df.iterrows():
        movies.append({
            "title": row["title"],
            "genres": row["genres"],
            "poster": get_movie_poster(row["title"])
        })

    return render_template("top.html", movies=movies, count=top_n)

# =========================================================
# ROUTE 3 → RECOMMENDATION PAGE
# =========================================================
@app.route("/recommend", methods=["GET", "POST"])
def recommend():
    if request.method == "POST":
        query = request.form.get("query", "").strip()
        top_n = int(request.form.get("count", 10))

        if not query:
            return render_template("recommendations.html", query=None, movies=[])

        query_vec = tfidf.transform([query])
        sim_scores = cosine_similarity(query_vec, tfidf_matrix).flatten()
        top_indices = sim_scores.argsort()[-top_n:][::-1]

        rec_movies = []
        for i in top_indices:
            row = df.iloc[i]
            rec_movies.append({
                "title": row["title"],
                "genres": row["genres"],
                "poster": get_movie_poster(row["title"])
            })

        return render_template("recommendations.html", query=query, movies=rec_movies)

    return render_template("recommendations.html", query=None, movies=[])

# =========================================================
if __name__ == "__main__":
    app.run(debug=True)
