# Generated migration to add Flappy Bird game type

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('gaming', '0004_update_token_rules'),
    ]

    operations = [
        migrations.AlterField(
            model_name='gamesession',
            name='game_type',
            field=models.CharField(
                choices=[
                    ('tic_tac_toe', 'Tic Tac Toe'),
                    ('color_match', 'Color Match'),
                    ('memory_card', 'Memory Card Match'),
                    ('number_guessing', 'Number Guessing'),
                    ('rock_paper_scissors', 'Rock Paper Scissors'),
                    ('flappy_bird', 'Flappy Bird'),
                ],
                max_length=20
            ),
        ),
    ]
