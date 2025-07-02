import { api } from './api';

export interface AffiliateProduct {
  id: string;
  title: string;
  image_url: string;
  price: string;
  affiliate_link: string;
  reward_tokens: number;
  created_at: string;
}

export interface AffiliateClickResponse {
  success: boolean;
  message: string;
  tokens_rewarded: number;
  click_id: string;
}

export interface AffiliateClickRequest {
  product_id: string;
}

/**
 * Service for handling affiliate products and clicks
 */
export const affiliateService = {
  /**
   * Get all active affiliate products
   */
  getProducts: async (): Promise<AffiliateProduct[]> => {
    const response = await api.get<AffiliateProduct[]>('/api/affiliate/products/');
    return response.data;
  },

  /**
   * Log affiliate click and reward tokens
   */
  logClick: async (productId: string): Promise<AffiliateClickResponse> => {
    const response = await api.post<AffiliateClickResponse>('/api/affiliate/click/', {
      product_id: productId
    });
    return response.data;
  }
};

export default affiliateService;
