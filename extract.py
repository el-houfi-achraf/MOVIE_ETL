"""
Extract module - Fetch movie data from OMDb API
"""
import requests
import time
import logging
from typing import List, Dict, Optional
from settings import OMDB_API_KEY, OMDB_BASE_URL, SAMPLE_MOVIES

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MovieExtractor:
    """Class to handle movie data extraction from OMDb API"""
    
    def __init__(self, api_key: str = OMDB_API_KEY):
        self.api_key = api_key
        self.base_url = OMDB_BASE_URL
        self.session = requests.Session()
        
    def fetch_movie_data(self, title: str) -> Optional[Dict]:
        """
        Fetch movie data for a specific title from OMDb API
        
        Args:
            title (str): Movie title to search for
            
        Returns:
            Optional[Dict]: Movie data if successful, None if failed
        """
        params = {
            'apikey': self.api_key,
            't': title,
            'plot': 'full'
        }
        
        try:
            response = self.session.get(self.base_url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get('Response') == 'True':
                logger.info(f"Successfully fetched data for: {title}")
                return data
            else:
                logger.warning(f"Movie not found: {title} - {data.get('Error', 'Unknown error')}")
                return None
                
        except requests.RequestException as e:
            logger.error(f"API request failed for {title}: {str(e)}")
            return None
        except ValueError as e:
            logger.error(f"JSON parsing failed for {title}: {str(e)}")
            return None
    
    def fetch_multiple_movies(self, movie_titles: List[str], delay: float = 0.5) -> List[Dict]:
        """
        Fetch data for multiple movies with rate limiting
        
        Args:
            movie_titles (List[str]): List of movie titles
            delay (float): Delay between API calls to respect rate limits
            
        Returns:
            List[Dict]: List of successfully fetched movie data
        """
        movies_data = []
        
        for title in movie_titles:
            movie_data = self.fetch_movie_data(title)
            if movie_data:
                movies_data.append(movie_data)
            
            # Rate limiting - be respectful to the API
            time.sleep(delay)
        
        logger.info(f"Successfully extracted {len(movies_data)} movies out of {len(movie_titles)} requested")
        return movies_data
    
    def validate_api_key(self) -> bool:
        """
        Validate if the API key is working
        
        Returns:
            bool: True if API key is valid, False otherwise
        """
        test_movie = "The Matrix"
        result = self.fetch_movie_data(test_movie)
        return result is not None


def extract_movies(movie_titles: List[str] = None) -> List[Dict]:
    """
    Main extraction function to fetch movie data
    
    Args:
        movie_titles (List[str], optional): List of movie titles. 
                                          Defaults to SAMPLE_MOVIES from settings.
    
    Returns:
        List[Dict]: List of movie data dictionaries
    """
    if movie_titles is None:
        movie_titles = SAMPLE_MOVIES
    
    extractor = MovieExtractor()
    
    # Validate API key first
    if not extractor.validate_api_key():
        logger.error("API key validation failed. Please check your OMDb API key in settings.py")
        return []
    
    logger.info(f"Starting extraction for {len(movie_titles)} movies...")
    movies_data = extractor.fetch_multiple_movies(movie_titles)
    
    return movies_data


if __name__ == "__main__":
    # Test the extraction module
    print("Testing movie extraction...")
    movies = extract_movies(['The Matrix', 'Inception'])
    
    for movie in movies:
        print(f"Extracted: {movie.get('Title')} ({movie.get('Year')})")
