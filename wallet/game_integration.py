"""
Game integration utilities for token economy system
"""
from django.contrib.auth.models import User
from .models import Wallet


def handle_game_loss(user_id, game_id=None, description="Game loss penalty"):
    """
    Handle token deduction when user loses a game
    
    Args:
        user_id: ID of the user who lost
        game_id: Optional game ID for reference
        description: Description for the transaction
    
    Returns:
        dict: Result of the operation
    """
    try:
        user = User.objects.get(id=user_id)
        wallet = user.wallet
        
        # Check if user has tokens to deduct
        if wallet.balance <= 0:
            return {
                'success': False,
                'error': 'User has no tokens to deduct',
                'balance': 0,
                'can_play': False
            }
        
        # Deduct 1 token for game loss
        wallet.deduct_game_loss_penalty(game_id=game_id, description=description)
        
        return {
            'success': True,
            'tokens_deducted': 1,
            'remaining_balance': wallet.balance,
            'can_play': wallet.can_play_games(),
            'can_use_discounts': wallet.can_use_token_discounts()
        }
        
    except User.DoesNotExist:
        return {
            'success': False,
            'error': 'User not found'
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }


def check_game_eligibility(user_id):
    """
    Check if user can play token-based games
    
    Args:
        user_id: ID of the user
    
    Returns:
        dict: Eligibility status
    """
    try:
        user = User.objects.get(id=user_id)
        wallet = user.wallet
        
        return {
            'can_play': wallet.can_play_games(),
            'balance': wallet.balance,
            'message': 'You can play games' if wallet.balance > 0 else 'You need tokens to play games'
        }
        
    except User.DoesNotExist:
        return {
            'can_play': False,
            'balance': 0,
            'message': 'User not found'
        }
    except Exception as e:
        return {
            'can_play': False,
            'balance': 0,
            'message': str(e)
        }


def get_user_token_status(user_id):
    """
    Get comprehensive token status for user
    
    Args:
        user_id: ID of the user
    
    Returns:
        dict: Complete token status
    """
    try:
        user = User.objects.get(id=user_id)
        wallet = user.wallet
        
        # Check for pending token requests
        from .models import TokenRequest
        pending_requests = TokenRequest.objects.filter(
            user=user, 
            status='pending'
        ).count()
        
        return {
            'balance': wallet.balance,
            'total_earned': wallet.total_earned,
            'total_spent': wallet.total_spent,
            'can_play_games': wallet.can_play_games(),
            'can_use_token_discounts': wallet.can_use_token_discounts(),
            'is_zero_balance': wallet.balance == 0,
            'pending_refill_requests': pending_requests,
            'balance_in_inr': float(wallet.balance_in_inr)
        }
        
    except User.DoesNotExist:
        return {
            'balance': 0,
            'error': 'User not found'
        }
    except Exception as e:
        return {
            'balance': 0,
            'error': str(e)
        }


# Utility functions for gaming system integration
class TokenEconomyMixin:
    """
    Mixin class for gaming views to integrate token economy
    """
    
    def check_user_can_play(self, user):
        """Check if user can play token-based games"""
        if not hasattr(user, 'wallet'):
            return False, "User wallet not found"
        
        if not user.wallet.can_play_games():
            return False, "You need tokens to play games. Request a refill if your balance is 0."
        
        return True, "User can play games"
    
    def handle_game_result(self, user, game_result, game_id=None):
        """
        Handle game result and token transactions
        
        Args:
            user: User object
            game_result: 'win', 'loss', 'draw'
            game_id: Optional game ID
        
        Returns:
            dict: Transaction result
        """
        wallet = user.wallet
        
        if game_result == 'loss':
            return handle_game_loss(user.id, game_id)
        elif game_result == 'win':
            # Add tokens for win: +5 tokens (new standardized rule)
            wallet.add_tokens(
                amount=5,
                transaction_type='game_win',
                description=f"Game win reward"
            )
            return {
                'success': True,
                'tokens_earned': 5,
                'new_balance': wallet.balance
            }
        elif game_result == 'draw':
            # Add tokens for draw: +2 tokens (new standardized rule)
            wallet.add_tokens(
                amount=2,
                transaction_type='game_draw',
                description=f"Game draw reward"
            )
            return {
                'success': True,
                'tokens_earned': 2,
                'new_balance': wallet.balance
            }
        elif game_result == 'participate':
            # Add tokens for participation: +2 tokens (new standardized rule)
            wallet.add_tokens(
                amount=2,
                transaction_type='game_participation',
                description=f"Game participation reward"
            )
            return {
                'success': True,
                'tokens_earned': 2,
                'new_balance': wallet.balance
            }
        
        return {
            'success': False,
            'error': 'Invalid game result'
        }


# API endpoint helpers
def validate_checkout_token_usage(user, tokens_to_use):
    """
    Validate if user can use tokens during checkout
    
    Args:
        user: User object
        tokens_to_use: Number of tokens user wants to use
    
    Returns:
        tuple: (is_valid, error_message)
    """
    if not hasattr(user, 'wallet'):
        return False, "User wallet not found"
    
    wallet = user.wallet
    
    if not wallet.can_use_token_discounts():
        return False, "You cannot use token discounts with zero balance"
    
    if tokens_to_use > wallet.balance:
        return False, f"Insufficient tokens. You have {wallet.balance} tokens."
    
    return True, "Token usage is valid"
