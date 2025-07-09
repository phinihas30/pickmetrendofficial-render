import React, { useState } from 'react';
import { AffiliateProduct } from '../../services/affiliateService';
import { toast } from 'react-toastify';
import affiliateService from '../../services/affiliateService';
import CompactShareButton from '../ui/CompactShareButton';

interface AffiliateProductCardProps {
  product: AffiliateProduct;
  onTokensEarned?: (tokens: number) => void;
}

const AffiliateProductCard: React.FC<AffiliateProductCardProps> = ({ 
  product, 
  onTokensEarned 
}) => {
  const [isLoading, setIsLoading] = useState(false);
  const [hasClicked, setHasClicked] = useState(false);

  const handleBuyNowClick = async () => {
    if (isLoading || hasClicked) return;

    setIsLoading(true);
    
    try {
      // Log the click and reward tokens
      const response = await affiliateService.logClick(product.id);
      
      if (response.success) {
        // Show success toast
        toast.success(response.message, {
          position: "top-right",
          autoClose: 4000,
          hideProgressBar: false,
          closeOnClick: true,
          pauseOnHover: true,
          draggable: true,
        });

        // Mark as clicked to prevent duplicate rewards
        setHasClicked(true);

        // Notify parent component about tokens earned
        if (onTokensEarned) {
          onTokensEarned(response.tokens_rewarded);
        }

        // Open affiliate link in new tab
        window.open(product.affiliate_link, '_blank', 'noopener,noreferrer');
      }
    } catch (error: any) {
      console.error('Error logging affiliate click:', error);
      
      let errorMessage = 'Failed to process your request. Please try again.';
      
      if (error.response?.data?.error) {
        errorMessage = error.response.data.error;
      } else if (error.response?.data?.non_field_errors) {
        errorMessage = error.response.data.non_field_errors[0];
      }

      toast.error(errorMessage, {
        position: "top-right",
        autoClose: 4000,
        hideProgressBar: false,
        closeOnClick: true,
        pauseOnHover: true,
        draggable: true,
      });

      // If user already earned tokens for this product, still open the link
      if (errorMessage.includes('already earned tokens')) {
        setHasClicked(true);
        window.open(product.affiliate_link, '_blank', 'noopener,noreferrer');
      }
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-md overflow-hidden hover:shadow-lg transition-shadow duration-300">
      {/* Product Image */}
      <div className="relative aspect-w-16 aspect-h-9 bg-gray-200">
        <img
          src={product.image_url}
          alt={product.title}
          className="w-full h-48 object-cover"
          onError={(e) => {
            const target = e.target as HTMLImageElement;
            target.src = 'https://via.placeholder.com/400x300?text=Product+Image';
          }}
        />

        {/* Share Button - Top Right Corner */}
        <div className="absolute top-2 right-2">
          <CompactShareButton
            productName={`Check out this amazing deal: ${product.title}`}
            productUrl={product.affiliate_link}
            productPrice={product.price}
            productImage={product.image_url}
          />
        </div>
      </div>

      {/* Product Info */}
      <div className="p-4">
        <h3 className="text-lg font-semibold text-gray-900 mb-2 line-clamp-2">
          {product.title}
        </h3>
        
        <div className="flex items-center justify-between mb-3">
          <span className="text-xl font-bold text-green-600">
            {product.price}
          </span>
          <div className="flex items-center text-sm text-orange-600 bg-orange-50 px-2 py-1 rounded-full">
            <svg className="w-4 h-4 mr-1" fill="currentColor" viewBox="0 0 20 20">
              <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
            </svg>
            +{product.reward_tokens} token{product.reward_tokens !== 1 ? 's' : ''}
          </div>
        </div>

        {/* Buy Now Button */}
        <button
          onClick={handleBuyNowClick}
          disabled={isLoading}
          className={`w-full py-2 px-4 rounded-lg font-medium transition-colors duration-200 ${
            hasClicked
              ? 'bg-green-100 text-green-700 border border-green-300'
              : isLoading
              ? 'bg-gray-400 text-white cursor-not-allowed'
              : 'bg-blue-600 hover:bg-blue-700 text-white'
          }`}
        >
          {isLoading ? (
            <div className="flex items-center justify-center">
              <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
              </svg>
              Processing...
            </div>
          ) : hasClicked ? (
            'Tokens Earned! Click to Visit Again'
          ) : (
            'Buy Now & Earn Tokens'
          )}
        </button>
      </div>
    </div>
  );
};

export default AffiliateProductCard;
