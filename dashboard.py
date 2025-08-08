"""
Streamlit Dashboard - Interactive visualization and exploration of movie data
"""
import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import logging
from pathlib import Path
from typing import Optional, List
import ast

from settings import DATABASE_PATH
from load import MovieLoader

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title=" Movie Analytics Dashboard",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)


class MovieDashboard:
    """Class to handle dashboard functionality"""
    
    def __init__(self, db_path: str = DATABASE_PATH):
        self.db_path = db_path
        self.loader = MovieLoader(db_path)
    
    def load_data(self) -> Optional[pd.DataFrame]:
        """Load movie data from database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                query = """
                SELECT * FROM movies 
                ORDER BY imdbRating DESC, Year DESC
                """
                df = pd.read_sql_query(query, conn)
                
                # Parse list columns
                if 'Genre_list' in df.columns:
                    df['Genre_list'] = df['Genre_list'].apply(self._safe_eval)
                if 'Actors_list' in df.columns:
                    df['Actors_list'] = df['Actors_list'].apply(self._safe_eval)
                
                return df
        except Exception as e:
            st.error(f"Error loading data: {str(e)}")
            return None
    
    def _safe_eval(self, x):
        """Safely evaluate string representation of lists"""
        if pd.isna(x) or x is None:
            return []
        try:
            return ast.literal_eval(x) if isinstance(x, str) else x
        except:
            return []
    
    def get_database_stats(self) -> dict:
        """Get database statistics"""
        return self.loader.get_database_info()
    
    def create_rating_distribution(self, df: pd.DataFrame):
        """Create IMDb rating distribution chart"""
        valid_ratings = df[df['imdbRating'].notna()]
        
        fig = px.histogram(
            valid_ratings, 
            x='imdbRating',
            nbins=20,
            title="IMDb Rating Distribution",
            labels={'imdbRating': 'IMDb Rating', 'count': 'Number of Movies'},
            color_discrete_sequence=['#1f77b4']
        )
        
        fig.update_layout(
            height=400,
            showlegend=False,
            xaxis_title="IMDb Rating",
            yaxis_title="Number of Movies"
        )
        
        return fig
    
    def create_movies_by_year(self, df: pd.DataFrame):
        """Create movies by year chart"""
        valid_years = df[df['Year'].notna()]
        year_counts = valid_years['Year'].value_counts().sort_index()
        
        fig = px.line(
            x=year_counts.index,
            y=year_counts.values,
            title="Movies by Year",
            labels={'x': 'Year', 'y': 'Number of Movies'},
            markers=True
        )
        
        fig.update_layout(
            height=400,
            xaxis_title="Year",
            yaxis_title="Number of Movies"
        )
        
        return fig
    
    def create_genre_analysis(self, df: pd.DataFrame):
        """Create genre analysis charts"""
        # Extract all genres
        all_genres = []
        for genres_list in df['Genre_list'].dropna():
            if isinstance(genres_list, list):
                all_genres.extend(genres_list)
        
        if not all_genres:
            return None
        
        genre_counts = pd.Series(all_genres).value_counts().head(10)
        
        fig = px.bar(
            x=genre_counts.values,
            y=genre_counts.index,
            orientation='h',
            title="🎭 Top 10 Movie Genres",
            labels={'x': 'Number of Movies', 'y': 'Genre'},
            color=genre_counts.values,
            color_continuous_scale='viridis'
        )
        
        fig.update_layout(
            height=500,
            showlegend=False,
            yaxis={'categoryorder': 'total ascending'}
        )
        
        return fig
    
    def create_rating_vs_year_scatter(self, df: pd.DataFrame):
        """Create rating vs year scatter plot"""
        valid_data = df[(df['imdbRating'].notna()) & (df['Year'].notna())]
        
        fig = px.scatter(
            valid_data,
            x='Year',
            y='imdbRating',
            size='imdbVotes',
            hover_name='Title',
            hover_data=['Director', 'Genre'],
            title="🎯 IMDb Rating vs Year (Size = Number of Votes)",
            labels={'Year': 'Release Year', 'imdbRating': 'IMDb Rating'},
            color='imdbRating',
            color_continuous_scale='viridis'
        )
        
        fig.update_layout(height=500)
        
        return fig
    
    def create_top_movies_table(self, df: pd.DataFrame, n: int = 10):
        """Create top movies table"""
        top_movies = df[df['imdbRating'].notna()].head(n)
        
        display_df = top_movies[[
            'Title', 'Year', 'imdbRating', 'Genre', 'Director', 'Runtime'
        ]].copy()
        
        display_df['Runtime'] = display_df['Runtime'].apply(
            lambda x: f"{int(x)} min" if pd.notna(x) else "N/A"
        )
        
        return display_df


def main():
    """Main dashboard function"""
    
    # Title and header
    st.title("Movie Analytics Dashboard")
    st.markdown("---")
    
    # Initialize dashboard
    dashboard = MovieDashboard()
    
    # Check if database exists
    db_stats = dashboard.get_database_stats()
    
    if not db_stats['database_exists'] or not db_stats['table_exists']:
        st.error("No movie database found!")
        st.info("Please run the ETL pipeline first to collect and store movie data.")
        st.code("python run_pipeline.py", language="bash")
        return
    
    # Load data
    with st.spinner("Loading movie data..."):
        df = dashboard.load_data()
    
    if df is None or df.empty:
        st.error("No movie data available in the database.")
        return
    
    # Sidebar filters
    st.sidebar.header("Filters")
    
    # Year filter
    if df['Year'].notna().any():
        min_year = int(df['Year'].min())
        max_year = int(df['Year'].max())
        
        # Only show slider if there's more than one unique year
        if min_year < max_year:
            year_range = st.sidebar.slider(
                "Release Year Range",
                min_value=min_year,
                max_value=max_year,
                value=(min_year, max_year)
            )
            df = df[(df['Year'] >= year_range[0]) & (df['Year'] <= year_range[1])]
        else:
            st.sidebar.write(f"Year: {min_year}")
    
    # Rating filter
    if df['imdbRating'].notna().any():
        min_rating = float(df['imdbRating'].min())
        max_rating = float(df['imdbRating'].max())
        
        # Only show slider if there's a range of ratings
        if min_rating < max_rating:
            rating_range = st.sidebar.slider(
                "IMDb Rating Range",
                min_value=0.0,
                max_value=10.0,
                value=(max(0.0, min_rating), min(10.0, max_rating)),
                step=0.1
            )
            df = df[(df['imdbRating'] >= rating_range[0]) & (df['imdbRating'] <= rating_range[1])]
        else:
            st.sidebar.write(f"IMDb Rating: {min_rating}")
    
    # Genre filter
    all_genres = set()
    for genres_list in df['Genre_list'].dropna():
        if isinstance(genres_list, list):
            all_genres.update(genres_list)
    
    if all_genres:
        selected_genres = st.sidebar.multiselect(
            "Select Genres",
            options=sorted(all_genres),
            default=[]
        )
        
        if selected_genres:
            df = df[df['Genre_list'].apply(
                lambda x: any(genre in (x if isinstance(x, list) else []) for genre in selected_genres)
            )]
    
    # Main dashboard content
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Movies", len(df))
    with col2:
        avg_rating = df['imdbRating'].mean() if df['imdbRating'].notna().any() else 0
        st.metric("Average Rating", f"{avg_rating:.1f}")
    with col3:
        latest_year = df['Year'].max() if df['Year'].notna().any() else "N/A"
        st.metric("Latest Movie", int(latest_year) if latest_year != "N/A" else "N/A")
    with col4:
        total_runtime = df['Runtime'].sum() if df['Runtime'].notna().any() else 0
        st.metric("Total Runtime", f"{total_runtime:.0f} min")
    
    st.markdown("---")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        # Rating distribution
        rating_fig = dashboard.create_rating_distribution(df)
        if rating_fig:
            st.plotly_chart(rating_fig, use_container_width=True)
    
    with col2:
        # Movies by year
        year_fig = dashboard.create_movies_by_year(df)
        if year_fig:
            st.plotly_chart(year_fig, use_container_width=True)
    
    # Genre analysis
    genre_fig = dashboard.create_genre_analysis(df)
    if genre_fig:
        st.plotly_chart(genre_fig, use_container_width=True)
    
    # Rating vs Year scatter
    scatter_fig = dashboard.create_rating_vs_year_scatter(df)
    if scatter_fig:
        st.plotly_chart(scatter_fig, use_container_width=True)
    
    st.markdown("---")
    
    # Top movies table
    st.subheader("Top Movies")
    n_movies = st.selectbox("Number of movies to display", [10, 20, 50], index=0)
    top_movies_table = dashboard.create_top_movies_table(df, n_movies)
    st.dataframe(top_movies_table, use_container_width=True)
    
    # Search functionality
    st.markdown("---")
    st.subheader("Search Movies")
    search_term = st.text_input("Search by title, director, or actor:")
    
    if search_term:
        search_results = df[
            df['Title'].str.contains(search_term, case=False, na=False) |
            df['Director'].str.contains(search_term, case=False, na=False) |
            df['Actors'].str.contains(search_term, case=False, na=False)
        ]
        
        if not search_results.empty:
            display_results = search_results[[
                'Title', 'Year', 'imdbRating', 'Genre', 'Director'
            ]].head(10)
            st.dataframe(display_results, use_container_width=True)
        else:
            st.info("No movies found matching your search.")
    
    # Database info in sidebar
    st.sidebar.markdown("---")
    st.sidebar.subheader("Database Info")
    st.sidebar.info(f"""
    **Path:** {db_stats['database_path']}  
    **Total Movies:** {db_stats['movie_count']}  
    **Table Exists:** {db_stats['table_exists']}
    """)
    
    # Data refresh button
    if st.sidebar.button("Refresh Data"):
        st.experimental_rerun()


if __name__ == "__main__":
    main()
