web: uwsgi --http :8000 --master --enable-threads --module dropshipping_backend.wsgi
worker: celery -A dropshipping_backend worker -l info
beat: celery -A dropshipping_backend beat -l info --scheduler django_celery_beat.schedulers:DatabaseScheduler
