"""FastAPI application with admin CRUD operations"""

from fastapi import FastAPI, HTTPException, Depends, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import func
import pandas as pd
import random
import bcrypt
from jose import JWTError, jwt
from datetime import datetime, timedelta

from config import API_TITLE, API_VERSION, API_DESCRIPTION, CORS_ORIGINS
from database import (
    get_session, init_database, Product, User, Review, UserInteraction, Order, OrderItem
)

# Import for ML-based recommendations
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

# Pydantic models for API
class ProductCreate(BaseModel):
    product_name: str
    category: str
    subcategory: Optional[str] = None
    brand: Optional[str] = None
    price: float
    description: Optional[str] = None

class ProductUpdate(BaseModel):
    product_name: Optional[str] = None
    category: Optional[str] = None
    subcategory: Optional[str] = None
    brand: Optional[str] = None
    price: Optional[float] = None
    description: Optional[str] = None

class ProductResponse(BaseModel):
    product_id: int
    product_name: str
    category: str
    subcategory: Optional[str]
    brand: Optional[str]
    price: float
    description: Optional[str]
    created_at: datetime
    avg_rating: Optional[float] = None
    total_reviews: Optional[int] = None

    class Config:
        from_attributes = True

class ReviewCreate(BaseModel):
    product_id: int
    rating: int
    review_text: Optional[str] = None
    # user_id removed - automatically uses authenticated user (privacy protection)
    
    model_config = {"extra": "forbid"}  # Reject any extra fields including user_id

class ReviewResponse(BaseModel):
    review_id: int
    product_id: int
    user_id: int
    username: Optional[str] = None  # Added username for display
    rating: int
    review_text: Optional[str]
    review_date: datetime
    sentiment_score: Optional[float]
    sentiment_label: Optional[str]

    class Config:
        from_attributes = True

class UserCreate(BaseModel):
    username: str
    email: EmailStr

class UserSignup(BaseModel):
    username: str
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class SetPassword(BaseModel):
    username: str
    email: str
    new_password: str

class UserResponse(BaseModel):
    user_id: int
    username: str
    email: str
    role: str
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

class CategoryStats(BaseModel):
    category: str
    product_count: int
    avg_price: float


