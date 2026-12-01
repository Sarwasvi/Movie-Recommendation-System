
import streamlit as st
import pickle
import pandas as pd
import requests

# Website design
st.set_page_config(
    page_title="Movie Recommendation System",
    page_icon="🎬",
    layout="wide"
)

# CSS styling
st.markdown("""
<style>
.stApp {
    background-color: #141414;
    color: white;
}

h1 {
    color: #E50914;
    text-align: center;
}
</style>
""", unsafe_allow_html=True)

# TMDB API key
import os

API_KEY = os.environ.get("c8292150e06cc85f3dadc1df32d5d0b6")


# Load movie data
movies_dict = pickle.load(open('movie_dict.pkl', 'rb'))
movies = pd.DataFrame(movies_dict)

# Load similarity data
import gzip

with gzip.open('similarity.pkl.gz', 'rb') as f:
    similarity = pickle.load(f)

# Function to fetch movie poster
def fetch_poster(movie_id):

    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={API_KEY}"

    try:
        data = requests.get(url, timeout=30).json()

        poster_path = data.get('poster_path')

        if poster_path:
            return "https://image.tmdb.org/t/p/w500/" + poster_path

    except requests.exceptions.RequestException:
        return None

    return None


# Recommendation function
def recommend(movie):

    movie_index = movies[movies['title'] == movie].index[0]

    distances = similarity[movie_index]

    movies_list = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x: x[1]
    )[1:6]

    recommended_movies = []
    recommended_posters = []

    for i in movies_list:

        movie_id = movies.iloc[i[0]].id

        recommended_movies.append(movies.iloc[i[0]].title)

        recommended_posters.append(fetch_poster(movie_id))

    return recommended_movies, recommended_posters


# Website title
st.title("🎬 Movie Recommendation System")

st.write("Discover movies you'll love!")

# Movie selection
selected_movie = st.selectbox(
    "Select a movie:",
    movies['title'].values
)

# Recommend button
if st.button("Recommend"):

    names, posters = recommend(selected_movie)

    st.subheader("Recommended Movies")

    col1, col2, col3, col4, col5 = st.columns(5)

    columns = [col1, col2, col3, col4, col5]

    for col, name, poster in zip(columns, names, posters):

        with col:

            if poster:
                st.image(poster, use_container_width=True)
            else:
                st.write("Poster not available")

            st.markdown(f"**{name}**")
