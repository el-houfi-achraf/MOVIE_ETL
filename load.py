"""
Load module - Store processed movie data into SQLite database
"""
import sqlite3
import pandas as pd
import logging
from typing import Optional
from pathlib import Path
from settings import DATABASE_PATH

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MovieLoader:
    """Class to handle loading movie data into SQLite database"""
    
    def __init__(self, db_path: str = DATABASE_PATH):
        self.db_path = db_path
        self.ensure_database_exists()
    
    def ensure_database_exists(self):
        """Ensure the database file and directory exist"""
        db_file = Path(self.db_path)
        db_file.parent.mkdir(parents=True, exist_ok=True)
    
    def create_movies_table(self) -> bool:
        """
        Create the movies table with appropriate schema
        
        Returns:
            bool: True if successful, False otherwise
        """
        create_table_sql = """
        CREATE TABLE IF NOT EXISTS movies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            imdbID TEXT UNIQUE NOT NULL,
            Title TEXT NOT NULL,
            Year INTEGER,
            Rated TEXT,
            Released TEXT,
            Runtime REAL,
            Genre TEXT,
            Genre_list TEXT,
            Director TEXT,
            Writer TEXT,
            Actors TEXT,
            Actors_list TEXT,
            Plot TEXT,
            Language TEXT,
            Country TEXT,
            Awards TEXT,
            imdbRating REAL,
            imdbVotes REAL,
            Type TEXT,
            BoxOffice REAL,
            extracted_at TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute(create_table_sql)
                
                # Create indexes for better query performance
                indexes = [
                    "CREATE INDEX IF NOT EXISTS idx_movies_imdbID ON movies(imdbID)",
                    "CREATE INDEX IF NOT EXISTS idx_movies_title ON movies(Title)",
                    "CREATE INDEX IF NOT EXISTS idx_movies_year ON movies(Year)",
                    "CREATE INDEX IF NOT EXISTS idx_movies_rating ON movies(imdbRating)",
                    "CREATE INDEX IF NOT EXISTS idx_movies_genre ON movies(Genre)"
                ]
                
                for index_sql in indexes:
                    conn.execute(index_sql)
                
                conn.commit()
                logger.info("Movies table and indexes created successfully")
                return True
                
        except sqlite3.Error as e:
            logger.error(f"Error creating movies table: {str(e)}")
            return False
    
    def convert_lists_to_string(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Convert list columns to JSON strings for SQLite storage
        
        Args:
            df (pd.DataFrame): DataFrame with list columns
            
        Returns:
            pd.DataFrame: DataFrame with list columns as strings
        """
        df_copy = df.copy()
        
        list_columns = [col for col in df_copy.columns if col.endswith('_list')]
        
        for col in list_columns:
            if col in df_copy.columns:
                df_copy[col] = df_copy[col].apply(
                    lambda x: str(x) if x is not None else None
                )
        
        return df_copy
    
    def load_movies(self, movies_df: pd.DataFrame, if_exists: str = 'append') -> bool:
        """
        Load movies DataFrame into SQLite database
        
        Args:
            movies_df (pd.DataFrame): DataFrame containing movie data
            if_exists (str): How to behave if table exists ('append', 'replace', 'fail')
            
        Returns:
            bool: True if successful, False otherwise
        """
        if movies_df.empty:
            logger.warning("No movie data to load")
            return False
        
        try:
            # Ensure table exists
            if not self.create_movies_table():
                return False
            
            # Convert list columns to strings
            movies_df_clean = self.convert_lists_to_string(movies_df)
            
            # Handle duplicates if appending
            if if_exists == 'append':
                movies_df_clean = self.handle_duplicates(movies_df_clean)
            
            # Load data into database
            with sqlite3.connect(self.db_path) as conn:
                movies_df_clean.to_sql(
                    'movies', 
                    conn, 
                    if_exists=if_exists, 
                    index=False,
                    method='multi'
                )
                
                # Update the updated_at timestamp
                if if_exists == 'append':
                    conn.execute("""
                        UPDATE movies 
                        SET updated_at = CURRENT_TIMESTAMP 
                        WHERE imdbID IN ({})
                    """.format(','.join(['?' for _ in movies_df_clean['imdbID']])),
                    movies_df_clean['imdbID'].tolist())
                
                conn.commit()
                
            logger.info(f"Successfully loaded {len(movies_df_clean)} movies into database")
            return True
            
        except Exception as e:
            logger.error(f"Error loading movies into database: {str(e)}")
            return False
    
    def handle_duplicates(self, movies_df: pd.DataFrame) -> pd.DataFrame:
        """
        Handle duplicate movies when appending to existing table
        
        Args:
            movies_df (pd.DataFrame): New movies to insert
            
        Returns:
            pd.DataFrame: Movies DataFrame without existing duplicates
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                existing_ids = pd.read_sql_query(
                    "SELECT imdbID FROM movies", 
                    conn
                )['imdbID'].tolist()
            
            # Filter out movies that already exist
            new_movies = movies_df[~movies_df['imdbID'].isin(existing_ids)]
            
            if len(new_movies) < len(movies_df):
                logger.info(f"Filtered out {len(movies_df) - len(new_movies)} existing movies")
            
            return new_movies
            
        except Exception as e:
            logger.warning(f"Error checking for duplicates: {str(e)}. Loading all movies.")
            return movies_df
    
    def get_movie_count(self) -> int:
        """
        Get the total number of movies in the database
        
        Returns:
            int: Number of movies in database
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                result = conn.execute("SELECT COUNT(*) FROM movies").fetchone()
                return result[0] if result else 0
        except sqlite3.Error as e:
            logger.error(f"Error getting movie count: {str(e)}")
            return 0
    
    def get_movies_sample(self, limit: int = 5) -> pd.DataFrame:
        """
        Get a sample of movies from the database
        
        Args:
            limit (int): Number of movies to retrieve
            
        Returns:
            pd.DataFrame: Sample movies DataFrame
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                query = f"""
                SELECT Title, Year, imdbRating, Genre, Director 
                FROM movies 
                ORDER BY imdbRating DESC 
                LIMIT {limit}
                """
                return pd.read_sql_query(query, conn)
        except sqlite3.Error as e:
            logger.error(f"Error getting movies sample: {str(e)}")
            return pd.DataFrame()
    
    def get_database_info(self) -> dict:
        """
        Get information about the database
        
        Returns:
            dict: Database information
        """
        info = {
            'database_path': self.db_path,
            'database_exists': Path(self.db_path).exists(),
            'movie_count': 0,
            'table_exists': False
        }
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                # Check if movies table exists
                cursor = conn.execute("""
                    SELECT name FROM sqlite_master 
                    WHERE type='table' AND name='movies'
                """)
                info['table_exists'] = cursor.fetchone() is not None
                
                if info['table_exists']:
                    info['movie_count'] = self.get_movie_count()
        
        except sqlite3.Error as e:
            logger.error(f"Error getting database info: {str(e)}")
        
        return info


def load_movies(movies_df: pd.DataFrame, if_exists: str = 'append') -> bool:
    """
    Main loading function
    
    Args:
        movies_df (pd.DataFrame): DataFrame containing movie data
        if_exists (str): How to behave if table exists ('append', 'replace', 'fail')
        
    Returns:
        bool: True if successful, False otherwise
    """
    loader = MovieLoader()
    return loader.load_movies(movies_df, if_exists)


def get_database_stats() -> dict:
    """
    Get database statistics
    
    Returns:
        dict: Database statistics
    """
    loader = MovieLoader()
    return loader.get_database_info()


if __name__ == "__main__":
    # Test the loading module
    from extract import extract_movies
    from transform import transform_movies
    
    print("Testing movie loading...")
    
    # Get database info
    db_info = get_database_stats()
    print(f"Database info: {db_info}")
    
    # Test with sample data
    raw_movies = extract_movies(['The Matrix'])
    if raw_movies:
        transformed_df = transform_movies(raw_movies)
        if not transformed_df.empty:
            success = load_movies(transformed_df)
            if success:
                print("Movies loaded successfully!")
                
                # Show updated stats
                loader = MovieLoader()
                sample = loader.get_movies_sample(3)
                print(f"Sample movies:\n{sample}")
            else:
                print("Failed to load movies")
        else:
            print("No transformed data to load")
    else:
        print("No raw data to load")
