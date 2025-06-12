# 🎮 PickMeTrend Gaming System - Complete Setup Guide

## 📋 Overview

This guide covers the complete setup of the 1v1 battle gaming system with token rewards for PickMeTrend. The system includes:

- **Real-time 1v1 battles** (Rock Paper Scissors, Number Guessing)
- **AI opponents** with adjustable difficulty
- **Token reward system** with wallet management
- **Checkout integration** for token redemption
- **WebSocket-based real-time gameplay**

## 🏗️ Architecture Overview

### Backend (Django)
```
📁 backend/
├── 📁 gaming/          # Game logic, battles, AI
├── 📁 wallet/          # Token management, transactions
├── 📁 WebSocket/       # Real-time communication
└── 📁 Integration/     # Checkout & payment integration
```

### Frontend (React)
```
📁 frontend/src/
├── 📁 components/gaming/    # Game UI components
├── 📁 components/wallet/    # Wallet UI components
├── 📁 hooks/               # WebSocket & wallet hooks
└── 📁 pages/               # Gaming & wallet pages
```

## 🚀 Installation Steps

### 1. Backend Setup

#### Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

#### New Dependencies Added:
- `channels==4.0.0` - WebSocket support
- `channels-redis==4.1.0` - Redis channel layer
- `redis==4.5.5` - Redis client

#### Database Migration
```bash
python manage.py makemigrations gaming wallet
python manage.py migrate
```

#### Setup Initial Game Types
```bash
python manage.py setup_games
```

#### Redis Setup (Required for WebSockets)
**Local Development:**
```bash
# Install Redis
# Windows: Download from https://redis.io/download
# macOS: brew install redis
# Ubuntu: sudo apt-get install redis-server

# Start Redis
redis-server
```

**Production (Render.com):**
Add Redis add-on in Render dashboard or use external Redis service.

### 2. Environment Variables

Add to your `.env` file:
```env
# Gaming Configuration
GAMING_BATTLE_TIMEOUT_SECONDS=300
GAMING_MATCHMAKING_TIMEOUT_SECONDS=60
GAMING_TOKEN_REWARD_WIN=100
GAMING_TOKEN_REWARD_DRAW=50
GAMING_TOKEN_REWARD_PARTICIPATION=10
GAMING_AI_BOT_DIFFICULTY=medium

# Wallet Configuration
WALLET_TOKEN_TO_INR_RATE=0.1
WALLET_MIN_REDEMPTION_TOKENS=100
WALLET_MAX_REDEMPTION_PERCENTAGE=50

# Redis Configuration
REDIS_URL=redis://localhost:6379/1
```

### 3. Frontend Setup

#### Install Dependencies
```bash
cd frontend
npm install
```

#### Environment Variables
Add to `.env`:
```env
REACT_APP_WS_URL=ws://localhost:8000
# For production: wss://your-domain.com
```

## 🎮 Game Types Included

### 1. Rock Paper Scissors
- **Rules:** Best of 3 rounds
- **Choices:** Rock, Paper, Scissors
- **Winning:** Rock beats Scissors, Paper beats Rock, Scissors beats Paper

### 2. Number Guessing Battle
- **Rules:** 5 rounds, guess number 1-100
- **Scoring:** Closest guess wins the round
- **Strategy:** AI adapts based on difficulty level

## 🪙 Token Economy

### Earning Tokens
- **Win a game:** 100 tokens
- **Draw a game:** 50 tokens
- **Participate:** 10 tokens
- **Future:** Referrals, spin wheel, special events

### Using Tokens
- **Rate:** 1 token = ₹0.10
- **Minimum redemption:** 100 tokens
- **Maximum usage:** 50% of order value
- **Integration:** Seamless checkout process

## 🔄 User Flow

### 1. Gaming Flow
```
Login → Game Lobby → Choose Game Type → Find Opponent/AI → 
Battle Arena → Real-time Gameplay → Results → Token Rewards → 
Wallet Update
```

### 2. Shopping Flow
```
Browse Products → Add to Cart → Checkout → 
Token Redemption (Optional) → Payment → Order Confirmation
```

## 🛠️ Technical Implementation

### WebSocket Endpoints
- `/ws/battle/{battle_id}/` - Real-time battle communication
- `/ws/matchmaking/` - Player matchmaking

### API Endpoints
```
Gaming:
- GET /api/gaming/game-types/ - List available games
- POST /api/gaming/create-battle/ - Create new battle
- GET /api/gaming/battles/ - User's battle history
- GET /api/gaming/stats/ - Player statistics

Wallet:
- GET /api/wallet/ - Wallet details
- GET /api/wallet/transactions/ - Transaction history
- POST /api/wallet/calculate-redemption/ - Calculate token redemption
- POST /api/wallet/redeem/ - Redeem tokens
```

### Database Models

