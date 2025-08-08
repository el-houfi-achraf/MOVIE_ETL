"""
Transform module - Clean and transform raw movie data
"""
import pandas as pd
import re
import logging
from typing import List, Dict, Optional
from datetime import datetime
from settings import REQUIRED_FIELDS

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MovieTransformer:
    """Class to handle movie data transformation and cleaning"""
    
    def __init__(self):
        self.required_fields = REQUIRED_FIELDS
    
    def clean_numeric_field(self, value: str, field_name: str) -> Optional[float]:
        """
        Clean and convert numeric fields
        
        Args:
            value (str): Raw value from API
            field_name (str): Name of the field for logging
            
        Returns:
            Optional[float]: Cleaned numeric value or None
        """
        if not value or value == 'N/A':
            return None
        
        try:
            # Handle IMDb rating
            if field_name == 'imdbRating':
                return float(value)
            
            # Handle IMDb votes (remove commas)
            elif field_name == 'imdbVotes':
                clean_value = re.sub(r'[,\s]', '', value)
                return float(clean_value)
            
            # Handle box office (extract numbers from currency format)
            elif field_name == 'BoxOffice':
                # Extract numbers from strings like "$123,456,789"
                numbers = re.findall(r'[\d,]+', value)
                if numbers:
                    clean_value = re.sub(r'[,\s]', '', numbers[0])
                    return float(clean_value)
                return None
            
            # Handle runtime (extract minutes)
            elif field_name == 'Runtime':
                # Extract numbers from strings like "148 min"
                numbers = re.findall(r'\d+', value)
                if numbers:
                    return float(numbers[0])
                return None
                
        except (ValueError, TypeError) as e:
            logger.warning(f"Could not convert {field_name} '{value}' to numeric: {str(e)}")
            return None
    
    def clean_year(self, year_str: str) -> Optional[int]:
        """
        Clean and convert year field
        
        Args:
            year_str (str): Raw year from API
            
        Returns:
            Optional[int]: Cleaned year or None
        """
        if not year_str or year_str == 'N/A':
            return None
        
        try:
            # Extract 4-digit year from strings like "2010" or "2010–2014"
            year_match = re.search(r'\b(19|20)\d{2}\b', year_str)
            if year_match:
                return int(year_match.group())
            return None
        except (ValueError, TypeError):
            logger.warning(f"Could not convert year '{year_str}' to integer")
            return None
    
    def clean_date(self, date_str: str) -> Optional[str]:
        """
        Clean and standardize date field
        
        Args:
            date_str (str): Raw date from API
            
        Returns:
            Optional[str]: Cleaned date in YYYY-MM-DD format or None
        """
        if not date_str or date_str == 'N/A':
            return None
        
        try:
            # Try to parse common date formats
            for fmt in ['%d %b %Y', '%B %d, %Y', '%Y-%m-%d']:
                try:
                    date_obj = datetime.strptime(date_str, fmt)
                    return date_obj.strftime('%Y-%m-%d')
                except ValueError:
                    continue
            
            logger.warning(f"Could not parse date '{date_str}'")
            return date_str  # Return original if parsing fails
            
        except Exception as e:
            logger.warning(f"Error processing date '{date_str}': {str(e)}")
            return None
    
    def clean_list_field(self, value: str) -> List[str]:
        """
        Clean fields that contain comma-separated lists (like Genre, Actors)
        
        Args:
            value (str): Raw comma-separated string
            
        Returns:
            List[str]: List of cleaned items
        """
        if not value or value == 'N/A':
            return []
        
        # Split by comma and clean each item
        items = [item.strip() for item in value.split(',')]
        return [item for item in items if item]
    
    def transform_single_movie(self, movie_data: Dict) -> Dict:
        """
        Transform a single movie's data
        
        Args:
            movie_data (Dict): Raw movie data from API
            
        Returns:
            Dict: Cleaned and transformed movie data
        """
        transformed = {}
        
        # Basic string fields (no transformation needed)
        string_fields = ['Title', 'Rated', 'Director', 'Writer', 'Plot', 'Language', 'Country', 'Awards', 'Type']
        for field in string_fields:
            value = movie_data.get(field, 'N/A')
            transformed[field] = value if value != 'N/A' else None
        
        # Numeric fields
        numeric_fields = ['imdbRating', 'imdbVotes', 'BoxOffice', 'Runtime']
        for field in numeric_fields:
            transformed[field] = self.clean_numeric_field(movie_data.get(field), field)
        
        # Year field
        transformed['Year'] = self.clean_year(movie_data.get('Year'))
        
        # Date field
        transformed['Released'] = self.clean_date(movie_data.get('Released'))
        
        # List fields
        list_fields = ['Genre', 'Actors']
        for field in list_fields:
            transformed[f'{field}_list'] = self.clean_list_field(movie_data.get(field))
            transformed[field] = movie_data.get(field) if movie_data.get(field) != 'N/A' else None
        
        # Add metadata
        transformed['extracted_at'] = datetime.now().isoformat()
        transformed['imdbID'] = movie_data.get('imdbID')
        
        return transformed
    
    def validate_movie_data(self, movie_data: Dict) -> bool:
        """
        Validate if movie data has minimum required fields
        
        Args:
            movie_data (Dict): Transformed movie data
            
        Returns:
            bool: True if valid, False otherwise
        """
        required_core_fields = ['Title', 'Year', 'imdbID']
        
        for field in required_core_fields:
            if not movie_data.get(field):
                logger.warning(f"Movie data missing required field: {field}")
                return False
        
        return True
    
    def transform_movies(self, movies_data: List[Dict]) -> pd.DataFrame:
        """
        Transform a list of movies data into a clean DataFrame
        
        Args:
            movies_data (List[Dict]): List of raw movie data from API
            
        Returns:
            pd.DataFrame: Cleaned and transformed movies DataFrame
        """
        if not movies_data:
            logger.warning("No movie data to transform")
            return pd.DataFrame()
        
        logger.info(f"Starting transformation of {len(movies_data)} movies...")
        
        transformed_movies = []
        
        for movie_data in movies_data:
            try:
                transformed_movie = self.transform_single_movie(movie_data)
                
                if self.validate_movie_data(transformed_movie):
                    transformed_movies.append(transformed_movie)
                else:
                    logger.warning(f"Skipping invalid movie: {movie_data.get('Title', 'Unknown')}")
                    
            except Exception as e:
                logger.error(f"Error transforming movie {movie_data.get('Title', 'Unknown')}: {str(e)}")
                continue
        
        if not transformed_movies:
            logger.warning("No valid movies after transformation")
            return pd.DataFrame()
        
        # Create DataFrame
        df = pd.DataFrame(transformed_movies)
        
        # Additional DataFrame-level cleaning
        df = self.clean_dataframe(df)
        
        logger.info(f"Successfully transformed {len(df)} movies")
        return df
    
    def clean_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Additional cleaning operations at DataFrame level
        
        Args:
            df (pd.DataFrame): Raw transformed DataFrame
            
        Returns:
            pd.DataFrame: Final cleaned DataFrame
        """
        if df.empty:
            return df
        
        # Remove duplicates based on imdbID
        initial_count = len(df)
        df = df.drop_duplicates(subset=['imdbID'], keep='first')
        
        if len(df) < initial_count:
            logger.info(f"Removed {initial_count - len(df)} duplicate movies")
        
        # Sort by IMDb rating (descending), then by year
        if 'imdbRating' in df.columns:
            df = df.sort_values(['imdbRating', 'Year'], ascending=[False, False], na_position='last')
        
        # Reset index
        df = df.reset_index(drop=True)
        
        return df


def transform_movies(movies_data: List[Dict]) -> pd.DataFrame:
    """
    Main transformation function
    
    Args:
        movies_data (List[Dict]): List of raw movie data from extraction
        
    Returns:
        pd.DataFrame: Cleaned and transformed movies DataFrame
    """
    transformer = MovieTransformer()
    return transformer.transform_movies(movies_data)


if __name__ == "__main__":
    # Test the transformation module
    from extract import extract_movies
    
    print("Testing movie transformation...")
    raw_movies = extract_movies(['The Matrix'])
    
    if raw_movies:
        transformed_df = transform_movies(raw_movies)
        print(f"Transformed DataFrame shape: {transformed_df.shape}")
        print(f"Columns: {list(transformed_df.columns)}")
        
        if not transformed_df.empty:
            print(f"Sample movie: {transformed_df.iloc[0]['Title']}")
    else:
        print("No movies to transform")
