from django.contrib import admin
from .models import GameType, Battle, GameMove, PlayerStats, SpinWheelReward, SpinWheelHistory, ScratchCard, SpinWheelSettings


@admin.register(GameType)
class GameTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'display_name', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'display_name']
    readonly_fields = ['created_at']


@admin.register(Battle)
class BattleAdmin(admin.ModelAdmin):
    list_display = ['id', 'game_type', 'player1', 'player2', 'is_ai_battle', 'status', 'result', 'created_at']
    list_filter = ['status', 'result', 'is_ai_battle', 'game_type', 'created_at']
    search_fields = ['player1__username', 'player2__username']
    readonly_fields = ['id', 'created_at', 'started_at', 'completed_at', 'duration']
    
    fieldsets = (
        ('Battle Information', {
            'fields': ('id', 'game_type', 'player1', 'player2', 'is_ai_battle')
        }),
        ('Status', {
            'fields': ('status', 'result')
        }),
        ('Game Data', {
            'fields': ('game_state', 'moves_history'),
            'classes': ('collapse',)
        }),
        ('Rewards', {
            'fields': ('tokens_awarded', 'winner_tokens', 'loser_tokens')
        }),
        ('Timing', {
            'fields': ('created_at', 'started_at', 'completed_at', 'duration')
        }),
    )


@admin.register(GameMove)
class GameMoveAdmin(admin.ModelAdmin):
    list_display = ['battle', 'player', 'move_number', 'timestamp']
    list_filter = ['timestamp', 'battle__game_type']
    search_fields = ['battle__id', 'player__username']
    readonly_fields = ['id', 'timestamp']


@admin.register(PlayerStats)
class PlayerStatsAdmin(admin.ModelAdmin):
    list_display = ['user', 'total_battles', 'battles_won', 'win_rate', 'total_tokens_earned', 'current_win_streak']
    list_filter = ['created_at', 'updated_at']
    search_fields = ['user__username', 'user__email']
    readonly_fields = ['created_at', 'updated_at', 'win_rate']
    
    fieldsets = (
        ('Player', {
            'fields': ('user',)
        }),
        ('Battle Statistics', {
            'fields': ('total_battles', 'battles_won', 'battles_lost', 'battles_drawn', 'win_rate')
        }),
        ('Tokens & Streaks', {
            'fields': ('total_tokens_earned', 'current_win_streak', 'best_win_streak')
        }),
        ('Time', {
            'fields': ('total_play_time', 'created_at', 'updated_at')
        }),
    )


# Spin Wheel Admin
@admin.register(SpinWheelReward)
class SpinWheelRewardAdmin(admin.ModelAdmin):
    list_display = ['name', 'reward_type', 'value', 'probability', 'is_active', 'created_at']
    list_filter = ['reward_type', 'is_active', 'created_at']
    search_fields = ['name']
    readonly_fields = ['id', 'created_at']

<<<<<<< HEAD
=======
    fieldsets = (
        ('Reward Information', {
            'fields': ('name', 'reward_type', 'value', 'probability', 'is_active')
        }),
        ('Configuration', {
            'fields': ('extra_data',),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('id', 'created_at')
        }),
    )

>>>>>>> 7aa4f7250f95f69447972ff6270d93ab74c0f6c5

@admin.register(SpinWheelHistory)
class SpinWheelHistoryAdmin(admin.ModelAdmin):
    list_display = ['user', 'reward', 'spin_timestamp', 'reward_claimed', 'scratch_card_revealed']
    list_filter = ['reward_claimed', 'scratch_card_revealed', 'spin_timestamp', 'reward__reward_type']
    search_fields = ['user__username', 'reward__name']
    readonly_fields = ['id', 'spin_timestamp', 'reward_claimed_at']

<<<<<<< HEAD
=======
    fieldsets = (
        ('Spin Information', {
            'fields': ('user', 'reward', 'spin_timestamp')
        }),
        ('Status', {
            'fields': ('reward_claimed', 'reward_claimed_at', 'scratch_card_revealed')
        }),
        ('Tracking', {
            'fields': ('ip_address', 'user_agent'),
            'classes': ('collapse',)
        }),
        ('Scratch Card Data', {
            'fields': ('scratch_card_data',),
            'classes': ('collapse',)
        }),
    )

>>>>>>> 7aa4f7250f95f69447972ff6270d93ab74c0f6c5

@admin.register(ScratchCard)
class ScratchCardAdmin(admin.ModelAdmin):
    list_display = ['spin_history', 'card_type', 'revealed', 'revealed_at', 'created_at']
    list_filter = ['card_type', 'revealed', 'created_at']
    search_fields = ['spin_history__user__username']
    readonly_fields = ['id', 'created_at', 'revealed_at']

<<<<<<< HEAD
=======
    fieldsets = (
        ('Card Information', {
            'fields': ('spin_history', 'card_type', 'card_design')
        }),
        ('Reward', {
            'fields': ('hidden_reward', 'revealed', 'revealed_at')
        }),
        ('Configuration', {
            'fields': ('scratch_areas',),
            'classes': ('collapse',)
        }),
    )

>>>>>>> 7aa4f7250f95f69447972ff6270d93ab74c0f6c5

@admin.register(SpinWheelSettings)
class SpinWheelSettingsAdmin(admin.ModelAdmin):
    list_display = ['cooldown_hours', 'wheel_segments', 'is_active', 'maintenance_mode', 'updated_at']
    readonly_fields = ['id', 'created_at', 'updated_at']
<<<<<<< HEAD
=======

    fieldsets = (
        ('Basic Settings', {
            'fields': ('cooldown_hours', 'wheel_segments', 'animation_duration')
        }),
        ('Reward Settings', {
            'fields': ('min_token_reward', 'max_token_reward', 'scratch_card_probability')
        }),
        ('Feature Control', {
            'fields': ('is_active', 'maintenance_mode', 'maintenance_message')
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at')
        }),
    )
>>>>>>> 7aa4f7250f95f69447972ff6270d93ab74c0f6c5
