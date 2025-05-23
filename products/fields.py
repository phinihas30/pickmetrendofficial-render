from django.db import models
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
import requests
from urllib.parse import urlparse
import os
import uuid
import re

class URLOrFileField(models.ImageField):
    """
    A custom field that can handle both file uploads and URLs.
    If a URL is provided, it will download the file and save it.
    """

    def __init__(self, *args, **kwargs):
        self.url_field = kwargs.pop('url_field', None)
        super().__init__(*args, **kwargs)

    def pre_save(self, model_instance, add):
        """
        Handle URL conversion before saving
        """
        file = getattr(model_instance, self.attname)

        # If file is None, just return None
        if file is None:
            return None

        # Check if the file is a string (URL)
        if isinstance(file, str):
            # Only process if it's a URL
            if file.startswith(('http://', 'https://')):
                url = file

                # Store the URL in the image_url field if it exists
                if hasattr(model_instance, 'image_url'):
                    setattr(model_instance, 'image_url', url)

                # For Printify images, we'll just store the URL and not try to download
                # This avoids issues with image downloads failing
                if 'printify' in url.lower() or 'print-provider' in url.lower():
                    print(f"Printify image detected, storing URL only: {url}")
                    setattr(model_instance, self.attname, None)
                    return None

                # Download the file from the URL
                try:
                    response = requests.get(url, stream=True, timeout=10)
                    if response.status_code == 200:
                        # Get the filename from the URL or generate a random one
                        parsed_url = urlparse(url)
                        filename = os.path.basename(parsed_url.path)
                        if not filename or '.' not in filename:
                            # Generate a random filename with extension based on content type
                            ext = self._get_extension_from_content_type(response.headers.get('content-type', ''))
                            filename = f"{uuid.uuid4()}{ext}"

                        # Create a ContentFile from the response content
                        content_file = ContentFile(response.content, name=filename)

                        # Set the file field to the downloaded file
                        setattr(model_instance, self.attname, content_file)

                        # Return the file name for the database
                        return self.generate_filename(model_instance, filename)
                    else:
                        # If download fails, set to None to avoid file path errors
                        print(f"Failed to download image from URL (status {response.status_code}): {url}")
                        setattr(model_instance, self.attname, None)
                        return None
                except Exception as e:
                    print(f"Error downloading file from URL: {str(e)}")
                    # If download fails, set to None to avoid file path errors
                    setattr(model_instance, self.attname, None)
                    return None
            else:
                # Not a URL, might be a file path - let the parent handle it
                pass
        elif hasattr(file, 'name') and file.name:
            # Check if the file name contains a URL (this can happen in admin forms)
            if 'http://' in file.name or 'https://' in file.name:
                # Extract the URL
                url_match = re.search(r'(https?://[^\s]+)', file.name)
                if url_match:
                    url = url_match.group(1)

                    # Store the URL in the image_url field if it exists
                    if hasattr(model_instance, 'image_url'):
                        setattr(model_instance, 'image_url', url)

                    # Download the file from the URL
                    try:
                        response = requests.get(url, stream=True)
                        if response.status_code == 200:
                            # Get the filename from the URL or generate a random one
                            parsed_url = urlparse(url)
                            filename = os.path.basename(parsed_url.path)
                            if not filename or '.' not in filename:
                                # Generate a random filename with extension based on content type
                                ext = self._get_extension_from_content_type(response.headers.get('content-type', ''))
                                filename = f"{uuid.uuid4()}{ext}"

                            # Create a ContentFile from the response content
                            content_file = ContentFile(response.content, name=filename)

                            # Set the file field to the downloaded file
                            setattr(model_instance, self.attname, content_file)

                            # Return the file name for the database
                            return self.generate_filename(model_instance, filename)
                        else:
                            # If download fails, set to None to avoid file path errors
                            setattr(model_instance, self.attname, None)
                            return None
                    except Exception as e:
                        print(f"Error downloading file from URL: {str(e)}")
                        # If download fails, set to None to avoid file path errors
                        setattr(model_instance, self.attname, None)
                        return None

        # Call the parent's pre_save method for normal file handling
        return super().pre_save(model_instance, add)

    def _get_extension_from_content_type(self, content_type):
        """
        Get file extension from content type
        """
        content_type = content_type.lower()
        if 'jpeg' in content_type or 'jpg' in content_type:
            return '.jpg'
        elif 'png' in content_type:
            return '.png'
        elif 'gif' in content_type:
            return '.gif'
        elif 'webp' in content_type:
            return '.webp'
        elif 'svg' in content_type:
            return '.svg'
        else:
            return '.jpg'  # Default to jpg
