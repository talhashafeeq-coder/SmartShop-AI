"""Load sample data into database"""

import pandas as pd
from sqlalchemy.orm import Session
from database import get_session, init_database, Product, User, Review, UserInteraction
from pathlib import Path
from textblob import TextBlob

def load_sample_data():
    """Load sample data from CSV files into database"""
    print("🔄 Loading sample data into database...")
    
    # Initialize database
    init_database()
    
    # Get session
    session = get_session()
    
    try:
        # Clear existing data first
        print("  🗑️  Clearing existing data...")
        session.query(UserInteraction).delete()
        session.query(Review).delete()
        session.query(Product).delete()
        session.query(User).delete()
        session.commit()
        print("  ✅ Existing data cleared")
        # Load products
        products_df = pd.read_csv('data/raw/products.csv')
        for _, row in products_df.iterrows():
            product = Product(
                product_name=row['product_name'],
                category=row['category'],
                subcategory=row['subcategory'],
                brand=row['brand'],
                price=row['price'],
                description=row['description']
            )
            session.add(product)
        session.commit()
        print(f"  ✅ Loaded {len(products_df)} products")
        
        # Load users
        users_df = pd.read_csv('data/raw/users.csv')
        for _, row in users_df.iterrows():
            user = User(
                username=row['username'],
                email=row['email']
            )
            session.add(user)
        session.commit()
        print(f"  ✅ Loaded {len(users_df)} users")
        
        # Load reviews with sentiment analysis
        reviews_df = pd.read_csv('data/raw/reviews.csv')
        for _, row in reviews_df.iterrows():
            # Calculate sentiment if review text provided
            sentiment_score = None
            sentiment_label = None
            if pd.notna(row['review_text']) and row['review_text'].strip():
                blob = TextBlob(row['review_text'])
                sentiment_score = round(blob.sentiment.polarity, 3)
                sentiment_label = "positive" if sentiment_score > 0.1 else "negative" if sentiment_score < -0.1 else "neutral"
            
            review = Review(
                product_id=row['product_id'],
                user_id=row['user_id'],
                rating=row['rating'],
                review_text=row['review_text'] if pd.notna(row['review_text']) else None,
                sentiment_score=sentiment_score,
                sentiment_label=sentiment_label
            )
            session.add(review)
        session.commit()
        print(f"  ✅ Loaded {len(reviews_df)} reviews with sentiment analysis")
        
        # Load interactions
        interactions_df = pd.read_csv('data/raw/user_interactions.csv')
        for _, row in interactions_df.iterrows():
            interaction = UserInteraction(
                user_id=row['user_id'],
                product_id=row['product_id'],
                interaction_type=row['interaction_type']
            )
            session.add(interaction)
        session.commit()
        print(f"  ✅ Loaded {len(interactions_df)} interactions")
        
        print("\n🎉 Sample data loaded successfully!")
        
    except Exception as e:
        print(f"❌ Error loading data: {e}")
        session.rollback()
        raise
    finally:
        session.close()

if __name__ == "__main__":
    load_sample_data()




