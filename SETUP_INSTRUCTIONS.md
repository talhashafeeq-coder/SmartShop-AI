# 🚀 SmartShop Setup Instructions

## ✅ Project Restructuring Complete!

The project has been restructured with a clean folder organization. Follow these final steps to complete the setup.

## 📁 Final Structure Steps

### Step 1: Finalize Frontend Folder

You have two frontend folders currently:
- `frontend/` - Old Next.js frontend (to be removed)
- `frontend_temp/` - New React + Vite frontend with Admin panel

**Action Required:**

```powershell
# In PowerShell, run these commands:

# Remove old frontend folder
Remove-Item -Path "frontend" -Recurse -Force

# Rename frontend_temp to frontend
Rename-Item -Path "frontend_temp" -NewName "frontend"
```

**Or manually:**
1. Delete the existing `frontend` folder
2. Rename `frontend_temp` to `frontend`

### Step 2: Verify Backend Structure

Your backend folder should have:
```
backend/
├── api.py                   ✅ Main FastAPI application
├── config.py                ✅ Configuration
├── database.py              ✅ Database models
├── text_processing.py       ✅ NLP utilities
├── requirements.txt         ✅ Python dependencies
└── data/                    ✅ Database and CSV files
    ├── raw/                 ✅ CSV files
    │   ├── products.csv
    │   ├── reviews.csv
    │   ├── users.csv
    │   └── user_interactions.csv
    └── processed/           ✅ SQLite database
        └── smartshop.db
```

### Step 3: Install Dependencies

#### Backend:
```bash
cd backend
pip install -r requirements.txt

# Download NLTK data (required for NLP)
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords'); nltk.download('wordnet')"
```

#### Frontend:
```bash
cd frontend
npm install
```

### Step 4: Initialize Database (if needed)

If the database doesn't exist:

```bash
cd backend
python -c "from database import init_database; init_database()"
```

## 🚀 Running the Application

### Option 1: One-Click Launch (Recommended)

Simply double-click:
```
RUN_PROJECT.bat
```

This will:
- Install dependencies
- Start backend on port 8000
- Start frontend on port 5173
- Open browser automatically

### Option 2: Manual Launch

**Terminal 1 - Backend:**
```bash
python backend\api.py
# Or
cd backend
python api.py
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

## 🌐 Access Points

Once running:
- **Frontend Application**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **API Health Check**: http://localhost:8000/health

## 📱 Using the Admin Panel

1. Open http://localhost:5173
2. Click on **"Admin"** in the navigation menu
3. You'll see three tabs:
   - **Products**: Add, edit, delete products
   - **Users**: Create and manage users
   - **Reviews**: Add reviews with automatic sentiment analysis

### Adding Your First Product

1. Go to Admin → Products tab
2. Fill in the form:
   - Product Name: "Wireless Headphones"
   - Category: "Electronics"
   - Subcategory: "Audio"
   - Brand: "TechBrand"
   - Price: "99.99"
   - Description: "High-quality wireless headphones with noise cancellation"
3. Click "Create Product"

### Adding a Review

1. Go to Admin → Users tab first, create a user
2. Note the User ID shown
3. Go to Admin → Products tab, note a Product ID
4. Go to Admin → Reviews tab
5. Enter Product ID and User ID
6. Set rating (1-5)
7. Write review text
8. Click "Create Review"
9. **Sentiment is automatically calculated!**

## 📂 Old Files to Remove (Optional)

These old files are now obsolete and can be deleted:

```
SmartShop/
├── src/                     ❌ Old backend (replaced by backend/)
├── dashboard/               ❌ Old Streamlit dashboard
├── React/frontreact/        ❌ Old React location
├── run_api.bat              ❌ Old batch file
├── run_react_frontend.bat   ❌ Old batch file
├── setup.py                 ❌ Old setup script
└── recommerder.txt          ❌ Old notes
```

**To delete old files:**
```powershell
Remove-Item -Path "src" -Recurse -Force
Remove-Item -Path "dashboard" -Recurse -Force
Remove-Item -Path "React" -Recurse -Force
Remove-Item -Path "run_api.bat", "run_react_frontend.bat", "setup.py", "recommerder.txt" -Force
```

## ✅ Verification Checklist

- [ ] Backend folder exists with all files
- [ ] Frontend folder exists (renamed from frontend_temp)
- [ ] Backend dependencies installed
- [ ] Frontend dependencies installed
- [ ] NLTK data downloaded
- [ ] Database initialized
- [ ] Can access http://localhost:8000/docs
- [ ] Can access http://localhost:5173
- [ ] Admin panel loads and works

## 🔧 Troubleshooting

### Backend Issues

**Port 8000 already in use:**
```bash
# Find process using port 8000
netstat -ano | findstr :8000

# Kill the process (replace PID with actual number)
taskkill /F /PID <PID>
```

**Import errors:**
```bash
# Reinstall dependencies
cd backend
pip install -r requirements.txt --force-reinstall
```

### Frontend Issues

**Port 5173 already in use:**
```bash
# Kill Node processes
taskkill /F /IM node.exe
```

**Module not found errors:**
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### Database Issues

**Database locked or corrupted:**
```bash
cd backend
# Backup existing data first!
# Then reinitialize
python -c "from database import drop_database, init_database; drop_database(); init_database()"
```

## 📚 Documentation

- **Main Documentation**: See `PROJECT.md`
- **API Documentation**: http://localhost:8000/docs (when running)
- **Database Schema**: See `PROJECT.md` → Database Choice section

## 🎯 Next Steps

After setup:

1. **Add Real Data**: Use the admin panel to add your products
2. **Add Users**: Create user accounts
3. **Add Reviews**: Add reviews to products
4. **Test Features**: Try product search, recommendations, insights
5. **Explore Analytics**: View sentiment analysis and statistics

## 🆘 Need Help?

If you encounter issues:

1. Check that both backend and frontend are running
2. Check browser console for errors (F12)
3. Check backend terminal for error messages
4. Verify all dependencies are installed
5. Review `PROJECT.md` for detailed information

## ✨ You're All Set!

Your SmartShop system is now properly structured and ready to use with:
- ✅ Clean folder organization
- ✅ Backend API with CRUD operations
- ✅ React frontend with Admin panel
- ✅ SQLite database
- ✅ AI-powered recommendations
- ✅ Automatic sentiment analysis
- ✅ Real data management (no dummy data!)

**Enjoy building your e-commerce platform! 🛒**