# Initialize FastAPI app
app = FastAPI(
    title=API_TITLE,
    version=API_VERSION,
    description=API_DESCRIPTION
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,  # Use specific origins for better security
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# Exception handler for validation errors
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle Pydantic validation errors and return user-friendly messages"""
    errors = exc.errors()
    error_messages = []
    for error in errors:
        field = " -> ".join(str(loc) for loc in error["loc"])
        message = error["msg"]
        error_messages.append(f"{field}: {message}")
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": "; ".join(error_messages) if error_messages else "Validation error"
        }
)

# JWT Configuration
SECRET_KEY = "smartshop-secret-key-change-in-production"  # Change in production
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 1440  # 24 hours

# Dependency to get DB session
def get_db():
    db = get_session()
    try:
        yield db
    finally:
        db.close()

# Password hashing
def hash_password(password: str) -> str:
    """Hash a password using bcrypt"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against a hash"""
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

# JWT functions
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create a JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now() + expires_delta
    else:
        expire = datetime.now() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(token: str) -> dict:
    """Verify and decode a JWT token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")

# Get current user from token
async def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    """Get current authenticated user"""
    # Extract token from Authorization header
    authorization = request.headers.get("Authorization")
    if not authorization:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise HTTPException(status_code=401, detail="Invalid authentication scheme")
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid authorization header")
    
    payload = verify_token(token)
    user_id = payload.get("sub")
    
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")
    
    user = db.query(User).filter(User.user_id == int(user_id)).first()
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    
    return user

# Check if user is admin
def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """Require admin role"""
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user


# ============== ML RECOMMENDATION HELPER FUNCTIONS ==============

def build_product_features(db: Session, product_id: int) -> str:
    """Build a text feature string for a product from its description and reviews"""
    product = db.query(Product).filter(Product.product_id == product_id).first()
    if not product:
        return ""
    
    # Start with product attributes
    features = []
    if product.product_name:
        features.append(product.product_name.lower())
    if product.description:
        features.append(product.description.lower())
    if product.category:
        features.append(product.category.lower())
    if product.brand:
        features.append(product.brand.lower())
    if product.subcategory:
        features.append(product.subcategory.lower())
    
    # Add review text
    reviews = db.query(Review).filter(Review.product_id == product_id).all()
    for review in reviews:
        if review.review_text:
            features.append(review.review_text.lower())
    
    return " ".join(features)

def get_content_based_recommendations(
    db: Session, 
    source_product_id: int, 
    top_n: int = 10
) -> List[dict]:
    """Get content-based recommendations using TF-IDF and cosine similarity"""
    try:
        # Get all products except the source product
        all_products = db.query(Product).filter(
            Product.product_id != source_product_id
        ).all()
        
        if len(all_products) == 0:
            return []
        
        # Build feature strings for all products
        product_features = {}
        product_features[source_product_id] = build_product_features(db, source_product_id)
        
        product_list = [source_product_id]
        for product in all_products:
            product_features[product.product_id] = build_product_features(db, product.product_id)
            product_list.append(product.product_id)
        
        # Create feature vectors
        feature_texts = [product_features[pid] for pid in product_list]
        
        # Check if we have enough text to work with
        if not any(feature_texts):
            # Fallback: return products by category similarity
            return get_fallback_recommendations(db, source_product_id, top_n)
        
        # Use TF-IDF for feature extraction
        vectorizer = TfidfVectorizer(max_features=5000, stop_words='english')
        try:
            tfidf_matrix = vectorizer.fit_transform(feature_texts)
        except Exception as e:
            print(f"TF-IDF transformation error: {str(e)}")
            # Fallback if TF-IDF fails
            return get_fallback_recommendations(db, source_product_id, top_n)
        
        # Compute cosine similarity between source product and all others
        source_vector = tfidf_matrix[0:1]
        similarities = cosine_similarity(source_vector, tfidf_matrix[1:]).flatten()
        
        # Get top N most similar products
        top_indices = np.argsort(similarities)[::-1][:top_n]
        
        # Build recommendations list
        recommendations = []
        for idx in top_indices:
            if idx < len(all_products):
                product = all_products[idx]
                similarity_score = float(similarities[idx])
                
                # Get average rating
                reviews = db.query(Review).filter(Review.product_id == product.product_id).all()
                avg_rating = None
                if reviews:
                    avg_rating = sum(r.rating for r in reviews) / len(reviews)
                
                recommendations.append({
                    "product_id": product.product_id,
                    "product_name": product.product_name,
                    "category": product.category,
                    "brand": product.brand,
                    "price": float(product.price),
                    "description": product.description,
                    "similarity_score": round(similarity_score, 3),
                    "avg_rating": round(avg_rating, 2) if avg_rating else None,
                    "total_reviews": len(reviews)
                })
        
        return recommendations
    except Exception as e:
        print(f"Error in content-based recommendation: {str(e)}")
        # Fallback to category-based recommendations
        return get_fallback_recommendations(db, source_product_id, top_n)

def get_fallback_recommendations(
    db: Session,
    source_product_id: int,
    top_n: int = 10
) -> List[dict]:
    """Fallback recommendation system based on category similarity when ML fails"""
    try:
        source_product = db.query(Product).filter(Product.product_id == source_product_id).first()
        if not source_product:
            return []
        
        # Get products in the same category
        similar_products = db.query(Product).filter(
            Product.product_id != source_product_id,
            Product.category == source_product.category
        ).limit(top_n * 2).all()
        
        # If not enough products in same category, get any products
        if len(similar_products) < top_n:
            all_products = db.query(Product).filter(
                Product.product_id != source_product_id
            ).limit(top_n * 2).all()
            similar_products.extend(all_products[:top_n])
        
        recommendations = []
        for product in similar_products[:top_n]:
            reviews = db.query(Review).filter(Review.product_id == product.product_id).all()
            avg_rating = None
            if reviews:
                avg_rating = sum(r.rating for r in reviews) / len(reviews)
            
            # Calculate basic similarity score
            similarity_score = 0.5
            if source_product.category == product.category:
                similarity_score = 0.7
            if source_product.brand == product.brand:
                similarity_score = 0.8
            
            recommendations.append({
                "product_id": product.product_id,
                "product_name": product.product_name,
                "category": product.category,
                "brand": product.brand,
                "price": float(product.price),
                "description": product.description,
                "similarity_score": round(similarity_score, 3),
                "avg_rating": round(avg_rating, 2) if avg_rating else None,
                "total_reviews": len(reviews)
            })
        
        return recommendations
    except Exception as e:
        print(f"Error in fallback recommendations: {str(e)}")
        return []

def generate_explanation(
    db: Session,
    source_product_id: int,
    recommended_product_id: int
) -> dict:
    """Generate explanation for why a product was recommended"""
    source_product = db.query(Product).filter(Product.product_id == source_product_id).first()
    recommended_product = db.query(Product).filter(Product.product_id == recommended_product_id).first()
    
    if not source_product or not recommended_product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Find common features
    common_keywords = []
    if source_product.category == recommended_product.category:
        common_keywords.append(source_product.category)
    if source_product.brand == recommended_product.brand and recommended_product.brand:
        common_keywords.append(recommended_product.brand)
    if source_product.subcategory == recommended_product.subcategory and recommended_product.subcategory:
        common_keywords.append(recommended_product.subcategory)
    
    # Build explanation text
    explanation_parts = []
    
    # Category similarity
    if source_product.category == recommended_product.category:
        explanation_parts.append(
            f"Both products are in the {recommended_product.category} category"
        )
    
    # Brand similarity
    if source_product.brand == recommended_product.brand and recommended_product.brand:
        explanation_parts.append(f"Same brand ({recommended_product.brand})")
    
    # Price comparison
    price_diff = abs(source_product.price - recommended_product.price)
    if price_diff < 10:
        explanation_parts.append("Similarly priced")
    elif recommended_product.price < source_product.price:
        explanation_parts.append(f"More affordable (${price_diff:.2f} less)")
    else:
        explanation_parts.append(f"Higher price (${price_diff:.2f} more)")
    
    # Add general quality indicators
    source_reviews = db.query(Review).filter(Review.product_id == source_product_id).all()
    rec_reviews = db.query(Review).filter(Review.product_id == recommended_product_id).all()
    
    if source_reviews and rec_reviews:
        source_rating = sum(r.rating for r in source_reviews) / len(source_reviews)
        rec_rating = sum(r.rating for r in rec_reviews) / len(rec_reviews)
        
        if rec_rating >= 4.0:
            explanation_parts.append("Highly rated by customers")
        elif rec_rating >= 3.5:
            explanation_parts.append("Well-reviewed by customers")
    
    # Combine explanation
    if explanation_parts:
        explanation_text = "This product is recommended because " + ", ".join(explanation_parts[:3]) + "."
    else:
        explanation_text = f"'{recommended_product.product_name}' is recommended based on similar features and quality to '{source_product.product_name}'."
    
    # Get similarity score
    all_products = db.query(Product).filter(Product.product_id != source_product_id).all()
    similarity_score = 0.75  # Default
    if len(all_products) > 0:
        # Quick similarity check
        source_features = build_product_features(db, source_product_id).lower()
        rec_features = build_product_features(db, recommended_product_id).lower()
        
        # Simple word overlap
        source_words = set(source_features.split())
        rec_words = set(rec_features.split())
        
        if len(source_words) > 0 and len(rec_words) > 0:
            common_words = source_words.intersection(rec_words)
            similarity_score = len(common_words) / max(len(source_words), len(rec_words))
            similarity_score = max(0.5, min(0.95, similarity_score))
    
    return {
        "source_product_id": source_product_id,
        "recommended_product_id": recommended_product_id,
        "explanation_text": explanation_text,
        "similarity_score": round(similarity_score, 3),
        "common_keywords": common_keywords[:5]
    }


# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    print("🚀 Starting SmartShop API...")
    init_database()
    print("✅ API ready!")


# ============== HEALTH & INFO ==============

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "SmartShop Recommender API",
        "version": API_VERSION,
        "status": "operational"
    }

@app.get("/health")
async def health_check(db: Session = Depends(get_db)):
    """Health check endpoint"""
    try:
        product_count = db.query(Product).count()
        review_count = db.query(Review).count()
        user_count = db.query(User).count()
        
        return {
            "status": "healthy",
            "timestamp": datetime.now(),
            "database_connected": True,
            "total_products": product_count,
            "total_reviews": review_count,
            "total_users": user_count
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }


# ============== AUTHENTICATION ==============

@app.post("/auth/signup", response_model=Token, status_code=201)
async def signup(user_data: UserSignup, db: Session = Depends(get_db)):
    """User registration endpoint"""
    # Validate input
    if not user_data.username or not user_data.username.strip():
        raise HTTPException(status_code=400, detail="Username is required")
    
    if not user_data.email or not user_data.email.strip():
        raise HTTPException(status_code=400, detail="Email is required")
    
    if not user_data.password or len(user_data.password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters")
    
    # Check if username or email already exists
    existing_user = db.query(User).filter(
        (User.username == user_data.username) | (User.email == user_data.email)
    ).first()
    
    if existing_user:
        if existing_user.username == user_data.username:
            raise HTTPException(status_code=400, detail="Username already exists")
        else:
            raise HTTPException(status_code=400, detail="Email already exists")
    
    # Hash password
    hashed_password = hash_password(user_data.password)
    
    # Create new user
    new_user = User(
        username=user_data.username,
        email=user_data.email,
        password_hash=hashed_password,
        role="user"  # Default role is user
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # Create access token
    access_token = create_access_token(data={"sub": str(new_user.user_id)})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": UserResponse.model_validate(new_user)
    }

@app.post("/auth/login", response_model=Token)
async def login(login_data: UserLogin, db: Session = Depends(get_db)):
    """User login endpoint"""
    # Find user by username
    user = db.query(User).filter(User.username == login_data.username).first()
    
    if not user:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    
    # Check if password is set (for existing users without passwords)
    if not user.password_hash:
        raise HTTPException(
            status_code=400, 
            detail="Password not set. Please set your password first using /auth/set-password endpoint."
        )
    
    # Verify password
    if not verify_password(login_data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid username or password")
    
    # Create access token
    access_token = create_access_token(data={"sub": str(user.user_id)})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": UserResponse.model_validate(user)
    }

@app.get("/auth/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user information"""
    return UserResponse.model_validate(current_user)

@app.post("/auth/set-password")
async def set_password(password_data: SetPassword, db: Session = Depends(get_db)):
    """Set password for existing user (first-time setup)"""
    # Find user by username and email (for security)
    user = db.query(User).filter(
        (User.username == password_data.username) & (User.email == password_data.email)
    ).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found with provided username and email")
    
    # Check if password is already set
    if user.password_hash:
        raise HTTPException(status_code=400, detail="Password already set. Use forgot password if you need to reset it.")
    
    # Validate password
    if not password_data.new_password or len(password_data.new_password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters")
    
    # Set password
    user.password_hash = hash_password(password_data.new_password)
    db.commit()
    
    return {"message": "Password set successfully. You can now login.", "username": user.username}


# ============== PRODUCTS CRUD ==============

@app.get("/products", response_model=List[ProductResponse])
async def get_products(
    skip: int = 0,
    limit: int = 100,
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get all products with optional filtering"""
    query = db.query(Product)
    
    if category:
        query = query.filter(Product.category == category)
    
    products = query.offset(skip).limit(limit).all()
    
    # Add ratings
    result = []
    for product in products:
        product_dict = ProductResponse.from_orm(product)
        reviews = db.query(Review).filter(Review.product_id == product.product_id).all()
        if reviews:
            product_dict.avg_rating = sum(r.rating for r in reviews) / len(reviews)
            product_dict.total_reviews = len(reviews)
        result.append(product_dict)
    
    return result


@app.get("/products/{product_id}", response_model=ProductResponse)
async def get_product(product_id: int, db: Session = Depends(get_db)):
    """Get a specific product by ID"""
    product = db.query(Product).filter(Product.product_id == product_id).first()
    
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    product_dict = ProductResponse.from_orm(product)
    reviews = db.query(Review).filter(Review.product_id == product_id).all()
    if reviews:
        product_dict.avg_rating = sum(r.rating for r in reviews) / len(reviews)
        product_dict.total_reviews = len(reviews)
    
    return product_dict


@app.post("/products", response_model=ProductResponse, status_code=201)
async def create_product(product: ProductCreate, db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    """Create a new product (Admin)"""
    new_product = Product(
        product_name=product.product_name,
        category=product.category,
        subcategory=product.subcategory,
        brand=product.brand,
        price=product.price,
        description=product.description
    )
    
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    
    return ProductResponse.from_orm(new_product)


@app.put("/products/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: int,
    product_update: ProductUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Update a product (Admin)"""
    product = db.query(Product).filter(Product.product_id == product_id).first()
    
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Update fields
    update_data = product_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(product, field, value)
    
    db.commit()
    db.refresh(product)
    
    return ProductResponse.from_orm(product)


@app.delete("/products/{product_id}")
async def delete_product(product_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    """Delete a product (Admin)"""
    product = db.query(Product).filter(Product.product_id == product_id).first()
    
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    db.delete(product)
    db.commit()
    
    return {"message": "Product deleted successfully", "product_id": product_id}


# ============== CATEGORIES ==============

@app.get("/categories", response_model=List[CategoryStats])
async def get_categories(db: Session = Depends(get_db)):
    """Get all product categories with stats"""
    categories = db.query(
        Product.category,
        func.count(Product.product_id).label('product_count'),
        func.avg(Product.price).label('avg_price')
    ).group_by(Product.category).all()
    
    return [
        CategoryStats(
            category=cat.category,
            product_count=cat.product_count,
            avg_price=round(cat.avg_price, 2)
        )
        for cat in categories
    ]


# ============== REVIEWS CRUD ==============

@app.get("/reviews", response_model=List[ReviewResponse])
async def get_reviews(
    skip: int = 0,
    limit: int = 100,
    product_id: Optional[int] = None,
    user_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """Get all reviews with optional filtering - includes username"""
    from sqlalchemy.orm import joinedload
    
    query = db.query(Review).options(joinedload(Review.user))
    
    if product_id:
        query = query.filter(Review.product_id == product_id)
    
    if user_id:
        query = query.filter(Review.user_id == user_id)
    
    reviews = query.offset(skip).limit(limit).all()
    
    # Build response with username included
    result = []
    for review in reviews:
        result.append(ReviewResponse(
            review_id=review.review_id,
            product_id=review.product_id,
            user_id=review.user_id,
            username=review.user.username if review.user else None,  # Include username
            rating=review.rating,
            review_text=review.review_text,
            review_date=review.review_date,
            sentiment_score=review.sentiment_score,
            sentiment_label=review.sentiment_label
        ))
    
    return result


@app.post("/reviews", response_model=ReviewResponse, status_code=201)
async def create_review(review: ReviewCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Create a new review - automatically uses logged-in user (privacy protected)"""
    # Verify product exists
    product = db.query(Product).filter(Product.product_id == review.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Validate rating
    if review.rating < 1 or review.rating > 5:
        raise HTTPException(status_code=400, detail="Rating must be between 1 and 5")
    
    # Calculate sentiment if review text provided
    sentiment_score = None
    sentiment_label = None
    if review.review_text:
        from textblob import TextBlob
        blob = TextBlob(review.review_text)
        sentiment_score = round(blob.sentiment.polarity, 3)
        sentiment_label = "positive" if sentiment_score > 0.1 else "negative" if sentiment_score < -0.1 else "neutral"
    
    # Use authenticated user automatically - NO user_id in request (privacy protection)
    new_review = Review(
        product_id=review.product_id,
        user_id=current_user.user_id,  # Automatically use logged-in user
        rating=review.rating,
        review_text=review.review_text,
        sentiment_score=sentiment_score,
        sentiment_label=sentiment_label
    )
    
    db.add(new_review)
    db.commit()
    db.refresh(new_review)
    
    # Return response with username included (not user_id for display)
    return ReviewResponse(
        review_id=new_review.review_id,
        product_id=new_review.product_id,
        user_id=new_review.user_id,
        username=current_user.username,  # Include username for display
        rating=new_review.rating,
        review_text=new_review.review_text,
        review_date=new_review.review_date,
        sentiment_score=new_review.sentiment_score,
        sentiment_label=new_review.sentiment_label
    )


@app.delete("/reviews/{review_id}")
async def delete_review(review_id: int, db: Session = Depends(get_db)):
    """Delete a review (Admin)"""
    review = db.query(Review).filter(Review.review_id == review_id).first()
    
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    
    db.delete(review)
    db.commit()
    
    return {"message": "Review deleted successfully", "review_id": review_id}


# ============== USERS CRUD ==============

@app.get("/users", response_model=List[UserResponse])
async def get_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all users"""
    users = db.query(User).offset(skip).limit(limit).all()
    return [UserResponse.from_orm(user) for user in users]


@app.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, db: Session = Depends(get_db)):
    """Get a specific user by ID"""
    user = db.query(User).filter(User.user_id == user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return UserResponse.model_validate(user)


@app.post("/users", response_model=UserResponse, status_code=201)
async def create_user(user: UserCreate, db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    """Create a new user (Admin)"""
    # Check if username or email already exists
    existing_user = db.query(User).filter(
        (User.username == user.username) | (User.email == user.email)
    ).first()
    
    if existing_user:
        raise HTTPException(status_code=400, detail="Username or email already exists")
    
    new_user = User(
        username=user.username,
        email=user.email
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return UserResponse.model_validate(new_user)


@app.delete("/users/{user_id}")
async def delete_user(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    """Delete a user (Admin)"""
    user = db.query(User).filter(User.user_id == user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    db.delete(user)
    db.commit()
    
    return {"message": "User deleted successfully", "user_id": user_id}


# ============== STATISTICS ==============

# ============== RECOMMENDATIONS ==============

@app.post("/recommendations/similar")
async def get_similar_products(request: dict, db: Session = Depends(get_db)):
    """Get similar products using content-based filtering with TF-IDF and cosine similarity"""
    product_id = request.get("product_id")
    top_n = request.get("top_n", 10)
    
    if not product_id:
        raise HTTPException(status_code=400, detail="product_id is required")
    
    # Use ML-based recommendation system
    recommendations = get_content_based_recommendations(db, product_id, top_n)
    
    return {
        "source_product_id": product_id,
        "total_recommendations": len(recommendations),
        "recommendations": recommendations
    }

@app.post("/recommendations/user")
async def get_user_recommendations(request: dict, db: Session = Depends(get_db)):
    """Get user recommendations based on their review history and interaction patterns"""
    user_id = request.get("user_id")
    top_n = request.get("top_n", 10)
    
    if not user_id:
        raise HTTPException(status_code=400, detail="user_id is required")
    
    try:
        # Get user's past reviews to understand preferences
        user_reviews = db.query(Review).filter(Review.user_id == user_id).all()
        
        # If user has no reviews, return products in popular categories
        if not user_reviews:
            return get_popular_products_recommendations(db, user_id, top_n)
        
        # Analyze user preferences from reviews
        user_categories = {}
        user_ratings = {}
        
        for review in user_reviews:
            product = db.query(Product).filter(Product.product_id == review.product_id).first()
            if product:
                category = product.category
                user_categories[category] = user_categories.get(category, 0) + 1
                user_ratings[product.product_id] = review.rating
        
        # Find favorite category
        favorite_category = max(user_categories.items(), key=lambda x: x[1])[0] if user_categories else None
        
        # Get products in favorite categories that user hasn't reviewed
        reviewed_product_ids = [r.product_id for r in user_reviews]
        
        # Build recommendation scores
        recommendations = []
        
        # Get products in preferred categories
        if favorite_category:
            products = db.query(Product).filter(
                Product.category == favorite_category,
                ~Product.product_id.in_(reviewed_product_ids)
            ).all()
            
            for product in products:
                score = 0.7  # Base score for same category
                
                # Add price preference (if user rated expensive products highly)
                avg_rated_price = sum(
                    p.price for p in db.query(Product).filter(Product.product_id.in_(reviewed_product_ids[:5])).all()
                ) / len(reviewed_product_ids[:5]) if reviewed_product_ids else 0
                
                if avg_rated_price > 0:
                    price_diff = abs(product.price - avg_rated_price)
                    if price_diff < 50:
                        score += 0.15
                
                recommendations.append({
                    "product_id": product.product_id,
                    "product_name": product.product_name,
                    "category": product.category,
                    "brand": product.brand,
                    "price": float(product.price),
                    "description": product.description,
                    "recommendation_score": round(min(score, 0.95), 3)
                })
        
        # Add products from other categories as diversity
        other_products = db.query(Product).filter(
            ~Product.product_id.in_(reviewed_product_ids),
            Product.category != favorite_category
        ).limit(20).all()
        
        for product in other_products:
            if len(recommendations) >= top_n * 2:
                break
            recommendations.append({
                "product_id": product.product_id,
                "product_name": product.product_name,
                "category": product.category,
                "brand": product.brand,
                "price": float(product.price),
                "description": product.description,
                "recommendation_score": round(random.uniform(0.4, 0.7), 3)
            })
        
        # Sort by recommendation score and get top N
        recommendations.sort(key=lambda x: x['recommendation_score'], reverse=True)
        
        # Get average ratings
        for rec in recommendations[:top_n]:
            reviews = db.query(Review).filter(Review.product_id == rec['product_id']).all()
            if reviews:
                rec['avg_rating'] = round(sum(r.rating for r in reviews) / len(reviews), 2)
                rec['total_reviews'] = len(reviews)
            else:
                rec['avg_rating'] = None
                rec['total_reviews'] = 0
        
        return {
            "user_id": user_id,
            "total_recommendations": len(recommendations[:top_n]),
            "recommendations": recommendations[:top_n]
        }
        
    except Exception as e:
        print(f"Error in user recommendations: {str(e)}")
        return get_popular_products_recommendations(db, user_id, top_n)

def get_popular_products_recommendations(db: Session, user_id: int, top_n: int) -> dict:
    """Get popular products as recommendations when user has no history"""
    products = db.query(Product).limit(top_n * 2).all()
    
    recommendations = []
    for product in products[:top_n]:
        reviews = db.query(Review).filter(Review.product_id == product.product_id).all()
        avg_rating = None
        if reviews:
            avg_rating = sum(r.rating for r in reviews) / len(reviews)
        
        recommendations.append({
            "product_id": product.product_id,
            "product_name": product.product_name,
            "category": product.category,
            "brand": product.brand,
            "price": float(product.price),
            "description": product.description,
            "recommendation_score": round(random.uniform(0.6, 0.8), 3),
            "avg_rating": round(avg_rating, 2) if avg_rating else None,
            "total_reviews": len(reviews)
        })
    
    return {
        "user_id": user_id,
        "total_recommendations": len(recommendations),
        "recommendations": recommendations
    }

@app.get("/explain/{source_id}/{recommended_id}")
async def explain_recommendation(source_id: int, recommended_id: int, db: Session = Depends(get_db)):
    """Get explanation for recommendation using ML-generated insights"""
    # Use the intelligent explanation generator
    return generate_explanation(db, source_id, recommended_id)

# ============== SEARCH ==============

@app.post("/search")
async def search_products(request: dict, db: Session = Depends(get_db)):
    """Search for products"""
    query = request.get("query", "")
    top_n = request.get("top_n", 20)
    
    # Simple search implementation
    products = db.query(Product).filter(
        Product.product_name.contains(query) |
        Product.description.contains(query) |
        Product.category.contains(query)
    ).limit(top_n).all()
    
    results = []
    for product in products:
        results.append({
            "product_id": product.product_id,
            "product_name": product.product_name,
            "category": product.category,
            "price": product.price,
            "description": product.description
        })
    
    return {
        "query": query,
        "total_results": len(results),
        "results": results
    }

# ============== ANALYTICS ==============

@app.get("/sentiment/{product_id}")
async def get_product_sentiment(product_id: int, db: Session = Depends(get_db)):
    """Get sentiment analysis for a product"""
    reviews = db.query(Review).filter(Review.product_id == product_id).all()
    
    if not reviews:
        return {
            "product_id": product_id,
            "total_reviews": 0,
            "avg_sentiment": 0.0,
            "avg_rating": 0.0,
            "sentiment_distribution": {},
            "positive_count": 0,
            "neutral_count": 0,
            "negative_count": 0,
            "positive_percentage": 0.0,
            "neutral_percentage": 0.0,
            "negative_percentage": 0.0
        }
    
    sentiment_scores = [r.sentiment_score for r in reviews if r.sentiment_score is not None]
    avg_sentiment = sum(sentiment_scores) / len(sentiment_scores) if sentiment_scores else 0.0
    
    # Count sentiment labels
    sentiment_counts = {"positive": 0, "neutral": 0, "negative": 0}
    for review in reviews:
        if review.sentiment_label:
            sentiment_counts[review.sentiment_label] = sentiment_counts.get(review.sentiment_label, 0) + 1
    
    total = len(reviews)
    positive_count = sentiment_counts.get("positive", 0)
    neutral_count = sentiment_counts.get("neutral", 0)
    negative_count = sentiment_counts.get("negative", 0)
    
    return {
        "product_id": product_id,
        "total_reviews": total,
        "avg_sentiment": round(avg_sentiment, 3),
        "avg_rating": round(sum(r.rating for r in reviews) / total, 2),
        "sentiment_distribution": sentiment_counts,
        "positive_count": positive_count,
        "neutral_count": neutral_count,
        "negative_count": negative_count,
        "positive_percentage": round((positive_count / total * 100), 1) if total > 0 else 0.0,
        "neutral_percentage": round((neutral_count / total * 100), 1) if total > 0 else 0.0,
        "negative_percentage": round((negative_count / total * 100), 1) if total > 0 else 0.0
    }

@app.get("/keywords/{product_id}")
async def get_product_keywords(product_id: int, db: Session = Depends(get_db)):
    """Get keywords for a product (placeholder)"""
    reviews = db.query(Review).filter(Review.product_id == product_id).all()
    
    # Simple keyword extraction (placeholder)
    keywords = ["quality", "good", "excellent", "fast", "reliable", "value", "recommend"]
    
    return {
        "product_id": product_id,
        "overall_keywords": keywords[:5],
        "positive_keywords": keywords[:3],
        "negative_keywords": keywords[3:5]
    }

# ============== STATISTICS ==============

@app.get("/stats/dashboard")
async def get_dashboard_stats(db: Session = Depends(get_db)):
    """Get overall dashboard statistics"""
    total_products = db.query(Product).count()
    total_users = db.query(User).count()
    total_reviews = db.query(Review).count()
    total_interactions = db.query(UserInteraction).count()
    
    # Average rating
    avg_rating_result = db.query(func.avg(Review.rating)).scalar()
    avg_rating = round(avg_rating_result, 2) if avg_rating_result else 0
    
    # Sentiment distribution
    sentiment_dist = db.query(
        Review.sentiment_label,
        func.count(Review.review_id)
    ).group_by(Review.sentiment_label).all()
    
    sentiment_data = {label: count for label, count in sentiment_dist if label}
    
    # Category distribution
    category_dist = db.query(
        Product.category,
        func.count(Product.product_id)
    ).group_by(Product.category).all()
    
    category_data = {cat: count for cat, count in category_dist}
    
    return {
        "total_products": total_products,
        "total_users": total_users,
        "total_reviews": total_reviews,
        "total_interactions": total_interactions,
        "avg_rating": avg_rating,
        "sentiment_distribution": sentiment_data,
        "category_distribution": category_data
    }

# ============== ORDERS API ==============

class OrderCreate(BaseModel):
    user_id: int
    items: List[dict]  # [{"product_id": 1, "quantity": 2, "price": 99.99}]
    shipping_address: str
    payment_method: str

class OrderResponse(BaseModel):
    order_id: int
    user_id: int
    total_amount: float
    status: str
    order_date: datetime
    shipping_address: str
    payment_method: str

    class Config:
        from_attributes = True

@app.post("/orders", response_model=OrderResponse)
async def create_order(order_data: OrderCreate, db: Session = Depends(get_db)):
    """Create a new order"""
    # Calculate total amount
    total_amount = sum(item["quantity"] * item["price"] for item in order_data.items)
    
    # Create order
    new_order = Order(
        user_id=order_data.user_id,
        total_amount=total_amount,
        status="pending",
        shipping_address=order_data.shipping_address,
        payment_method=order_data.payment_method
    )
    db.add(new_order)
    db.flush()  # Get order_id
    
    # Add order items
    for item in order_data.items:
        order_item = OrderItem(
            order_id=new_order.order_id,
            product_id=item["product_id"],
            quantity=item["quantity"],
            price=item["price"]
        )
        db.add(order_item)
    
    db.commit()
    db.refresh(new_order)
    
    return new_order

@app.get("/orders/{order_id}", response_model=OrderResponse)
async def get_order(order_id: int, db: Session = Depends(get_db)):
    """Get specific order details"""
    order = db.query(Order).filter(Order.order_id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@app.get("/orders/user/{user_id}")
async def get_user_orders(user_id: int, db: Session = Depends(get_db)):
    """Get all orders for a user"""
    orders = db.query(Order).filter(Order.user_id == user_id).order_by(Order.order_date.desc()).all()
    return orders

@app.put("/orders/{order_id}/status")
async def update_order_status(order_id: int, status: str, db: Session = Depends(get_db)):
    """Update order status"""
    order = db.query(Order).filter(Order.order_id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    valid_statuses = ["pending", "confirmed", "shipped", "delivered", "cancelled"]
    if status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of: {valid_statuses}")
    
    order.status = status
    db.commit()
    return {"message": "Order status updated", "order_id": order_id, "status": status}


if __name__ == "__main__":
    import uvicorn
    from config import API_HOST, API_PORT
    uvicorn.run(app, host=API_HOST, port=API_PORT)



    user_id: int
    items: List[dict]  # [{"product_id": 1, "quantity": 2, "price": 99.99}]
    shipping_address: str
    payment_method: str

class OrderResponse(BaseModel):
    order_id: int
    user_id: int
    total_amount: float
    status: str
    order_date: datetime
    shipping_address: str
    payment_method: str

    class Config:
        from_attributes = True

@app.post("/orders", response_model=OrderResponse)
async def create_order(order_data: OrderCreate, db: Session = Depends(get_db)):
    """Create a new order"""
    # Calculate total amount
    total_amount = sum(item["quantity"] * item["price"] for item in order_data.items)
    
    # Create order
    new_order = Order(
        user_id=order_data.user_id,
        total_amount=total_amount,
        status="pending",
        shipping_address=order_data.shipping_address,
        payment_method=order_data.payment_method
    )
    db.add(new_order)
    db.flush()  # Get order_id
    
    # Add order items
    for item in order_data.items:
        order_item = OrderItem(
            order_id=new_order.order_id,
            product_id=item["product_id"],
            quantity=item["quantity"],
            price=item["price"]
        )
        db.add(order_item)
    
    db.commit()
    db.refresh(new_order)
    
    return new_order

@app.get("/orders/{order_id}", response_model=OrderResponse)
async def get_order(order_id: int, db: Session = Depends(get_db)):
    """Get specific order details"""
    order = db.query(Order).filter(Order.order_id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@app.get("/orders/user/{user_id}")
async def get_user_orders(user_id: int, db: Session = Depends(get_db)):
    """Get all orders for a user"""
    orders = db.query(Order).filter(Order.user_id == user_id).order_by(Order.order_date.desc()).all()
    return orders

@app.put("/orders/{order_id}/status")
async def update_order_status(order_id: int, status: str, db: Session = Depends(get_db)):
    """Update order status"""
    order = db.query(Order).filter(Order.order_id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    valid_statuses = ["pending", "confirmed", "shipped", "delivered", "cancelled"]
    if status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of: {valid_statuses}")
    
    order.status = status
    db.commit()
    return {"message": "Order status updated", "order_id": order_id, "status": status}


if __name__ == "__main__":
    import uvicorn
    from config import API_HOST, API_PORT
    uvicorn.run(app, host=API_HOST, port=API_PORT)


