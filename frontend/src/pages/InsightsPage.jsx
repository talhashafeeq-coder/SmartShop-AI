import { useState, useEffect } from 'react';
import LoadingSpinner from '../components/LoadingSpinner';
import { getProducts, getSentiment, getKeywords } from '../lib/api';
import { getSentimentIcon } from '../lib/utils';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, PieChart, Pie, Cell } from 'recharts';

export default function InsightsPage() {
  const [products, setProducts] = useState([]);
  const [selectedProduct, setSelectedProduct] = useState(null);
  const [sentiment, setSentiment] = useState(null);
  const [keywords, setKeywords] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchProducts = async () => {
      try {
        const data = await getProducts(0, 200);
        // API returns an array directly, not an object with products property
        setProducts(Array.isArray(data) ? data : []);
      } catch (error) {
        console.error('Error fetching products:', error);
        setProducts([]); // Set empty array on error
      } finally {
        setLoading(false);
      }
    };

    fetchProducts();
  }, []);

  const handleProductSelect = async (productId) => {
    const product = products.find((p) => p.product_id === parseInt(productId));
    setSelectedProduct(product);
    setLoading(true);
    
    try {
      const [sentimentData, keywordsData] = await Promise.all([
        getSentiment(parseInt(productId)),
        getKeywords(parseInt(productId)),
      ]);
      setSentiment(sentimentData);
      setKeywords(keywordsData);
    } catch (error) {
      console.error('Error fetching insights:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-4">Review Insights</h1>
        <p className="text-gray-600">
          Analyze customer sentiment and extract insights from product reviews.
        </p>
      </div>

      {/* Product Selection */}
      <div className="bg-white rounded-lg shadow-md p-6 mb-8">
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Select a Product
        </label>
        <select
          onChange={(e) => handleProductSelect(e.target.value)}
          className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          defaultValue=""
        >
          <option value="" disabled>
            Choose a product...
          </option>
          {Array.isArray(products) && products.map((product) => (
            <option key={product.product_id} value={product.product_id}>
              {product.product_name} - {product.category}
            </option>
          ))}
        </select>
      </div>

      {loading && products.length === 0 ? (
        <LoadingSpinner />
      ) : loading && selectedProduct ? (
        <LoadingSpinner />
      ) : sentiment && keywords ? (
        <div className="space-y-8">
          {/* Sentiment Overview */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-2xl font-bold text-gray-900 mb-6">Sentiment Overview</h2>
            
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-6">
              <div>
                <p className="text-sm text-gray-600 mb-1">Total Reviews</p>
                <p className="text-3xl font-bold text-gray-900">{sentiment.total_reviews}</p>
              </div>
              <div>
                <p className="text-sm text-gray-600 mb-1">Average Rating</p>
                <p className="text-3xl font-bold text-gray-900">{(sentiment.avg_rating || 0).toFixed(1)}</p>
              </div>
              <div>
                <p className="text-sm text-gray-600 mb-1">Avg Sentiment</p>
                <p className="text-3xl font-bold text-gray-900">{(sentiment.avg_sentiment || 0).toFixed(2)}</p>
              </div>
              <div>
                <p className="text-sm text-gray-600 mb-1">Positive Reviews</p>
                <p className="text-3xl font-bold text-green-600">{(sentiment.positive_percentage || 0).toFixed(0)}%</p>
              </div>
            </div>

            {/* Sentiment Distribution */}
            <div className="grid grid-cols-3 gap-4 mb-6">
              <div className="text-center p-4 bg-green-50 rounded-lg">
                <p className="text-lg font-semibold text-green-700">Positive {getSentimentIcon('positive')}</p>
                <p className="text-3xl font-bold text-green-600">{sentiment.positive_count || 0}</p>
                <p className="text-sm text-green-600">{(sentiment.positive_percentage || 0).toFixed(1)}%</p>
              </div>
              <div className="text-center p-4 bg-gray-50 rounded-lg">
                <p className="text-lg font-semibold text-gray-700">Neutral {getSentimentIcon('neutral')}</p>
                <p className="text-3xl font-bold text-gray-600">{sentiment.neutral_count || 0}</p>
                <p className="text-sm text-gray-600">{(sentiment.neutral_percentage || 0).toFixed(1)}%</p>
              </div>
              <div className="text-center p-4 bg-red-50 rounded-lg">
                <p className="text-lg font-semibold text-red-700">Negative {getSentimentIcon('negative')}</p>
                <p className="text-3xl font-bold text-red-600">{sentiment.negative_count || 0}</p>
                <p className="text-sm text-red-600">{(sentiment.negative_percentage || 0).toFixed(1)}%</p>
              </div>
            </div>

            {/* Sentiment Charts */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Bar Chart */}
              <div>
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Sentiment Distribution</h3>
                <BarChart
                  width={400}
                  height={300}
                  data={[
                    { name: 'Positive', value: sentiment.positive_count || 0, fill: '#10b981' },
                    { name: 'Neutral', value: sentiment.neutral_count || 0, fill: '#6b7280' },
                    { name: 'Negative', value: sentiment.negative_count || 0, fill: '#ef4444' }
                  ]}
                >
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="name" />
                  <YAxis />
                  <Tooltip />
                  <Bar dataKey="value" />
                </BarChart>
              </div>

              {/* Pie Chart */}
              <div>
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Sentiment Breakdown</h3>
                <PieChart width={400} height={300}>
                  <Pie
                    data={[
                      { name: 'Positive', value: sentiment.positive_count || 0 },
                      { name: 'Neutral', value: sentiment.neutral_count || 0 },
                      { name: 'Negative', value: sentiment.negative_count || 0 }
                    ]}
                    cx={200}
                    cy={150}
                    labelLine={false}
                    label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                    outerRadius={100}
                    fill="#8884d8"
                    dataKey="value"
                  >
                    {[
                      { name: 'Positive', value: sentiment.positive_count || 0 },
                      { name: 'Neutral', value: sentiment.neutral_count || 0 },
                      { name: 'Negative', value: sentiment.negative_count || 0 }
                    ].map((entry, index) => {
                      const colors = ['#10b981', '#6b7280', '#ef4444'];
                      return <Cell key={`cell-${index}`} fill={colors[index]} />;
                    })}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </div>
            </div>
          </div>

          {/* Keywords */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-2xl font-bold text-gray-900 mb-6">Review Keywords</h2>
            
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div>
                <h3 className="font-semibold text-gray-900 mb-3">Overall Keywords</h3>
                <div className="flex flex-wrap gap-2">
                  {Array.isArray(keywords?.overall_keywords) && keywords.overall_keywords.map((kw, i) => (
                    <span key={i} className="bg-blue-100 text-blue-700 px-3 py-1 rounded-full text-sm">
                      {kw}
                    </span>
                  ))}
                </div>
              </div>
              
              <div>
                <h3 className="font-semibold text-gray-900 mb-3">Positive Keywords ✅</h3>
                <div className="flex flex-wrap gap-2">
                  {Array.isArray(keywords?.positive_keywords) && keywords.positive_keywords.map((kw, i) => (
                    <span key={i} className="bg-green-100 text-green-700 px-3 py-1 rounded-full text-sm">
                      {kw}
                    </span>
                  ))}
                </div>
              </div>
              
              <div>
                <h3 className="font-semibold text-gray-900 mb-3">Negative Keywords ⚠️</h3>
                <div className="flex flex-wrap gap-2">
                  {Array.isArray(keywords?.negative_keywords) && keywords.negative_keywords.map((kw, i) => (
                    <span key={i} className="bg-red-100 text-red-700 px-3 py-1 rounded-full text-sm">
                      {kw}
                    </span>
                  ))}
                </div>
              </div>
            </div>
          </div>
        </div>
      ) : null}
    </div>
  );
}


