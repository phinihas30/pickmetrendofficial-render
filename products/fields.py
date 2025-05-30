from django.db import models

class URLOrFileField(models.ImageField):
    """
    A simplified field that can handle both file uploads and URLs.
    URLs are stored in the image_url field, files are handled normally.
    No downloading to avoid admin crashes.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def pre_save(self, model_instance, add):
        """
        Handle URL conversion before saving - simplified to avoid admin crashes
        """
        file = getattr(model_instance, self.attname)

        # If file is None, just return None
        if file is None:
            return None

        # If it's a string (URL), just store it in image_url and return None for the file field
        if isinstance(file, str) and file.startswith(('http://', 'https://')):
            # Store the URL in the image_url field if it exists
            if hasattr(model_instance, 'image_url'):
                setattr(model_instance, 'image_url', file)
            # Clear the image field to avoid trying to save a URL as a file
            setattr(model_instance, self.attname, None)
            return None

        # For regular files, just return them
        return super().pre_save(model_instance, add)
