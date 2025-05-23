# Vercel Deployment Guide for PickMeTrend

This guide explains how to deploy your Django application to Vercel.

## Prerequisites

1. A Vercel account (sign up at https://vercel.com)
2. Vercel CLI installed (optional, but recommended)
3. Git repository with your code

## Files Added/Modified for Vercel Deployment

1. **vercel.json**: Configuration file for Vercel
2. **build_files.sh**: Script to build static files
3. **runtime.txt**: Specifies Python version
4. **requirements.txt**: Updated with all dependencies
5. **wsgi.py**: Modified to work with Vercel
6. **settings.py**: Updated for production environment

## Deployment Steps

### Option 1: Deploy via Vercel Dashboard

1. Log in to your Vercel account
2. Click "New Project"
3. Import your Git repository
4. Configure the project:
   - Framework Preset: Other
   - Root Directory: dropshipping_backend
   - Build Command: Leave empty (defined in vercel.json)
   - Output Directory: Leave empty (defined in vercel.json)
5. Add environment variables:
   - SENDGRID_API_KEY: YOUR_SENDGRID_API_KEY
   - DJANGO_SETTINGS_MODULE: dropshipping_backend.settings
6. Click "Deploy"

### Option 2: Deploy via Vercel CLI

1. Install Vercel CLI:
   ```bash
   npm install -g vercel
   ```

2. Log in to Vercel:
   ```bash
   vercel login
   ```

3. Navigate to your project directory:
   ```bash
   cd dropshipping_backend
   ```

4. Deploy:
   ```bash
   vercel
   ```

5. Follow the prompts and configure as needed

## Important Notes

### Database Limitations

Vercel has a read-only filesystem, which means:

1. SQLite database will be read-only in production
2. Any database changes made in production will not persist
3. For a real production environment, you should use a proper database service like:
   - PostgreSQL on a separate server
   - Managed database service (e.g., Supabase, Neon, etc.)

### Celery and Background Tasks

Vercel doesn't support long-running processes like Celery workers. For production:

1. Use a separate service for Celery workers
2. Consider using serverless functions for background tasks
3. Or use a service like Heroku that supports background workers

### Static and Media Files

1. Static files will be served by Vercel
2. Media files should be stored in a cloud storage service like:
   - AWS S3
   - Cloudinary
   - Google Cloud Storage

## Post-Deployment Steps

After successful deployment:

1. Update the SITE_URL in settings.py to your Vercel domain
2. Test all functionality, especially:
   - API endpoints
   - Authentication
   - Email sending
   - Static file serving

## Troubleshooting

If you encounter issues:

1. Check Vercel deployment logs
2. Verify environment variables are set correctly
3. Make sure all dependencies are in requirements.txt
4. Check for any path issues in vercel.json

## Alternative Deployment Options

If Vercel's limitations are too restrictive, consider:

1. **Heroku**: Better support for Django and background tasks
2. **DigitalOcean App Platform**: Good balance of simplicity and flexibility
3. **AWS Elastic Beanstalk**: More control but more complex
4. **Traditional VPS**: Full control but requires more setup

## Support

If you need help with deployment:

1. Vercel Documentation: https://vercel.com/docs
2. Django on Vercel Guide: https://vercel.com/guides/deploying-django-to-vercel
