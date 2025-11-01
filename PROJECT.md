# SmartShop E-Commerce Recommender System

## 📋 Project Overview

SmartShop is an intelligent e-commerce platform with AI-powered product recommendations, sentiment analysis, and a comprehensive admin management system. The platform allows administrators to manually manage all e-commerce data including products, users, and reviews, with real-time sentiment analysis powered by machine learning.

## 🎯 Key Features

- **🤖 AI-Powered Recommendations**: Content-based filtering using TF-IDF and cosine similarity
- **💭 Sentiment Analysis**: Automatic sentiment detection using TextBlob NLP
- **👤 User Recommendations**: Personalized suggestions based on user interaction history
- **📊 Real-Time Analytics**: Comprehensive dashboards with insights and trends
- **⚙️ Admin Panel**: Full CRUD operations for products, users, and reviews
- **🔍 Smart Search**: Intelligent product search with filtering capabilities
- **💡 Explainable AI**: Clear explanations for every recommendation

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│              React Frontend (Port 5173)                 │
│  • Admin Panel  • Product Search  • Analytics           │
└─────────────────┬───────────────────────────────────────┘
                  │ REST API
┌─────────────────▼───────────────────────────────────────┐
│             FastAPI Backend (Port 8000)                 │
│  • CRUD Operations  • Recommendations  • Sentiment      │
└─────────────────┬───────────────────────────────────────┘
                  │
┌─────────────────▼───────────────────────────────────────┐
│                SQLite Database                          │
│  • Products  • Users  • Reviews  • Interactions         │
└─────────────────────────────────────────────────────────┘
```

## 📁 Project Structure

```
SmartShop/
│
├── backend/                      # Python Backend
│   ├── api.py                   # FastAPI application with CRUD endpoints
│   ├── config.py                # Configuration settings
│   ├── database.py              # SQLAlchemy models and DB management
│   ├── text_processing.py       # NLP utilities
│   ├── requirements.txt         # Python dependencies
│   │
│   └── data/                    # Database and CSV files
│       ├── raw/                 # Original CSV data
│       │   ├── products.csv
│       │   ├── reviews.csv
│       │   ├── users.csv
│       │   └── user_interactions.csv
│       └── processed/           # SQLite database
│           └── smartshop.db
│
├── frontend/                     # React Frontend (Moved from frontend_temp)
│   ├── src/
│   │   ├── components/          # Reusable React components
│   │   │   ├── Layout.jsx       # Main layout with navigation
│   │   │   ├── ProductCard.jsx  # Product display component
│   │   │   ├── StatsCard.jsx    # Statistics card component
│   │   │   └── LoadingSpinner.jsx
│   │   │
│   │   ├── pages/               # Page components
│   │   │   ├── HomePage.jsx     # Dashboard home
│   │   │   ├── ProductsPage.jsx # Product search & recommendations
│   │   │   ├── UsersPage.jsx    # User recommendations
│   │   │   ├── InsightsPage.jsx # Sentiment analysis
│   │   │   ├── AnalyticsPage.jsx # System analytics
│   │   │   └── AdminPage.jsx    # Admin management panel (NEW)
│   │   │
│   │   ├── lib/
│   │   │   ├── api.js           # API integration with CRUD operations
│   │   │   └── utils.js         # Utility functions
│   │   │
│   │   ├── App.jsx              # Main app with routing
│   │   └── main.jsx             # Entry point
│   │
│   ├── package.json             # Node.js dependencies
│   ├── vite.config.js           # Vite configuration
│   └── tailwind.config.js       # Tailwind CSS configuration
│
├── .gitignore                   # Git ignore rules
├── PROJECT.md                   # This file - Project documentation
├── run_backend.bat              # Start backend server
├── run_frontend.bat             # Start frontend dev server
└── RUN_PROJECT.bat              # Start both servers simultaneously
```

## 🗄️ Database Choice: SQLite

### Why SQLite?

We've chosen **SQLite** as our database for the following reasons:

#### ✅ Advantages

1. **Zero Configuration**: No separate database server to install or configure
2. **Portable**: Single file database that can be easily backed up and moved
3. **Perfect for Development**: Ideal for prototyping and development phase
4. **Lightweight**: Minimal resource usage and fast performance
5. **ACID Compliant**: Full transaction support and data integrity
6. **Python Integration**: Excellent support through SQLAlchemy ORM
7. **No Administration**: No database server maintenance required

#### 📊 Database Schema

**Products Table**
- `product_id` (Primary Key, Auto-increment)
- `product_name` (Required)
- `category` (Required: Electronics, Clothes, Home)
- `subcategory` (Optional)
- `brand` (Optional)
- `price` (Required, Float)
- `description` (Text)
- `created_at` (Timestamp)

**Users Table**
- `user_id` (Primary Key, Auto-increment)
- `username` (Unique, Required)
- `email` (Unique, Required)
- `created_at` (Timestamp)

**Reviews Table**
- `review_id` (Primary Key, Auto-increment)
- `product_id` (Foreign Key → Products)
- `user_id` (Foreign Key → Users)
- `rating` (1-5, Required)
- `review_text` (Text, Optional)
- `review_date` (Timestamp)
- `sentiment_score` (Float, Auto-calculated)
- `sentiment_label` (positive/neutral/negative, Auto-calculated)

**User Interactions Table**
- `interaction_id` (Primary Key, Auto-increment)
- `user_id` (Foreign Key → Users)
- `product_id` (Foreign Key → Products)
- `interaction_type` (view/cart_add/purchase)
- `timestamp` (Timestamp)

#### 🔄 Migration Path

For production scaling, SQLite can be easily migrated to:
- **PostgreSQL**: For higher concurrency and advanced features
- **MySQL**: For large-scale deployments
- **MongoDB**: For flexible schema requirements

The SQLAlchemy ORM makes this migration straightforward with minimal code changes.

## 🚀 How to Run

### Prerequisites

- Python 3.8 or higher
- Node.js 16 or higher
- npm or yarn

### Quick Start (Recommended)

**Option 1: One-Click Launch**
```bash
# Double-click or run:
RUN_PROJECT.bat
```

This automatically starts:
- Backend API on http://localhost:8000
- Frontend app on http://localhost:5173

### Manual Start

**Option 2: Start Backend and Frontend Separately**

Terminal 1 - Backend:
```bash
# Navigate to project root
cd SmartShop

