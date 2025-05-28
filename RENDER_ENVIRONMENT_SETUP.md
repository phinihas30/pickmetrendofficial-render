# Render Environment Variables Setup

## 🔑 LIVE RAZORPAY API KEYS CONFIGURATION

### **Backend Environment Variables (Django)**

Set these environment variables in your **Render Backend Service**:

```bash
# Razorpay Live API Keys
RAZORPAY_KEY_ID=rzp_live_1IrGH0WEYdtFdh
RAZORPAY_KEY_SECRET=y0CXtCz5Cdfet2PcH3tXetia

# Optional: Webhook secret for payment verification
RAZORPAY_WEBHOOK_SECRET=your_webhook_secret_here
```

### **Frontend Environment Variables (React)**

Set these environment variables in your **Render Frontend Service**:

```bash
# Razorpay Live Key ID (public key - safe to expose)
REACT_APP_RAZORPAY_KEY_ID=rzp_live_1IrGH0WEYdtFdh

# Backend API URL
REACT_APP_API_URL=https://pickmetrendofficial-render.onrender.com

# Environment
REACT_APP_ENVIRONMENT=production
```

## 📋 COMPLETE RENDER ENVIRONMENT VARIABLES

### **Backend Service Environment Variables**

```bash
# Database (Auto-configured by Render)
DATABASE_URL=postgresql://...

# Django Settings
SECRET_KEY=your_django_secret_key_here
DEBUG=false
ALLOWED_HOSTS=pickmetrendofficial-render.onrender.com,www.pickmetrend.com

# Razorpay Live Keys
RAZORPAY_KEY_ID=rzp_live_1IrGH0WEYdtFdh
RAZORPAY_KEY_SECRET=y0CXtCz5Cdfet2PcH3tXetia
RAZORPAY_WEBHOOK_SECRET=your_webhook_secret_here

# Printify API (Already configured)
PRINTIFY_API_TOKEN=eyJ0eXAiOiJKV1QiLCJhbGciOiJSUzI1NiJ9...
PRINTIFY_SHOP_ID=22150635

# Email Settings (Optional)
SENDGRID_API_KEY=your_sendgrid_api_key_here

# Redis (for Celery - Optional)
REDIS_URL=redis://localhost:6379/0

# Site URL
SITE_URL=https://www.pickmetrend.com
```

### **Frontend Service Environment Variables**

```bash
# API Configuration
REACT_APP_API_URL=https://pickmetrendofficial-render.onrender.com

# Razorpay Configuration
REACT_APP_RAZORPAY_KEY_ID=rzp_live_1IrGH0WEYdtFdh

# Environment
REACT_APP_ENVIRONMENT=production
NODE_ENV=production
```

## 🚀 DEPLOYMENT STEPS

### **Step 1: Update Backend on Render**

1. Go to your Render Dashboard
2. Select your **Backend Service**
3. Go to **Environment** tab
4. Add/Update these variables:
   ```
   RAZORPAY_KEY_ID=rzp_live_1IrGH0WEYdtFdh
   RAZORPAY_KEY_SECRET=y0CXtCz5Cdfet2PcH3tXetia
   ```
5. Click **Save Changes**
6. Service will automatically redeploy

### **Step 2: Update Frontend on Render**

1. Go to your Render Dashboard
2. Select your **Frontend Service**
3. Go to **Environment** tab
4. Add/Update these variables:
   ```
   REACT_APP_RAZORPAY_KEY_ID=rzp_live_1IrGH0WEYdtFdh
   REACT_APP_API_URL=https://pickmetrendofficial-render.onrender.com
   ```
5. Click **Save Changes**
6. Service will automatically redeploy

### **Step 3: Push Code Changes**

```bash
# Commit the updated configuration
git add .
git commit -m "🔑 Update to Razorpay Live API Keys for production"
git push origin master
```

## ✅ VERIFICATION

### **Test Backend Configuration**

1. Visit: `https://pickmetrendofficial-render.onrender.com/admin/`
2. Check server logs for: `Using Razorpay Key ID: rzp_live_1IrGH0WEYdtFdh`

### **Test Frontend Configuration**

1. Visit your frontend URL
2. Open browser console
3. Check for Razorpay key in network requests
4. Test a payment flow

### **Test Payment Flow**

1. Add a product to cart
2. Proceed to checkout
3. Verify Razorpay payment gateway loads with live keys
4. Test with a small amount (₹1) to verify integration

## 🔒 SECURITY NOTES

### **✅ What's Safe**
- `RAZORPAY_KEY_ID` (public key) - Safe to expose in frontend
- Frontend environment variables are public

### **❌ What's Secret**
- `RAZORPAY_KEY_SECRET` - NEVER expose in frontend
- Keep secret keys only in backend environment variables

### **🛡️ Best Practices**
- Never commit live keys to version control
- Use environment variables for all sensitive data
- Regularly rotate API keys
- Monitor payment transactions

## 🚨 IMPORTANT REMINDERS

1. **Live Keys Active**: You're now using live Razorpay keys
2. **Real Payments**: All payments will be real transactions
3. **Test First**: Test with small amounts initially
4. **Monitor**: Watch for any payment issues
5. **Backup**: Keep test keys for development

## 📞 SUPPORT

If you encounter issues:

1. **Check Logs**: Review Render service logs
2. **Verify Keys**: Ensure environment variables are set correctly
3. **Test API**: Use health check endpoints
4. **Razorpay Dashboard**: Monitor transactions in Razorpay dashboard

---

**Your Razorpay integration is now configured for live payments! 🎉**
