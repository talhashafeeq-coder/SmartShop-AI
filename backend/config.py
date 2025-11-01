"""Configuration settings for SmartShop Backend"""

import os
from pathlib import Path

# Base Paths
BASE_DIR = Path(__file__).parent
ROOT_DIR = BASE_DIR.parent
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

# Create directories if they don't exist
RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

# Database Configuration
DATABASE_PATH = PROCESSED_DATA_DIR / "smartshop.db"
DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

# Data Files
PRODUCTS_CSV = RAW_DATA_DIR / "products.csv"
REVIEWS_CSV = RAW_DATA_DIR / "reviews.csv"
USERS_CSV = RAW_DATA_DIR / "users.csv"
INTERACTIONS_CSV = RAW_DATA_DIR / "user_interactions.csv"

# ML Model Settings
RANDOM_SEED = 42
MAX_TFIDF_FEATURES = 1000
MIN_SIMILARITY_THRESHOLD = 0.1
TOP_K_RECOMMENDATIONS = 10

# Sentiment Analysis
SENTIMENT_POSITIVE_THRESHOLD = 0.1
SENTIMENT_NEGATIVE_THRESHOLD = -0.1

# API Settings
API_HOST = "0.0.0.0"
API_PORT = 8000
API_TITLE = "SmartShop Recommender API"
API_VERSION = "1.0.0"
API_DESCRIPTION = "E-commerce recommendation system with AI-powered sentiment analysis and admin management"

# CORS Settings
CORS_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:5173",
    "http://localhost:8080",
]

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
