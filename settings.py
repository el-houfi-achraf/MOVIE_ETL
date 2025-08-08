"""
Configuration settings for the Movie ETL Pipeline
"""
import os

# OMDb API Configuration
OMDB_API_KEY = os.getenv('OMDB_API_KEY', '997e347e')
OMDB_BASE_URL = 'http://www.omdbapi.com/'

# Database Configuration
DATABASE_PATH = 'movies.db'

# Sample movie titles for testing (you can modify this list)
SAMPLE_MOVIES = [
    'The Shawshank Redemption',
    'The Godfather',
    'The Dark Knight',
    'Pulp Fiction',
    'Forrest Gump',
    'Inception',
    'The Matrix',
    'Interstellar',
    'The Lord of the Rings: The Return of the King',
    'Goodfellas',
    'The Avengers',
    'Titanic',
    'Jurassic Park',
    'Avatar',
    'The Lion King'
]

# Data cleaning configuration
REQUIRED_FIELDS = [
    'Title', 'Year', 'Rated', 'Released', 'Runtime', 
    'Genre', 'Director', 'Writer', 'Actors', 'Plot', 
    'Language', 'Country', 'Awards', 'imdbRating', 
    'imdbVotes', 'Type', 'BoxOffice'
]
