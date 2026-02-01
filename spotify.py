
import streamlit as st
import json
import os
import time
import pandas as pd
import random

# ========================= 1. SYSTEM CONFIG =========================
st.set_page_config(
    page_title="Spotify",
    layout="wide",
    page_icon="🎧",
    initial_sidebar_state="expanded"
)

# ========================= 2. SPOTIFY THEME CSS =========================
STYLING = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    /* Spotify Dark Mode Background */
    .stApp {
        background-color: #121212;
        color: white;
    }

    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: #000000 !important;
        border-right: 1px solid #282828;
    }

    /* Input Fields & Buttons */
    .stTextInput>div>div>input, .stSelectbox>div>div>div {
        background-color: #2A2A2A !important;
        color: white !important;
        border: 1px solid #3E3E3E !important;
    }

    /* The Spotify Green Button */
    div.stButton > button {
        background-color: #1DB954 !important;
        color: white !important;
        border-radius: 50px !important;
        padding: 0.5rem 2rem !important;
        font-weight: 700 !important;
        border: none !important;
        transition: transform 0.2s ease !important;
    }
    
    div.stButton > button:hover {
        transform: scale(1.05) !important;
        background-color: #1ed760 !important;
    }

    /* Hide Streamlit elements for a cleaner look */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
"""
st.markdown(STYLING, unsafe_allow_html=True)

# ========================= 3. BACKEND LOGIC =========================

DATA_FILE = "music_data.json"
MUSIC_FOLDER = "music_files"

if not os.path.exists(MUSIC_FOLDER):
    os.makedirs(MUSIC_FOLDER)

class Song:
    def __init__(self, id, title, artist, genre, rating, cover_url, audio_source=None, is_local=False):
        self.id = id
        self.title = title
        self.artist = artist
        self.genre = genre
        self.rating = rating
        self.cover_url = cover_url
        self.audio_source = audio_source or "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3"
        self.is_local = is_local
        self.next = None
        self.prev = None

    def to_dict(self):
        return {
            "id": self.id, "title": self.title, "artist": self.artist,
            "genre": self.genre, "rating": self.rating, 
            "cover_url": self.cover_url, "audio_source": self.audio_source,
            "is_local": self.is_local
        }

class MusicLibrary:
    def __init__(self):
        self.head = None
        self.current = None
        self.load_data()

    def add_song(self, song_obj):
        if not self.head:
            self.head = song_obj
            self.head.next = self.head
            self.head.prev = self.head
            self.current = self.head
        else:
            tail = self.head.prev
            tail.next = song_obj
            song_obj.prev = tail
            song_obj.next = self.head
            self.head.prev = song_obj
        self.save_data()

    def get_all(self):
        songs = []
        if not self.head: return songs
        curr = self.head
        while True:
            songs.append(curr)
            curr = curr.next
            if curr == self.head: break
        return songs

    def save_data(self):
        with open(DATA_FILE, "w") as f:
            json.dump([s.to_dict() for s in self.get_all()], f)

    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r") as f:
                    for d in json.load(f):
                        self.add_song(Song(**d))
            except: pass

# ========================= 4. APP UI =========================

if 'lib' not in st.session_state:
    st.session_state.lib = MusicLibrary()

lib = st.session_state.lib

# --- SIDEBAR (SPOTIFY PLAYER) ---
with st.sidebar:
    st.markdown("<h1 style='color:#1DB954;'>Spotify Pro</h1>", unsafe_allow_html=True)
    page = st.selectbox("Menu", ["🏠 Home", "📊 Library Stats", "📤 Add Music", "⚙ Settings"])
    
    st.markdown("---")
    if lib.current:
        st.image(lib.current.cover_url, width=250)
        st.subheader(lib.current.title)
        st.markdown(f"<p style='color:#b3b3b3;'>{lib.current.artist}</p>", unsafe_allow_html=True)
        
        # Player Controls
        col1, col2, col3 = st.columns(3)
        if col1.button("⏮"):
            lib.current = lib.current.prev
            st.rerun()
        col2.button("⏸")
        if col3.button("⏭"):
            lib.current = lib.current.next
            st.rerun()
            
        st.audio(lib.current.audio_source)
    else:
        st.info("Pick a song to start listening.")

# --- PAGE: HOME (DISCOVER) ---
if page == "🏠 Home":
    st.markdown("## Good evening")
    
    songs = lib.get_all()
    if not songs:
        st.info("Your library is empty. Add songs or load Demo Data in Settings.")
    
    # Spotify-style grid using native Streamlit containers (Fixes HTML bug)
    cols = st.columns(4)
    for i, s in enumerate(songs):
        with cols[i % 4]:
            with st.container(border=True):
                st.image(s.cover_url, use_container_width=True)
                st.markdown(f"**{s.title}**")
                st.markdown(f"<p style='color:#b3b3b3; font-size:14px;'>{s.artist}</p>", unsafe_allow_html=True)
                
                # Hidden play button that spans the card width
                if st.button("Play", key=f"p_{s.id}", use_container_width=True):
                    lib.current = s
                    st.rerun()

# --- PAGE: UPLOAD ---
elif page == "📤 Add Music":
    st.markdown("## Upload New Track")
    with st.container(border=True):
        with st.form("upload_form", clear_on_submit=True):
            t = st.text_input("Song Name")
            a = st.text_input("Artist")
            g = st.selectbox("Genre", ["Pop", "Phonk", "Rock", "Lofi", "Jazz"])
            r = st.slider("Rating", 1.0, 5.0, 5.0)
            file = st.file_uploader("Upload MP3", type=["mp3"])
            
            if st.form_submit_button("Add to Playlist"):
                if t and a:
                    path = "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3"
                    is_local = False
                    if file:
                        path = os.path.join(MUSIC_FOLDER, file.name)
                        with open(path, "wb") as f: f.write(file.getbuffer())
                        is_local = True
                    
                    new_s = Song(int(time.time()), t, a, g, r, f"https://picsum.photos/seed/{random.randint(1,1000)}/400", path, is_local)
                    lib.add_song(new_s)
                    st.success("Track added!")
                    st.rerun()

# --- PAGE: STATS ---
elif page == "📊 Library Stats":
    st.markdown("## Your Analytics")
    songs = lib.get_all()
    if songs:
        df = pd.DataFrame([s.to_dict() for s in songs])
        c1, c2, c3 = st.columns(3)
        c1.metric("Songs", len(df))
        c2.metric("Avg Rating", f"{df['rating'].mean():.1f} ⭐")
        c3.metric("Local Files", int(df['is_local'].sum()))
        
        st.bar_chart(df['genre'].value_counts(), color="#1DB954")
    else:
        st.info("No data yet.")

# --- PAGE: SETTINGS ---
elif page == "⚙ Settings":
    st.markdown("## App Settings")
    if st.button("🚀 Load Spotify Demo Pack"):
        demos = [
            Song(101, "Starboy", "The Weeknd", "Pop", 5.0, "https://picsum.photos/seed/starboy/400"),
            Song(102, "Levitating", "Dua Lipa", "Pop", 4.5, "https://picsum.photos/seed/dua/400"),
            Song(103, "Heat Waves", "Glass Animals", "Alternative", 4.8, "https://picsum.photos/seed/heat/400"),
            Song(104, "Circle", "Post Malone", "Pop", 4.9, "https://picsum.photos/seed/post/400")
        ]
        for d in demos: lib.add_song(d)
        st.rerun()
    
    if st.button("🗑 Reset Library"):
        if os.path.exists(DATA_FILE): os.remove(DATA_FILE)
        st.session_state.lib = MusicLibrary()
        st.rerun()