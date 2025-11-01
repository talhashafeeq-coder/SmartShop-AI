import { useState, useEffect } from 'react';
import { Star, X, ThumbsUp, MessageSquare, Plus } from 'lucide-react';
import { getReviews, createReview } from '../lib/api';
import LoadingSpinner from './LoadingSpinner';
import { useAuth } from '../contexts/AuthContext';
import { useNavigate } from 'react-router-dom';

export default function ReviewsModal({ product, onClose }) {
  const { user, isAuthenticated } = useAuth();
  const navigate = useNavigate();
  const [reviews, setReviews] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showAddReview, setShowAddReview] = useState(false);
  const [reviewForm, setReviewForm] = useState({
    rating: 5,
    review_text: ''
  });

  useEffect(() => {
    const fetchReviews = async () => {
      if (!product?.product_id) return;
      
      setLoading(true);
      try {
        const data = await getReviews(0, 100, product.product_id);
        setReviews(Array.isArray(data) ? data : []);
      } catch (error) {
        console.error('Error fetching reviews:', error);
        setReviews([]);
      } finally {
        setLoading(false);
      }
    };

    fetchReviews();
  }, [product]);

  const getSentimentColor = (label) => {
    switch (label) {
      case 'positive':
        return 'bg-green-100 text-green-700';
      case 'negative':
        return 'bg-red-100 text-red-700';
      default:
        return 'bg-gray-100 text-gray-700';
    }
  };

  const getSentimentEmoji = (label) => {
    switch (label) {
      case 'positive':
        return '😊';
      case 'negative':
        return '😞';
      default:
        return '😐';
    }
  };

  const handleSubmitReview = async (e) => {
    e.preventDefault();
    
    if (!isAuthenticated || !user) {
      alert('Please log in first to add a review!');
      navigate('/login');
      return;
    }

    if (!product) {
      alert('Product information is missing!');
      return;
    }

    setLoading(true);
    
    try {
      // Create review using API - automatically uses logged-in user
      await createReview({
        product_id: product.product_id,
        rating: reviewForm.rating,
        review_text: reviewForm.review_text
      });
      
      alert('Your review has been added successfully! 🎉');
      
      // Reset form
      setReviewForm({
        rating: 5,
        review_text: ''
      });
      setShowAddReview(false);
      
      // Reload reviews
      const data = await getReviews(0, 100, product.product_id);
      setReviews(Array.isArray(data) ? data : []);
    } catch (error) {
      console.error('Error submitting review:', error);
      alert('Error submitting review: ' + (error.response?.data?.detail || 'Please try again.'));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4" onClick={onClose}>
      <div 
        className="bg-white rounded-lg max-w-3xl w-full max-h-[90vh] flex flex-col"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b border-gray-200">
          <div className="flex-1">
            <h2 className="text-2xl font-bold text-gray-900">{product?.product_name}</h2>
            <p className="text-gray-600 mt-1">Customer Reviews ({reviews.length})</p>
          </div>
          <div className="flex gap-2">
            <button
              onClick={() => setShowAddReview(!showAddReview)}
              className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors flex items-center space-x-2"
            >
              <Plus className="h-4 w-4" />
              <span>Add Review</span>
            </button>
            <button
              onClick={onClose}
              className="ml-4 p-2 hover:bg-gray-100 rounded-full transition-colors"
            >
              <X className="h-6 w-6 text-gray-600" />
            </button>
          </div>
        </div>

        {/* Add Review Form */}
        {showAddReview && (
          <div className="p-6 bg-blue-50 border-b border-gray-200">
            <h3 className="text-lg font-semibold mb-4">Write a Review</h3>
            {!isAuthenticated ? (
              <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4 mb-4">
                <p className="text-sm text-yellow-800">
                  Please <button onClick={() => { onClose(); navigate('/login'); }} className="underline font-semibold">log in</button> to add a review.
                </p>
              </div>
            ) : (
              <div className="bg-green-50 border border-green-200 rounded-lg p-3 mb-4">
                <p className="text-sm text-green-800">
                  Reviewing as: <span className="font-semibold">{user.username}</span>
                </p>
              </div>
            )}
            <form onSubmit={handleSubmitReview} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Rating (1-5) *
                </label>
                <input
                  type="number"
                  min="1"
                  max="5"
                  required
                  value={reviewForm.rating}
                  onChange={(e) => setReviewForm({ ...reviewForm, rating: parseInt(e.target.value) })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Review *
                </label>
                <textarea
                  rows={3}
                  required
                  value={reviewForm.review_text}
                  onChange={(e) => setReviewForm({ ...reviewForm, review_text: e.target.value })}
                  placeholder="Share your thoughts about this product..."
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>
              <div className="flex gap-2">
                <button
                  type="submit"
                  disabled={loading || !isAuthenticated}
                  className="flex-1 bg-green-600 text-white py-2 px-4 rounded-lg hover:bg-green-700 transition-colors disabled:opacity-50"
                >
                  {isAuthenticated ? 'Submit Review' : 'Log In Required'}
                </button>
                <button
                  type="button"
                  onClick={() => setShowAddReview(false)}
                  className="px-4 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50"
                >
                  Cancel
                </button>
              </div>
            </form>
          </div>
        )}

        {/* Reviews List */}
        <div className="flex-1 overflow-y-auto p-6">
          {loading ? (
            <LoadingSpinner />
          ) : reviews.length === 0 ? (
            <div className="text-center py-12">
              <MessageSquare className="h-12 w-12 text-gray-300 mx-auto mb-4" />
              <p className="text-gray-500">No reviews yet</p>
            </div>
          ) : (
            <div className="space-y-4">
              {reviews.map((review) => (
                <div key={review.review_id} className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow">
                  {/* Review Header */}
                  <div className="flex items-start justify-between mb-2">
                    <div className="flex items-center space-x-3">
                      <div className="w-10 h-10 bg-blue-100 rounded-full flex items-center justify-center">
                        <span className="text-blue-600 font-semibold text-sm">
                          {review.username ? review.username.charAt(0).toUpperCase() : 'U'}
                        </span>
                      </div>
                      <div>
                        <p className="font-semibold text-gray-900">
                          {review.username || `User ${review.user_id}`}
                        </p>
                        <p className="text-sm text-gray-500">
                          {new Date(review.review_date).toLocaleDateString()}
                        </p>
                      </div>
                    </div>
                    
                    {/* Rating Stars */}
                    <div className="flex items-center space-x-1">
                      {[...Array(5)].map((_, i) => (
                        <Star
                          key={i}
                          className={`h-5 w-5 ${
                            i < (review.rating || 0)
                              ? 'text-yellow-400 fill-current'
                              : 'text-gray-300'
                          }`}
                        />
                      ))}
                    </div>
                  </div>

                  {/* Review Text */}
                  {review.review_text && (
                    <p className="text-gray-700 mb-3 leading-relaxed">{review.review_text}</p>
                  )}

                  {/* Sentiment */}
                  {review.sentiment_label && (
                    <div className="flex items-center space-x-2">
                      <span
                        className={`px-3 py-1 rounded-full text-sm font-medium ${getSentimentColor(
                          review.sentiment_label
                        )}`}
                      >
                        {getSentimentEmoji(review.sentiment_label)} {review.sentiment_label}
                      </span>
                      {review.sentiment_score !== null && review.sentiment_score !== undefined && (
                        <span className="text-xs text-gray-500">
                          Sentiment: {review.sentiment_score.toFixed(2)}
                        </span>
                      )}
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="p-4 border-t border-gray-200 bg-gray-50 rounded-b-lg">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-6">
              <div className="text-sm">
                <span className="text-gray-600">Positive:</span>
                <span className="ml-2 font-semibold text-green-600">
                  {reviews.filter(r => r.sentiment_label === 'positive').length}
                </span>
              </div>
              <div className="text-sm">
                <span className="text-gray-600">Neutral:</span>
                <span className="ml-2 font-semibold text-gray-600">
                  {reviews.filter(r => r.sentiment_label === 'neutral').length}
                </span>
              </div>
              <div className="text-sm">
                <span className="text-gray-600">Negative:</span>
                <span className="ml-2 font-semibold text-red-600">
                  {reviews.filter(r => r.sentiment_label === 'negative').length}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}


