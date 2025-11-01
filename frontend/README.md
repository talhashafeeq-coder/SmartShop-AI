# SmartShop Recommender - React Frontend

Modern React frontend for the SmartShop Recommender System built with Vite.

## 🚀 Quick Start

```bash
# Install dependencies (already done)
npm install

# Run development server
npm run dev
```

Open [http://localhost:5173](http://localhost:5173) in your browser.

## 📦 What's Included

- **Home Page** - System overview and statistics
- **Product Search** - Search and get AI recommendations
- **User Recommendations** - Personalized suggestions
- **Review Insights** - Sentiment analysis and keywords
- **Analytics** - System metrics and performance

## 🛠️ Technology Stack

- **React 19** - UI framework
- **Vite** - Build tool & dev server
- **React Router** - Client-side routing
- **Tailwind CSS** - Styling
- **Lucide React** - Icons
- **Axios** - HTTP client

## 📁 Project Structure

```
src/
├── components/        # Reusable components
│   ├── Layout.jsx
│   ├── ProductCard.jsx
│   ├── StatsCard.jsx
│   └── LoadingSpinner.jsx
├── pages/            # Page components
│   ├── HomePage.jsx
│   ├── ProductsPage.jsx
│   ├── UsersPage.jsx
│   ├── InsightsPage.jsx
│   └── AnalyticsPage.jsx
├── lib/              # Utilities
│   ├── api.js       # API client
│   └── utils.js     # Helper functions
├── App.jsx          # Main app component
└── main.jsx         # Entry point
```

## 🔧 Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build
- `npm run lint` - Run ESLint

## 🌐 API Connection

The frontend connects to the FastAPI backend at:
- **Development**: http://localhost:8000
- **Production**: Configure in `src/lib/api.js`

## ✨ Features

- ✅ Fast development with Vite HMR
- ✅ Modern React with Hooks
- ✅ Responsive design with Tailwind CSS
- ✅ Client-side routing with React Router
- ✅ Clean component architecture
- ✅ Beautiful UI with smooth animations

## 📝 Note

Make sure the FastAPI backend is running before starting the frontend!
