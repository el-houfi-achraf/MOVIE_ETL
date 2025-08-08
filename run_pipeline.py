"""
ETL Pipeline Orchestrator - Coordinates Extract, Transform, Load workflow
"""
import logging
import time
from typing import List, Optional
from pathlib import Path

from extract import extract_movies
from transform import transform_movies
from load import load_movies, get_database_stats
from settings import SAMPLE_MOVIES

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class MovieETLPipeline:
    """Main ETL Pipeline class to orchestrate the entire workflow"""
    
    def __init__(self):
        self.start_time = None
        self.end_time = None
        self.stats = {}
    
    def run_pipeline(self, movie_titles: Optional[List[str]] = None, 
                    if_exists: str = 'append') -> dict:
        """
        Run the complete ETL pipeline
        
        Args:
            movie_titles (Optional[List[str]]): List of movie titles to process.
                                              Defaults to SAMPLE_MOVIES.
            if_exists (str): How to handle existing data ('append', 'replace', 'fail')
            
        Returns:
            dict: Pipeline execution statistics
        """
        self.start_time = time.time()
        logger.info("Starting Movie ETL Pipeline...")
        
        if movie_titles is None:
            movie_titles = SAMPLE_MOVIES
        
        self.stats = {
            'pipeline_start_time': self.start_time,
            'requested_movies': len(movie_titles),
            'extracted_movies': 0,
            'transformed_movies': 0,
            'loaded_movies': 0,
            'success': False,
            'errors': [],
            'execution_time': 0
        }
        
        try:
            # Step 1: Extract
            logger.info(f"EXTRACT: Fetching data for {len(movie_titles)} movies...")
            raw_movies = extract_movies(movie_titles)
            self.stats['extracted_movies'] = len(raw_movies)
            
            if not raw_movies:
                error_msg = "No movies were successfully extracted"
                logger.error(error_msg)
                self.stats['errors'].append(error_msg)
                return self._finalize_stats()
            
            logger.info(f" EXTRACT: Successfully extracted {len(raw_movies)} movies")
            
            # Step 2: Transform
            logger.info("TRANSFORM: Cleaning and transforming movie data...")
            transformed_df = transform_movies(raw_movies)
            self.stats['transformed_movies'] = len(transformed_df)
            
            if transformed_df.empty:
                error_msg = "No movies passed transformation validation"
                logger.error(error_msg)
                self.stats['errors'].append(error_msg)
                return self._finalize_stats()
            
            logger.info(f"TRANSFORM: Successfully transformed {len(transformed_df)} movies")
            
            # Step 3: Load
            logger.info("LOAD: Storing data in SQLite database...")
            load_success = load_movies(transformed_df, if_exists=if_exists)
            
            if not load_success:
                error_msg = "Failed to load movies into database"
                logger.error(error_msg)
                self.stats['errors'].append(error_msg)
                return self._finalize_stats()
            
            self.stats['loaded_movies'] = len(transformed_df)
            logger.info(f"LOAD: Successfully loaded {len(transformed_df)} movies")
            
            # Pipeline completed successfully
            self.stats['success'] = True
            logger.info("ETL Pipeline completed successfully!")
            
        except Exception as e:
            error_msg = f"Pipeline failed with error: {str(e)}"
            logger.error(error_msg)
            self.stats['errors'].append(error_msg)
        
        return self._finalize_stats()
    
    def _finalize_stats(self) -> dict:
        """Finalize pipeline statistics"""
        self.end_time = time.time()
        self.stats['execution_time'] = round(self.end_time - self.start_time, 2)
        self.stats['pipeline_end_time'] = self.end_time
        
        return self.stats
    
    def print_pipeline_summary(self, stats: dict):
        """
        Print a formatted summary of pipeline execution
        
        Args:
            stats (dict): Pipeline execution statistics
        """
        print("\n" + "="*60)
        print("MOVIE ETL PIPELINE SUMMARY")
        print("="*60)
        
        print(f"Execution Time: {stats['execution_time']} seconds")
        print(f"Requested Movies: {stats['requested_movies']}")
        print(f"Extracted Movies: {stats['extracted_movies']}")
        print(f"Transformed Movies: {stats['transformed_movies']}")
        print(f"Loaded Movies: {stats['loaded_movies']}")
        
        if stats['success']:
            print(" Status: SUCCESS")
        else:
            print(" Status: FAILED")
            if stats['errors']:
                print(" Errors:")
                for error in stats['errors']:
                    print(f"   - {error}")
        
        # Database information
        db_info = get_database_stats()
        print(f"\n Database Info:")
        print(f"   - Path: {db_info['database_path']}")
        print(f"   - Total Movies: {db_info['movie_count']}")
        print(f"   - Table Exists: {db_info['table_exists']}")
        
        print("="*60)
    
    def run_incremental_update(self, new_movie_titles: List[str]) -> dict:
        """
        Run an incremental update with new movies
        
        Args:
            new_movie_titles (List[str]): New movie titles to add
            
        Returns:
            dict: Update execution statistics
        """
        logger.info(f" Running incremental update for {len(new_movie_titles)} new movies...")
        return self.run_pipeline(new_movie_titles, if_exists='append')
    
    def rebuild_database(self, movie_titles: Optional[List[str]] = None) -> dict:
        """
        Rebuild the entire database from scratch
        
        Args:
            movie_titles (Optional[List[str]]): Movie titles to process
            
        Returns:
            dict: Rebuild execution statistics
        """
        logger.info(" Rebuilding database from scratch...")
        return self.run_pipeline(movie_titles, if_exists='replace')


def run_etl_pipeline(movie_titles: Optional[List[str]] = None) -> dict:
    """
    Convenience function to run the ETL pipeline
    
    Args:
        movie_titles (Optional[List[str]]): Movie titles to process
        
    Returns:
        dict: Pipeline execution statistics
    """
    pipeline = MovieETLPipeline()
    stats = pipeline.run_pipeline(movie_titles)
    pipeline.print_pipeline_summary(stats)
    return stats


def main():
    """Main function to run the pipeline with default settings"""
    print(" Movie ETL Pipeline")
    print("=" * 40)
    
    # Check if user wants to use custom movie list
    use_custom = input("Use custom movie list? (y/n): ").lower().strip() == 'y'
    
    if use_custom:
        print("Enter movie titles (one per line, empty line to finish):")
        custom_movies = []
        while True:
            title = input().strip()
            if not title:
                break
            custom_movies.append(title)
        
        if custom_movies:
            movie_titles = custom_movies
        else:
            print("No custom movies entered, using default list...")
            movie_titles = None
    else:
        movie_titles = None
    
    # Run the pipeline
    stats = run_etl_pipeline(movie_titles)
    
    if stats['success']:
        print(f"\nPipeline completed successfully!")
        print(f"Processed {stats['loaded_movies']} movies in {stats['execution_time']} seconds")
    else:
        print(f"\n Pipeline failed. Check the logs for details.")


if __name__ == "__main__":
    main()
