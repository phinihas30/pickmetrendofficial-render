from django.apps import AppConfig


class CustomerCommunicationConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'customer_communication'

    def ready(self):
        """
        Connect signals when the app is ready.
        """
        import customer_communication.signals
