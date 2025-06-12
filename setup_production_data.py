#!/usr/bin/env python
"""
One-time production setup script for Spin Wheel
Run this in production to create all required database records
"""
import os
import sys
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
django.setup()

from gaming.models import SpinWheelReward, SpinWheelSettings

def setup_production_data():
    """Set up all required Spin Wheel data"""
    print("🎡 Setting up Spin Wheel production data...")
    
    try:
        # Create settings if missing
        settings_count = SpinWheelSettings.objects.count()
        if settings_count == 0:
            print("Creating SpinWheelSettings...")
            settings = SpinWheelSettings.objects.create(
                cooldown_hours=24,
                wheel_segments=8,
                animation_duration=3000,
                min_token_reward=1,
                max_token_reward=50,
                scratch_card_probability=0.2,
                is_active=True,
                maintenance_mode=False,
            )
            print("✅ SpinWheelSettings created")
        else:
            print(f"✅ SpinWheelSettings already exists ({settings_count} records)")
        
        # Create rewards if missing
        rewards_count = SpinWheelReward.objects.filter(is_active=True).count()
        if rewards_count == 0:
            print("Creating SpinWheelRewards...")
            
            rewards_data = [
                {
                    'name': '5 Tokens',
                    'reward_type': 'tokens',
                    'value': 5,
                    'probability': 0.25,
                    'extra_data': {'color': '#FFD700', 'icon': '🪙'}
                },
                {
                    'name': '10 Tokens',
                    'reward_type': 'tokens',
                    'value': 10,
                    'probability': 0.20,
                    'extra_data': {'color': '#FF6B6B', 'icon': '💰'}
                },
                {
                    'name': '15 Tokens',
                    'reward_type': 'tokens',
                    'value': 15,
                    'probability': 0.15,
                    'extra_data': {'color': '#4ECDC4', 'icon': '💎'}
                },
                {
                    'name': '25 Tokens',
                    'reward_type': 'tokens',
                    'value': 25,
                    'probability': 0.10,
                    'extra_data': {'color': '#45B7D1', 'icon': '🎁'}
                },
                {
                    'name': 'Scratch Card',
                    'reward_type': 'scratch_card',
                    'value': 1,
                    'probability': 0.15,
                    'extra_data': {'color': '#96CEB4', 'icon': '🎫'}
                },
                {
                    'name': '5% Discount',
                    'reward_type': 'discount',
                    'value': 5,
                    'probability': 0.08,
                    'extra_data': {'color': '#FFEAA7', 'icon': '🏷️'}
                },
                {
                    'name': '10% Discount',
                    'reward_type': 'discount',
                    'value': 10,
                    'probability': 0.05,
                    'extra_data': {'color': '#DDA0DD', 'icon': '🎟️'}
                },
                {
                    'name': '2 Tokens',
                    'reward_type': 'tokens',
                    'value': 2,
                    'probability': 0.02,
                    'extra_data': {'color': '#F0F0F0', 'icon': '🥉'}
                }
            ]
            
            for reward_data in rewards_data:
                reward = SpinWheelReward.objects.create(
                    name=reward_data['name'],
                    reward_type=reward_data['reward_type'],
                    value=reward_data['value'],
                    probability=reward_data['probability'],
                    extra_data=reward_data['extra_data'],
                    is_active=True
                )
                print(f"  ✅ Created: {reward.name}")
            
            print(f"✅ Created {len(rewards_data)} SpinWheelRewards")
        else:
            print(f"✅ SpinWheelRewards already exist ({rewards_count} active records)")
        
        # Verify setup
        final_settings = SpinWheelSettings.objects.count()
        final_rewards = SpinWheelReward.objects.filter(is_active=True).count()
        total_probability = sum(
            r.probability for r in SpinWheelReward.objects.filter(is_active=True)
        )
        
        print("\n📊 Setup Summary:")
        print(f"  • Settings: {final_settings}")
        print(f"  • Active Rewards: {final_rewards}")
        print(f"  • Total Probability: {total_probability:.3f}")
        
        if final_settings > 0 and final_rewards > 0:
            print("\n🎉 SUCCESS! Spin Wheel is now configured!")
            print("The 'Spin wheel rewards not configured' error should be resolved.")
            return True
        else:
            print("\n❌ FAILED! Setup incomplete.")
            return False
            
    except Exception as e:
        print(f"\n❌ ERROR during setup: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = setup_production_data()
    sys.exit(0 if success else 1)
