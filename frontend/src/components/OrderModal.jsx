import { useState } from 'react';
import { X, ShoppingCart } from 'lucide-react';

export default function OrderModal({ product, user, onClose }) {
  const [orderForm, setOrderForm] = useState({
    shipping_address: '',
    payment_method: 'credit_card',
    review_text: '',
    rating: 5,
    quantity: 1
  });
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!user || !product) {
      alert('Please select a user and product first!');
      return;
    }

    setLoading(true);
    
    try {
      // Save order to local storage
      const orders = JSON.parse(localStorage.getItem('orders') || '[]');
      const newOrder = {
        order_id: orders.length + 1,
        user_id: user.user_id,
        username: user.username,
        product_id: product.product_id,
        product_name: product.product_name,
        quantity: orderForm.quantity,
        price: product.price,
        total_amount: product.price * orderForm.quantity,
        shipping_address: orderForm.shipping_address,
        payment_method: orderForm.payment_method,
        order_date: new Date().toISOString(),
        status: 'pending'
      };
      
      orders.push(newOrder);
      localStorage.setItem('orders', JSON.stringify(orders));
      
      // If review text is provided, save review to local storage
      if (orderForm.review_text.trim()) {
        const reviews = JSON.parse(localStorage.getItem('reviews') || '[]');
        const newReview = {
          review_id: reviews.length + 1,
          product_id: product.product_id,
          product_name: product.product_name,
          user_id: user.user_id,
          username: user.username,
          rating: orderForm.rating,
          review_text: orderForm.review_text,
          review_date: new Date().toISOString(),
          order_id: newOrder.order_id,
          verified_purchase: true
        };
        
        reviews.push(newReview);
        localStorage.setItem('reviews', JSON.stringify(reviews));
        
        alert('Your order has been received and your review has been added successfully! 🎉');
      } else {
        alert('Your order has been received! 🎉');
      }
      
      onClose();
    } catch (error) {
      console.error('Error saving order:', error);
      alert('Error saving order. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  if (!product) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4"
         onClick={onClose}>
      <div 
        className="bg-white rounded-lg max-w-2xl w-full max-h-[90vh] overflow-y-auto"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b border-gray-200">
          <div className="flex items-center space-x-3">
            <ShoppingCart className="h-6 w-6 text-blue-600" />
            <h2 className="text-2xl font-bold text-gray-900">Place Your Order</h2>
          </div>
          <button
            onClick={onClose}
            className="p-2 hover:bg-gray-100 rounded-full transition-colors"
          >
            <X className="h-6 w-6 text-gray-600" />
          </button>
        </div>

        {/* Product Info */}
        <div className="p-6 bg-gray-50 border-b border-gray-200">
          <h3 className="font-semibold text-gray-900 mb-2">{product.product_name}</h3>
          <div className="flex justify-between items-center">
            <p className="text-sm text-gray-600">{product.category} • {product.brand}</p>
            <p className="text-lg font-bold text-blue-600">${product.price}</p>
          </div>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="p-6 space-y-6">
          {/* Quantity */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Quantity *
            </label>
            <input
              type="number"
              min="1"
              max="99"
              required
              value={orderForm.quantity}
              onChange={(e) => setOrderForm({ ...orderForm, quantity: parseInt(e.target.value) })}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>

          {/* Shipping Address */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Shipping Address *
            </label>
            <textarea
              rows={3}
              required
              value={orderForm.shipping_address}
              onChange={(e) => setOrderForm({ ...orderForm, shipping_address: e.target.value })}
              placeholder="Enter your complete shipping address"
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>

          {/* Payment Method */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Payment Method *
            </label>
            <select
              required
              value={orderForm.payment_method}
              onChange={(e) => setOrderForm({ ...orderForm, payment_method: e.target.value })}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value="credit_card">Credit Card</option>
              <option value="debit_card">Debit Card</option>
              <option value="paypal">PayPal</option>
              <option value="cod">Cash on Delivery</option>
            </select>
          </div>

          {/* Review Section */}
          <div className="border-t border-gray-200 pt-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">
              Add Review (Optional)
            </h3>
            <p className="text-sm text-gray-600 mb-4">
              Share your reason for purchasing this product
            </p>

            {/* Rating */}
            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Rating (1-5) *
              </label>
              <input
                type="number"
                min="1"
                max="5"
                required
                value={orderForm.rating}
                onChange={(e) => setOrderForm({ ...orderForm, rating: parseInt(e.target.value) })}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
            </div>

            {/* Review Text */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Review / Reason for Purchase
              </label>
              <textarea
                rows={4}
                value={orderForm.review_text}
                onChange={(e) => setOrderForm({ ...orderForm, review_text: e.target.value })}
                placeholder="Tell us why you're buying this product (optional)..."
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
            </div>
          </div>

          {/* Total */}
          <div className="bg-blue-50 p-4 rounded-lg">
            <div className="flex justify-between items-center text-lg font-semibold">
              <span>Total Amount:</span>
              <span className="text-blue-600">
                ${(product.price * orderForm.quantity).toFixed(2)}
              </span>
            </div>
          </div>

          {/* User Info */}
          {user && (
            <div className="bg-gray-50 p-4 rounded-lg">
              <p className="text-sm text-gray-600">
                Ordering as: <span className="font-semibold text-gray-900">{user.username}</span> ({user.email})
              </p>
            </div>
          )}

          {/* Buttons */}
          <div className="flex gap-4 pt-4 border-t border-gray-200">
            <button
              type="button"
              onClick={onClose}
              className="flex-1 px-6 py-3 border border-gray-300 rounded-lg text-gray-700 font-medium hover:bg-gray-50 transition-colors"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={loading}
              className="flex-1 px-6 py-3 bg-blue-600 text-white rounded-lg font-medium hover:bg-blue-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? 'Processing...' : 'Place Order'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