#### Gaming Models
- `GameType` - Available game types
- `Battle` - 1v1 battle instances
- `GameMove` - Individual moves in battles
- `PlayerStats` - Player gaming statistics

#### Wallet Models
- `Wallet` - User token wallet
- `WalletTransaction` - Transaction history

## 🎯 AI Bot Features

### Difficulty Levels
- **Easy:** Random moves
- **Medium:** Basic pattern recognition
- **Hard:** Advanced strategy and adaptation

### AI Strategies
- **Rock Paper Scissors:** Pattern analysis, counter-strategies
- **Number Guessing:** Statistical analysis, player behavior prediction

## 🔧 Configuration Options

### Gaming Settings (settings.py)
```python
GAMING_SETTINGS = {
    'BATTLE_TIMEOUT_SECONDS': 300,
    'MATCHMAKING_TIMEOUT_SECONDS': 60,
    'TOKEN_REWARD_WIN': 100,
    'TOKEN_REWARD_DRAW': 50,
    'TOKEN_REWARD_PARTICIPATION': 10,
    'AI_BOT_DIFFICULTY': 'medium',
}
```

### Wallet Settings
```python
WALLET_SETTINGS = {
    'TOKEN_TO_INR_RATE': 0.1,
    'MIN_REDEMPTION_TOKENS': 100,
    'MAX_REDEMPTION_PERCENTAGE': 50,
}
```

## 🚀 Deployment

### Render.com Deployment
1. **Add Redis Service:** Add Redis add-on in Render dashboard
2. **Environment Variables:** Set all required environment variables
3. **WebSocket Support:** Ensure WebSocket connections are allowed
4. **Static Files:** Configure for WebSocket and static file serving

### Environment Variables for Production
```env
REDIS_URL=redis://your-redis-url
REACT_APP_WS_URL=wss://your-domain.com
DJANGO_SETTINGS_MODULE=dropshipping_backend.settings
```

## 🧪 Testing

### Backend Testing
```bash
# Test game logic
python manage.py test gaming

# Test wallet functionality
python manage.py test wallet

# Test WebSocket connections
python manage.py test gaming.tests.test_consumers
```

### Frontend Testing
```bash
# Test components
npm test

# Test WebSocket connections
npm run test:websocket
```

## 📱 Mobile Responsiveness

All gaming components are designed to be mobile-friendly:
- Touch-optimized game controls
- Responsive battle arena
- Mobile-friendly wallet interface
- Optimized WebSocket performance

## 🔒 Security Features

- **Authentication:** JWT-based authentication for all gaming features
- **WebSocket Security:** Token-based WebSocket authentication
- **Input Validation:** Server-side validation for all game moves
- **Rate Limiting:** Protection against spam and abuse
- **Transaction Security:** Secure token redemption process

## 📊 Analytics & Monitoring

### Metrics to Track
- Daily active players
- Games played per user
- Token earning/spending patterns
- Popular game types
- AI vs Human battle ratios

### Admin Features
- Game type management
- Player statistics
- Token transaction monitoring
- Battle history analysis

## 🎨 UI/UX Features

### Gaming Interface
- Real-time move visualization
- Battle progress indicators
- Animated game results
- Sound effects (optional)

### Wallet Interface
- Token balance display
- Transaction history
- Redemption calculator
- Earning opportunities

## 🔮 Future Enhancements

### Planned Features
1. **Tournament System** - Multi-player tournaments
2. **Leaderboards** - Global and weekly rankings
3. **Achievement System** - Badges and milestones
4. **Spin the Wheel** - Additional token earning method
5. **Referral Program** - Invite friends for bonuses
6. **Seasonal Events** - Special game modes and rewards
7. **NFT Integration** - Collectible game items
8. **Social Features** - Friend lists and challenges

### Technical Improvements
1. **Game Replay System** - Watch past battles
2. **Advanced AI** - Machine learning opponents
3. **Mobile App** - Native mobile application
4. **Voice Chat** - Real-time communication
5. **Streaming Integration** - Live battle streaming

## 📞 Support & Maintenance

### Monitoring
- WebSocket connection health
- Redis performance
- Token transaction accuracy
- Game balance and fairness

### Troubleshooting
- WebSocket connection issues
- Token redemption problems
- Game synchronization errors
- Performance optimization

---

## 🎉 Congratulations!

You now have a complete 1v1 battle gaming system with token rewards integrated into your PickMeTrend e-commerce platform. This system will help increase user engagement, build loyalty, and encourage repeat purchases through gamification.

**Key Benefits:**
- ✅ Increased user engagement through gaming
- ✅ Customer loyalty through token rewards
- ✅ Reduced cart abandonment with token discounts
- ✅ Viral growth potential through competitive gaming
- ✅ Additional revenue streams through gaming features

Start with the basic games and gradually add more features based on user feedback and engagement metrics!