# Install Python dependencies (first time only)
pip install -r backend/requirements.txt

# Start backend
python backend/api.py
```

Terminal 2 - Frontend:
```bash
# Navigate to frontend
cd SmartShop/frontend

# Install dependencies (first time only)
npm install

# Start development server
npm run dev
```

### Initial Setup

If starting from scratch:

```bash
# 1. Install Python dependencies
cd backend
pip install -r requirements.txt

# 2. Initialize database (if needed)
python -c "from database import init_database; init_database()"

# 3. Install frontend dependencies
cd ../frontend
npm install

# 4. Start development
# Use RUN_PROJECT.bat or start servers manually
```

## 🌐 Access the Application

Once both servers are running:

- **Frontend**: http://localhost:5173
- **API Documentation**: http://localhost:8000/docs (Swagger UI)
- **API Health Check**: http://localhost:8000/health

## 📱 Features & Pages

### 1. Home Page
- System overview and statistics
- Quick access to all features
- Dashboard metrics

### 2. Products Page
- Search products by name
- Filter by category, price, rating
- View product recommendations
- See explanations for suggestions

### 3. Users Page
- Select users from dropdown
- View personalized recommendations
- See user interaction history
- Browse user reviews

### 4. Insights Page
- Sentiment analysis by product
- Keyword extraction
- Positive/negative review analysis
- Sentiment trends over time

### 5. Analytics Page
- Overall system statistics
- Category distribution
- Price analytics
- Review metrics

### 6. **Admin Panel (NEW)**
- **Product Management**:
  - Add new products with full details
  - Edit existing products
  - Delete products
  - View all products in real-time

- **User Management**:
  - Create new users
  - View user list
  - Delete users

- **Review Management**:
  - Add reviews for products
  - Automatic sentiment calculation
  - View all reviews with sentiment labels
  - Delete reviews

## 🔧 Technology Stack

### Backend
- **Framework**: FastAPI 0.104+
- **Database ORM**: SQLAlchemy 2.0+
- **Database**: SQLite
- **Machine Learning**: scikit-learn 1.3+
- **NLP**: NLTK 3.8+, TextBlob 0.17+
- **Data Processing**: pandas 2.1+, numpy 1.25+
- **Server**: Uvicorn (ASGI server)

### Frontend
- **Framework**: React 19
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **Routing**: React Router
- **HTTP Client**: Axios
- **Icons**: Lucide React

### AI/ML Features
- **Content-Based Filtering**: TF-IDF vectorization + Cosine similarity
- **Sentiment Analysis**: TextBlob polarity analysis
- **Keyword Extraction**: TF-IDF with bigrams
- **Text Processing**: NLTK tokenization and lemmatization

## 📊 API Endpoints

### Products
- `GET /products` - List all products
- `GET /products/{id}` - Get product details
- `POST /products` - Create new product
- `PUT /products/{id}` - Update product
- `DELETE /products/{id}` - Delete product

### Reviews
- `GET /reviews` - List all reviews
- `POST /reviews` - Create new review (auto-calculates sentiment)
- `DELETE /reviews/{id}` - Delete review

### Users
- `GET /users` - List all users
- `GET /users/{id}` - Get user details
- `POST /users` - Create new user
- `DELETE /users/{id}` - Delete user

### Categories
- `GET /categories` - Get category statistics

### Statistics
- `GET /stats/dashboard` - Get overall dashboard stats

### System
- `GET /health` - Health check endpoint
- `GET /` - API info

## 💾 Data Management

### Real Data Only
- **No Dummy Data**: All data is managed through the admin panel
- **Manual Entry**: Admin can add products, users, and reviews manually
- **CSV Import**: Can import data from CSV files (stored in `backend/data/raw/`)
- **Auto-Sentiment**: Reviews automatically analyzed for sentiment

### Data Flow
1. Admin adds product through admin panel
2. Admin adds users
3. Admin adds reviews for products
4. System automatically calculates sentiment
5. ML engine builds recommendations based on real data

## 🔐 Future Enhancements

### Phase 2 (Docker & Deployment)
- Docker containerization
- Docker Compose for multi-container setup
- Production-ready configuration
- Environment variables management

### Phase 3 (Advanced Features)
- User authentication and authorization
- Role-based access control (Admin/User roles)
- Product image upload and management
- Collaborative filtering recommendations
- Real-time notifications
- Export data to CSV/Excel
- Bulk import functionality

### Phase 4 (Scaling)
- Migration to PostgreSQL/MySQL
- Redis caching layer
- Elasticsearch for advanced search
- Microservices architecture
- Kubernetes deployment

## 🧪 Testing

```bash
# Backend tests (to be implemented)
cd backend
pytest

