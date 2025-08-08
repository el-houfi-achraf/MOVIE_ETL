# 🎬 Movie ETL Pipeline

A lightweight data engineering pipeline that collects movie data from the OMDb API, cleans and transforms it with Pandas, stores it in a SQLite database, and visualizes it through an interactive Streamlit dashboard.

## 🎯 Project Overview

This project demonstrates a complete **Extract → Transform → Load (ETL)** workflow:

- **Extract** – Fetch movie details from the OMDb REST API
- **Transform** – Clean, format, and prepare data for analysis using Pandas
- **Load** – Store processed data in a SQLite database
- **Visualize** – Explore data through an interactive Streamlit dashboard

Perfect for learning data engineering concepts including ETL design, API integration, database management, and interactive dashboarding.

## 📁 Project Structure

```
movie_etl_pipeline/
│
├── extract.py         # Extract movie data from OMDb API
├── transform.py       # Clean & transform raw movie data
├── load.py            # Store data into SQLite database
├── run_pipeline.py    # Orchestrates complete ETL workflow
├── dashboard.py       # Interactive Streamlit dashboard
├── settings.py        # Configuration (API key, database path)
├── requirements.txt   # Python dependencies
├── README.md          # This documentation
└── movies.db          # SQLite database (created after first run)
```

## 🚀 Quick Start

### 1. Prerequisites

- Python 3.8 or higher
- OMDb API key (free at https://www.omdbapi.com/)

### 2. Installation

```bash
# Clone or download the project
cd movie_etl_pipeline

# Install dependencies
pip install -r requirements.txt
```

### 3. Configuration

Edit `settings.py` to add your OMDb API key:

```python
OMDB_API_KEY = 'your_actual_api_key_here'
```

Or set it as an environment variable:

```bash
# Windows
set OMDB_API_KEY=your_actual_api_key_here

# Linux/Mac
export OMDB_API_KEY=your_actual_api_key_here
```

### 4. Run the ETL Pipeline

```bash
python run_pipeline.py
```

This will:

- Extract data for sample movies from OMDb API
- Clean and transform the data
- Store it in a SQLite database (`movies.db`)

### 5. Launch the Dashboard

```bash
streamlit run dashboard.py
```

Open your browser to `http://localhost:8501` to explore the interactive dashboard!

## 📊 Dashboard Features

The Streamlit dashboard provides:

- **📈 Analytics Charts**:

  - IMDb rating distribution
  - Movies by release year
  - Genre popularity analysis
  - Rating vs. year scatter plot

- **🔍 Interactive Filters**:

  - Year range slider
  - Rating range filter
  - Genre multi-select

- **📋 Data Tables**:

  - Top-rated movies
  - Search functionality
  - Sortable columns

- **💽 Database Info**:
  - Real-time statistics
  - Data refresh capability

## 🔧 Customization

### Adding Custom Movies

You can process custom movie lists:

```python
from run_pipeline import run_etl_pipeline

# Process specific movies
custom_movies = ['Blade Runner', 'Dune', 'Interstellar']
stats = run_etl_pipeline(custom_movies)
```

### Modifying Sample Movies

Edit the `SAMPLE_MOVIES` list in `settings.py`:

```python
SAMPLE_MOVIES = [
    'Your Movie 1',
    'Your Movie 2',
    # ... add more movies
]
```

### Database Operations

```python
from load import MovieLoader

loader = MovieLoader()

# Get database statistics
stats = loader.get_database_info()

# Get sample movies
sample = loader.get_movies_sample(limit=10)
```

## 🏗️ Architecture Details

### Extract Module (`extract.py`)

- Handles OMDb API communication
- Implements rate limiting and error handling
- Validates API responses
- Supports batch movie processing

### Transform Module (`transform.py`)

- Cleans and standardizes data types
- Handles missing values and data validation
- Converts list fields (genres, actors)
- Removes duplicates and sorts data

### Load Module (`load.py`)

- Creates SQLite database schema
- Handles data insertion with duplicate prevention
- Creates database indexes for performance
- Provides database statistics and querying

### Pipeline Orchestrator (`run_pipeline.py`)

- Coordinates the complete ETL workflow
- Provides execution statistics and logging
- Supports incremental updates and rebuilds
- Interactive command-line interface

### Dashboard (`dashboard.py`)

- Interactive Streamlit web application
- Real-time data visualization with Plotly
- Advanced filtering and search capabilities
- Responsive design with multiple chart types

## 📋 Dependencies

- **pandas** - Data manipulation and analysis
- **requests** - HTTP requests for API calls
- **streamlit** - Interactive web dashboard
- **plotly** - Interactive data visualizations
- **sqlite3** - Database operations (built-in)

## 🔍 Sample Data

The pipeline includes 15 popular movies by default:

- The Shawshank Redemption
- The Godfather
- The Dark Knight
- Pulp Fiction
- Forrest Gump
- Inception
- The Matrix
- Interstellar
- And more...

## 📈 Example Usage

### Basic Pipeline Run

```python
from run_pipeline import MovieETLPipeline

pipeline = MovieETLPipeline()
stats = pipeline.run_pipeline()

print(f"Processed {stats['loaded_movies']} movies in {stats['execution_time']} seconds")
```

### Incremental Updates

```python
# Add new movies to existing database
new_movies = ['Dune: Part Two', 'Top Gun: Maverick']
stats = pipeline.run_incremental_update(new_movies)
```

### Database Rebuild

```python
# Completely rebuild database
stats = pipeline.rebuild_database()
```

## 🐛 Troubleshooting

### Common Issues

1. **API Key Error**: Ensure your OMDb API key is valid and properly set in `settings.py`

2. **Module Import Errors**: Install all dependencies with `pip install -r requirements.txt`

3. **Database Permission Issues**: Ensure write permissions in the project directory

4. **Dashboard Won't Load**: Check that Streamlit is installed and run `streamlit run dashboard.py`

### Logging

The application provides detailed logging. Check console output for debugging information.

## 🤝 Contributing

This is a learning project! Feel free to:

- Add new data sources
- Implement additional transformations
- Create new dashboard visualizations
- Add data quality checks
- Optimize performance

## 📝 License

This project is open source and available under the MIT License.

## 🎓 Learning Objectives

By working with this project, you'll learn:

- ✅ ETL pipeline design and implementation
- ✅ REST API integration and error handling
- ✅ Data cleaning and transformation with Pandas
- ✅ SQLite database design and operations
- ✅ Interactive dashboard development with Streamlit
- ✅ Python project structure and modularity
- ✅ Logging and error handling best practices
- ✅ Data visualization with Plotly

## 🔗 Resources

- [OMDb API Documentation](https://www.omdbapi.com/)
- [Pandas Documentation](https://pandas.pydata.org/docs/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [SQLite Documentation](https://www.sqlite.org/docs.html)
- [Plotly Documentation](https://plotly.com/python/)

---

**Happy coding! 🎬✨**
