import streamlit as st
import requests



TMDB_API_KEY = "05951956d0da285169a2d49413e5d762"




if not TMDB_API_KEY or TMDB_API_KEY == "":
    st.error(" API key is missing or still set to placeholder text!\nEdit the line TMDB_API_KEY = \"...\" at the top of the file.")
    st.stop()

# APP title
st.set_page_config(
    page_title="Moodvie",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("Moodvie — Mood-Based Movie Recommender")
st.markdown("Pick a **mood** or any **genres** → get real movie posters, ratings & descriptions from TMDB")

#MOOD: GENRE MAPPING
mood_to_genres = {
    "Happy": [35, 10751],         
    "Thrilled": [28, 12],           
    "Scared": [27, 53],             
    "Romantic": [10749],
    "Curious": [878, 9648],      
    "Sad": [18],                  
    "Inspired": [99, 36],                     
    "Adventurous": [14, 12],               
}


@st.cache_data(show_spinner=False)
def get_genre_dict():
    """Fetch genre names → IDs once"""
    url = f"https://api.themoviedb.org/3/genre/movie/list?api_key={TMDB_API_KEY}&language=en-US"
    try:
        r = requests.get(url, timeout=8)
        r.raise_for_status()
        genres = r.json()["genres"]
        return {g["name"]: g["id"] for g in genres}
    except Exception as e:
        st.error(f"Could not load genres → {str(e)}")
        return {}

@st.cache_data(show_spinner=False)
def fetch_movies(genre_ids=None, endpoint="discover", query=None, num=12):
    """Central function — all TMDB calls go through here"""
    base = "https://api.themoviedb.org/3"
    
    params = {"api_key": TMDB_API_KEY, "language": "en-US"}

    if endpoint == "discover" and genre_ids:
        params["with_genres"] = ",".join(map(str, genre_ids))
        params["sort_by"] = "popularity.desc"
        url = f"{base}/discover/movie"
    elif endpoint == "trending":
        url = f"{base}/trending/movie/day"
    elif endpoint == "top_rated":
        url = f"{base}/movie/top_rated"
    elif endpoint == "search" and query:
        params["query"] = query
        url = f"{base}/search/movie"
    else:
        return []

    try:
        r = requests.get(url, params=params, timeout=10)
        r.raise_for_status()
        return r.json().get("results", [])[:num]
    except Exception as e:
        st.error(f"TMDB API error: {str(e)}")
        return []

def display_movies(movies):
    if not movies:
        st.warning("No movies found for this selection.")
        return

    st.success(f"Showing {len(movies)} movies")

    for i in range(0, len(movies), 4):
        cols = st.columns(4)
        for j, col in enumerate(cols):
            if i + j < len(movies):
                m = movies[i + j]
                with col:
                    poster = m.get("poster_path")
                    if poster:
                        st.image(f"https://image.tmdb.org/t/p/w500{poster}", use_column_width=True)
                    else:
                        st.markdown("No poster")

                    st.subheader(m["title"])

                    rating = m.get("vote_average", "—")
                    year = m.get("release_date", "—")[:4] if m.get("release_date") else "—"
                    st.caption(f"⭐ {rating}  |  {year}")

                    with st.expander("Overview"):
                        st.write(m.get("overview", "No description Available."))

                    st.markdown(f"[→ TMDB page](https://www.themoviedb.org/movie/{m['id']})")



#TABS

tab1, tab2, tab3, tab4 = st.tabs([
    "🎬 By Mood / Genres",
    "🔥 Trending Today",
    "🏆 Top Rated",
    "🔍 Search Title"
])

with tab1:
    st.subheader("Choose your vibe")

    rec_type = st.radio("Mode", ["Pick a Mood", "Choose any Genres"], horizontal=True)

    selected_genre_ids = []

    if rec_type == "Pick a Mood":
        mood = st.selectbox("Mood", list(mood_to_genres.keys()))
        selected_genre_ids = mood_to_genres[mood]
    else:
        genre_dict = get_genre_dict()
        if genre_dict:
            selected = st.multiselect (
                "Select one or more genres",
                options=sorted(genre_dict.keys()),
                default=["Action", "Adventure"]
            )
            selected_genre_ids = [genre_dict[g] for g in selected]

    num = st.slider("How many movies?", 6, 20, 12)

    if st.button("Get Recommendations", type="primary"):
        if selected_genre_ids:
            movies = fetch_movies(genre_ids=selected_genre_ids, num=num)
            display_movies(movies)
        else:
            st.warning("Select at least one mood or genre")


with tab2:
    st.subheader("Trending Movies Right Now")
    num_t = st.slider("Movies to show", 6, 20, 12, key="t_num")
    if st.button("Load Trending", type="primary", key="btn_trend"):
        movies = fetch_movies(endpoint="trending", num=num_t)
        display_movies(movies)


with tab3:
    st.subheader("All-Time Top Rated")
    num_top = st.slider("Movies to show", 6, 20, 12, key="top_num")
    if st.button("Load Top Rated", type="primary", key="btn_top"):
        movies = fetch_movies(endpoint="top_rated", num=num_top)
        display_movies(movies)


with tab4:
    st.subheader("Search by Title")
    q = st.text_input("Movie name")
    if st.button("Search", type="primary") and q.strip():
        movies = fetch_movies(endpoint="search", query=q.strip(), num=12)
        display_movies(movies)


st.divider()
st.caption("Moodvie • Powered by TMDB • For personal / learning use only 🍿")