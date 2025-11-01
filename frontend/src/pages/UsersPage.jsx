import { useState, useEffect } from 'react';
import ProductCard from '../components/ProductCard';
import LoadingSpinner from '../components/LoadingSpinner';
import ReviewsModal from '../components/ReviewsModal';
import { User } from 'lucide-react';
import { getUserRecommendations, getReviews } from '../lib/api';
import { useAuth } from '../contexts/AuthContext';
import { useNavigate } from 'react-router-dom';

export default function UsersPage() {
  const { user, isAuthenticated } = useAuth();
  const navigate = useNavigate();
  const [recommendations, setRecommendations] = useState([]);
  const [userReviews, setUserReviews] = useState([]);
  const [loading, setLoading] = useState(true);
  const [reviewsModalProduct, setReviewsModalProduct] = useState(null);

  useEffect(() => {
    // Redirect to login if not authenticated
    if (!isAuthenticated) {
      navigate('/login');
      return;
    }

    // Only load data for logged-in user
    if (user && user.user_id) {
      loadUserData();
    }
  }, [user, isAuthenticated, navigate]);

  const loadUserData = async () => {
    if (!user || !user.user_id) return;
    
    setLoading(true);
    try {
      // Get personalized recommendations for logged-in user only
      const data = await getUserRecommendations(user.user_id, 10);
      setRecommendations(data?.recommendations || []);
      
      // Get logged-in user's review history only
      const reviewsData = await getReviews(0, 100, null, user.user_id);
      setUserReviews(Array.isArray(reviewsData) ? reviewsData : []);
    } catch (error) {
      console.error('Error getting recommendations:', error);
      setRecommendations([]);
      setUserReviews([]);
    } finally {
      setLoading(false);
    }
  };

  if (!isAuthenticated || !user) {
    return null; // Will redirect
  }

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-4">Your Recommendations</h1>
        <p className="text-gray-600">
          Personalized product recommendations based on your review history and preferences.
        </p>
      </div>

      {/* Logged-in User Info Only */}
      <div className="bg-white rounded-lg shadow-md p-6 mb-8">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <div className="bg-blue-100 p-3 rounded-full">
              <User className="h-8 w-8 text-blue-600" />
            </div>
            <div>
              <h2 className="text-xl font-bold text-gray-900">{user.username}</h2>
              <p className="text-gray-600">{user.email}</p>
            </div>
          </div>
          {userReviews.length > 0 && (
            <div className="text-right">
              <p className="text-sm text-gray-600">Reviews Given:</p>
              <p className="text-2xl font-bold text-blue-600">{userReviews.length}</p>
            </div>
          )}
        </div>
      </div>

      {/* User's Review History */}
      {userReviews.length > 0 && (
        <div className="bg-white rounded-lg shadow-md p-6 mb-8">
          <h2 className="text-2xl font-bold text-gray-900 mb-4">Your Review History</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {userReviews.map((review) => (
              <div key={review.review_id} className="border border-gray-200 rounded-lg p-4">
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center space-x-1">
                    {[...Array(5)].map((_, i) => (
                      <span key={i} className={i < review.rating ? 'text-yellow-400' : 'text-gray-300'}>
                        ★
                      </span>
                    ))}
                  </div>
                  <span className={`text-xs px-2 py-1 rounded-full ${
                    review.sentiment_label === 'positive' ? 'bg-green-100 text-green-700' :
                    review.sentiment_label === 'negative' ? 'bg-red-100 text-red-700' :
                    'bg-gray-100 text-gray-700'
                  }`}>
                    {review.sentiment_label || 'neutral'}
                  </span>
                </div>
                {review.review_text && (
                  <p className="text-sm text-gray-700 line-clamp-3">{review.review_text}</p>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Recommendations */}
      {loading ? (
        <LoadingSpinner />
      ) : recommendations.length > 0 ? (
        <div>
          <h2 className="text-2xl font-bold text-gray-900 mb-2">
            Personalized Recommendations ({recommendations.length})
          </h2>
          <p className="text-gray-600 mb-4">
            Based on your review history and preferences
          </p>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {recommendations.map((rec) => (
              <div key={rec.product_id} className="relative">
                <ProductCard 
                  product={rec}
                  onViewReviews={() => setReviewsModalProduct(rec)}
                  showViewReviews
                />
                {rec.recommendation_score && (
                  <div className="absolute top-4 right-4 bg-green-100 text-green-700 px-3 py-1 rounded-full text-sm font-medium">
                    {rec.recommendation_score > 0.8 && '★ Highly Recommended'}
                    {rec.recommendation_score > 0.6 && rec.recommendation_score <= 0.8 && '✓ Good Match'}
                    {rec.recommendation_score <= 0.6 && '• Suggested'}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      ) : (
        <div className="text-center py-12">
          <p className="text-gray-500">No recommendations available yet. Start reviewing products to get personalized recommendations!</p>
        </div>
      )}

      {/* Reviews Modal */}
      {reviewsModalProduct && (
        <ReviewsModal
          product={reviewsModalProduct}
          onClose={() => setReviewsModalProduct(null)}
        />
      )}
    </div>
  );
}
