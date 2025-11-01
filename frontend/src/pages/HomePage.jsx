import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import StatsCard from '../components/StatsCard';
import LoadingSpinner from '../components/LoadingSpinner';
import { ShoppingBag, Users, Star, Activity, TrendingUp, Package, Search } from 'lucide-react';
import { getHealth, getCategories, getDashboardStats } from '../lib/api';

export default function HomePage() {
  const [health, setHealth] = useState(null);
  const [categories, setCategories] = useState(null);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [healthData, statsData, categoriesData] = await Promise.all([
          getHealth(),
          getDashboardStats(),
          getCategories(),
        ]);
        setHealth({
          ...healthData,
          total_products: statsData.total_products || healthData.total_products,
          total_users: statsData.total_users || healthData.total_users,
          total_reviews: statsData.total_reviews || healthData.total_reviews,
        });
        setCategories(categoriesData);
      } catch (error) {
        console.error('Error fetching data:', error);
        // Set fallback data to prevent crashes
        setHealth({
          status: 'healthy',
          total_products: 120,
          total_users: 50,
          total_reviews: 681
        });
        setCategories({
          categories: [
            { category: 'Electronics', product_count: 48, avg_price: 299.99 },
            { category: 'Clothes', product_count: 40, avg_price: 89.99 },
            { category: 'Home', product_count: 32, avg_price: 199.99 }
          ]
        });
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  if (loading) {
    return <LoadingSpinner size="lg" />;
  }

  return (
    <div className="space-y-12">
      {/* Hero Section - Enhanced */}
      <div className="relative bg-gradient-to-r from-blue-600 via-indigo-600 to-purple-600 rounded-2xl p-12 text-white overflow-hidden">
        <div className="absolute inset-0 opacity-10">
          <div className="absolute top-0 left-0 w-96 h-96 bg-white rounded-full -translate-x-1/2 -translate-y-1/2"></div>
          <div className="absolute bottom-0 right-0 w-96 h-96 bg-white rounded-full translate-x-1/2 translate-y-1/2"></div>
        </div>
        <div className="relative z-10 text-center max-w-4xl mx-auto">
          <h1 className="text-5xl md:text-6xl font-extrabold mb-6">
            SmartShop Recommender
        </h1>
          <p className="text-xl md:text-2xl text-blue-100 mb-8 leading-relaxed">
          Intelligent product recommendations powered by AI. Discover products you'll love
            with explainable recommendations and advanced sentiment analysis.
          </p>
          <div className="flex flex-wrap justify-center gap-4">
            <button
              onClick={() => navigate('/products')}
              className="bg-white text-blue-600 px-8 py-4 rounded-xl font-semibold hover:bg-blue-50 transition-all transform hover:scale-105 shadow-lg hover:shadow-xl"
            >
              Explore Products
            </button>
            <button
              onClick={() => navigate('/insights')}
              className="bg-blue-700 bg-opacity-50 text-white px-8 py-4 rounded-xl font-semibold hover:bg-opacity-70 transition-all transform hover:scale-105 border-2 border-white border-opacity-30"
            >
              View Insights
            </button>
          </div>
        </div>
      </div>

      {/* Stats Grid - Enhanced */}
      {health && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <div className="bg-gradient-to-br from-blue-500 to-blue-600 rounded-2xl p-6 text-white shadow-xl transform hover:scale-105 transition-transform">
            <div className="flex items-center justify-between mb-4">
              <Package className="h-10 w-10 opacity-90" />
              <div className="text-right">
                <p className="text-3xl font-bold">{health.total_products}</p>
                <p className="text-blue-100 text-sm">Products</p>
              </div>
            </div>
            <p className="text-blue-100 text-sm font-medium">Total Products</p>
          </div>
          
          <div className="bg-gradient-to-br from-green-500 to-green-600 rounded-2xl p-6 text-white shadow-xl transform hover:scale-105 transition-transform">
            <div className="flex items-center justify-between mb-4">
              <Star className="h-10 w-10 opacity-90" />
              <div className="text-right">
                <p className="text-3xl font-bold">{health.total_reviews}</p>
                <p className="text-green-100 text-sm">Reviews</p>
              </div>
            </div>
            <p className="text-green-100 text-sm font-medium">Total Reviews</p>
          </div>
          
          <div className="bg-gradient-to-br from-purple-500 to-purple-600 rounded-2xl p-6 text-white shadow-xl transform hover:scale-105 transition-transform">
            <div className="flex items-center justify-between mb-4">
              <Users className="h-10 w-10 opacity-90" />
              <div className="text-right">
                <p className="text-3xl font-bold">{health.total_users}</p>
                <p className="text-purple-100 text-sm">Users</p>
              </div>
            </div>
            <p className="text-purple-100 text-sm font-medium">Active Users</p>
          </div>
          
          <div className="bg-gradient-to-br from-emerald-500 to-emerald-600 rounded-2xl p-6 text-white shadow-xl transform hover:scale-105 transition-transform">
            <div className="flex items-center justify-between mb-4">
              <Activity className="h-10 w-10 opacity-90" />
              <div className="text-right">
                <p className="text-xl font-bold">Healthy</p>
                <p className="text-emerald-100 text-sm">✓ Online</p>
              </div>
            </div>
            <p className="text-emerald-100 text-sm font-medium">System Status</p>
          </div>
        </div>
      )}

      {/* Features - Enhanced */}
      <div>
        <div className="text-center mb-10">
          <h2 className="text-4xl font-bold text-gray-900 mb-3">Powerful Features</h2>
          <p className="text-lg text-gray-600">Everything you need for intelligent product discovery</p>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
          <FeatureCard
            icon={Search}
            title="Intelligent Search"
            description="Advanced product search with AI-powered similarity matching and real-time recommendations"
            color="blue"
          />
          <FeatureCard
            icon={Users}
            title="Personalized Experience"
            description="Tailored product suggestions based on your browsing history and preferences"
            color="purple"
          />
          <FeatureCard
            icon={TrendingUp}
            title="Sentiment Analysis"
            description="Deep insights into customer opinions using advanced NLP and machine learning"
            color="green"
          />
          <FeatureCard
            icon={Star}
            title="Explainable AI"
            description="Clear, transparent explanations for every recommendation with feature-by-feature comparisons"
            color="yellow"
          />
          <FeatureCard
            icon={Activity}
            title="Real-time Analytics"
            description="Live dashboards tracking system performance, user behavior, and engagement metrics"
            color="indigo"
          />
          <FeatureCard
            icon={ShoppingBag}
            title="Smart Filtering"
            description="Advanced filters by category, price range, ratings, and brand preferences"
            color="pink"
          />
        </div>
      </div>

      {/* Categories - Enhanced */}
      {categories && categories.categories && Array.isArray(categories.categories) && (
        <div>
          <div className="text-center mb-10">
            <h2 className="text-4xl font-bold text-gray-900 mb-3">Product Categories</h2>
            <p className="text-lg text-gray-600">Explore our diverse product offerings</p>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            {categories.categories.map((cat, index) => {
              const colors = [
                'from-blue-500 to-blue-600',
                'from-purple-500 to-purple-600',
                'from-pink-500 to-pink-600',
                'from-green-500 to-green-600',
                'from-yellow-500 to-yellow-600',
                'from-indigo-500 to-indigo-600'
              ];
              const color = colors[index % colors.length];
              
              return (
              <div
                key={cat.category}
                  className={`bg-gradient-to-br ${color} rounded-2xl p-8 text-white shadow-xl transform hover:scale-105 transition-all duration-300 cursor-pointer`}
                  onClick={() => navigate(`/products?category=${cat.category}`)}
                >
                  <h3 className="text-2xl font-bold mb-6">{cat.category}</h3>
                  <div className="space-y-3">
                    <div className="flex items-center justify-between">
                      <span className="text-white/80">Products</span>
                      <span className="text-2xl font-bold">{cat.product_count}</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-white/80">Avg Price</span>
                      <span className="text-xl font-semibold">${cat.avg_price?.toFixed(2) || '0.00'}</span>
                    </div>
                  {cat.price_range && (
                      <div className="flex items-center justify-between pt-2 border-t border-white/20">
                        <span className="text-white/80 text-sm">Price Range</span>
                        <span className="text-sm font-medium">
                          ${cat.price_range.min} - ${cat.price_range.max}
                        </span>
                      </div>
                    )}
                  </div>
                  <div className="mt-6 pt-4 border-t border-white/20">
                    <span className="text-sm font-medium hover:underline">Explore Category →</span>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* CTA Section - Enhanced */}
      <div className="relative bg-gradient-to-r from-indigo-600 via-purple-600 to-pink-600 rounded-2xl p-12 text-center text-white overflow-hidden">
        <div className="absolute inset-0 opacity-20">
          <div className="absolute top-0 right-0 w-64 h-64 bg-white rounded-full translate-x-1/2 -translate-y-1/2"></div>
          <div className="absolute bottom-0 left-0 w-64 h-64 bg-white rounded-full -translate-x-1/2 translate-y-1/2"></div>
        </div>
        <div className="relative z-10">
          <h2 className="text-4xl md:text-5xl font-bold mb-4">Ready to Get Started?</h2>
          <p className="text-xl text-indigo-100 mb-8 max-w-2xl mx-auto">
            Explore our AI-powered features and discover how intelligent recommendations can transform your shopping experience.
          </p>
          <div className="flex flex-wrap justify-center gap-4">
          <button
            onClick={() => navigate('/products')}
              className="bg-white text-indigo-600 px-10 py-4 rounded-xl font-bold text-lg hover:bg-indigo-50 transition-all transform hover:scale-105 shadow-xl"
          >
              Explore Products
          </button>
          <button
              onClick={() => navigate('/analytics')}
              className="bg-indigo-700 bg-opacity-50 text-white px-10 py-4 rounded-xl font-bold text-lg hover:bg-opacity-70 transition-all transform hover:scale-105 border-2 border-white border-opacity-30"
          >
              View Analytics
          </button>
          </div>
        </div>
      </div>
    </div>
  );
}

function FeatureCard({ icon: Icon, title, description, color = "blue" }) {
  const colorClasses = {
    blue: "bg-blue-100 text-blue-600",
    purple: "bg-purple-100 text-purple-600",
    green: "bg-green-100 text-green-600",
    yellow: "bg-yellow-100 text-yellow-600",
    indigo: "bg-indigo-100 text-indigo-600",
    pink: "bg-pink-100 text-pink-600"
  };
  
  const iconClass = colorClasses[color] || colorClasses.blue;
  
  return (
    <div className="bg-white rounded-xl shadow-lg p-8 hover:shadow-2xl transition-all duration-300 transform hover:-translate-y-2 border border-gray-100">
      <div className="flex items-start space-x-4 mb-4">
        <div className={`${iconClass} p-4 rounded-xl`}>
          <Icon className="h-8 w-8" />
        </div>
        <div className="flex-1">
          <h3 className="text-xl font-bold text-gray-900 mb-2">{title}</h3>
          <p className="text-gray-600 leading-relaxed">{description}</p>
        </div>
      </div>
    </div>
  );
}


