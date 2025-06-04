#!/usr/bin/env python
"""
Script to list all available URLs in the Django project.
"""
import os
import sys
import django

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
django.setup()

from django.urls import get_resolver
from django.conf import settings

def list_urls():
    """List all available URLs in the Django project"""
    resolver = get_resolver()
    
    # Get all URL patterns
    url_patterns = extract_views_from_urlpatterns(resolver.url_patterns)
    
    # Sort URL patterns by URL
    url_patterns.sort(key=lambda x: x['url'])
    
    # Print URL patterns
    print(f"Found {len(url_patterns)} URL patterns:")
    for pattern in url_patterns:
        print(f"URL: {pattern['url']}")
        print(f"  View: {pattern['view']}")
        print(f"  Name: {pattern.get('name', 'N/A')}")
        print()

def extract_views_from_urlpatterns(urlpatterns, base='', namespace=None):
    """
    Extract views from URL patterns
    """
    views = []
    for pattern in urlpatterns:
        if hasattr(pattern, 'url_patterns'):
            # This is an include
            views.extend(extract_views_from_urlpatterns(
                pattern.url_patterns,
                base + pattern.pattern.regex.pattern,
                pattern.namespace
            ))
        else:
            # This is a URL pattern
            name = pattern.name
            if namespace and name:
                name = f'{namespace}:{name}'
            
            views.append({
                'url': base + str(pattern.pattern),
                'view': get_view_name(pattern.callback),
                'name': name,
            })
    
    return views

def get_view_name(view_func):
    """
    Get the name of a view function
    """
    if hasattr(view_func, 'view_class'):
        return f"{view_func.view_class.__module__}.{view_func.view_class.__name__}"
    else:
        return f"{view_func.__module__}.{view_func.__name__}"

if __name__ == "__main__":
    list_urls()