# Frontend tests (to be implemented)
cd frontend
npm test
```

## 📝 Development Guidelines

### Adding New Products
1. Navigate to Admin page
2. Click "Products" tab
3. Fill in product details
4. Click "Create Product"

### Adding New Reviews
1. Navigate to Admin page
2. Click "Reviews" tab
3. Enter Product ID and User ID
4. Add rating (1-5) and review text
5. Click "Create Review"
6. Sentiment is automatically calculated

### Managing Users
1. Navigate to Admin page
2. Click "Users" tab
3. Add username and email
4. Click "Create User"

## 🐛 Troubleshooting

### Backend won't start
```bash
# Check Python version
python --version  # Should be 3.8+

# Reinstall dependencies
pip install -r backend/requirements.txt

# Check if port 8000 is available
netstat -ano | findstr :8000
```

### Frontend won't start
```bash
# Check Node version
node --version  # Should be 16+

# Clear cache and reinstall
cd frontend
rm -rf node_modules package-lock.json
npm install
npm run dev
```

### Database errors
```bash
# Reinitialize database
cd backend
python -c "from database import drop_database, init_database; drop_database(); init_database()"
```

## 📞 Support & Contact

For issues or questions:
1. Check the API documentation at `/docs`
2. Review this PROJECT.md file
3. Check console logs for errors

## 📜 License

This project is for educational and commercial use.

---

## 🎯 Project Status

**Current Version**: 1.0.0

**Status**: ✅ Production Ready (Development Phase)

**Last Updated**: October 2024

**Created By**: SmartShop Development Team

---

**Made with ❤️ using React, FastAPI, and AI**







