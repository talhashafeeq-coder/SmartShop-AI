import { Star, TrendingUp, Eye, ShoppingCart } from 'lucide-react';
import { formatPrice, formatRating } from '../lib/utils';

export default function ProductCard({ product, showSimilarity, onClick, onViewReviews, showViewReviews, onOrder, showOrderButton }) {
  return (
    <div
      onClick={onClick}
      className={`bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition-all duration-200 ${
        onClick ? 'cursor-pointer hover:scale-[1.02]' : ''
      } animate-fade-in`}
    >
      {/* Header */}
      <div className="flex justify-between items-start mb-3">
        <div className="flex-1">
          <h3 className="text-lg font-semibold text-gray-900 line-clamp-2">
            {product.product_name}
          </h3>
          <p className="text-sm text-gray-500 mt-1">
            {product.brand} • {product.category}
          </p>
        </div>
        {showSimilarity && product.similarity_score && (
          <div className="ml-3 flex items-center space-x-1 bg-primary-100 text-primary-700 px-3 py-1 rounded-full">
            <TrendingUp className="h-4 w-4" />
            <span className="text-sm font-medium">
              {(product.similarity_score * 100).toFixed(0)}%
            </span>
          </div>
        )}
      </div>

      {/* Description */}
      {product.description && (
        <p className="text-sm text-gray-600 mb-4 line-clamp-2">
          {product.description}
        </p>
      )}

      {/* Stats */}
      <div className="space-y-3 pt-4 border-t border-gray-200">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            {/* Price */}
            <div className="text-xl font-bold text-gray-900">
              {formatPrice(product.price)}
            </div>
            
            {/* Rating */}
            {product.avg_rating !== undefined && product.avg_rating > 0 && (
              <div className="flex items-center space-x-1">
                <Star className="h-5 w-5 text-yellow-400 fill-current" />
                <span className="font-medium text-gray-900">
                  {formatRating(product.avg_rating)}
                </span>
                {product.total_reviews !== undefined && (
                  <span className="text-sm text-gray-500">
                    ({product.total_reviews})
                  </span>
                )}
              </div>
            )}
          </div>

          {/* Positive Percentage */}
          {product.positive_percentage !== undefined && product.positive_percentage > 0 && (
            <div className="text-sm text-green-600 font-medium">
              {product.positive_percentage.toFixed(0)}% positive
            </div>
          )}
        </div>

        {/* Action Buttons */}
        <div className="flex gap-2">
          {/* View Reviews Button */}
          {showViewReviews && onViewReviews && product.total_reviews > 0 && (
            <button
              onClick={(e) => {
                e.stopPropagation(); // Prevent the card click
                onViewReviews();
              }}
              className="flex-1 bg-blue-50 text-blue-600 py-2 px-4 rounded-lg hover:bg-blue-100 transition-colors flex items-center justify-center space-x-2 font-medium"
            >
              <Eye className="h-4 w-4" />
              <span>View Reviews ({product.total_reviews})</span>
            </button>
          )}

          {/* Order Button */}
          {showOrderButton && onOrder && (
            <button
              onClick={(e) => {
                e.stopPropagation(); // Prevent the card click
                onOrder();
              }}
              className="bg-green-600 text-white py-2 px-4 rounded-lg hover:bg-green-700 transition-colors flex items-center justify-center space-x-2 font-medium"
            >
              <ShoppingCart className="h-4 w-4" />
              <span>Order Now</span>
            </button>
          )}
        </div>
      </div>
    </div>
  );
}


