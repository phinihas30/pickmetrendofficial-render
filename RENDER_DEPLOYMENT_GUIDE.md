# Render Deployment Guide for PickMeTrend

This guide explains how to deploy your Django e-commerce application to Render.

## Why Render?

Render is an excellent choice for your PickMeTrend application because it provides:

1. **Persistent PostgreSQL Database**: Unlike Vercel, Render offers a fully managed PostgreSQL database
2. **Background Workers**: Support for Celery workers and scheduled tasks
3. **Redis Service**: Built-in Redis for message brokering
4. **Static File Serving**: Efficient static file serving with whitenoise
5. **Easy Scaling**: Simple scaling options as your business grows

## Prerequisites

1. A Render account (sign up at https://render.com)
2. Your code pushed to a Git repository (GitHub, GitLab, or Bitbucket)

## Files Added/Modified for Render Deployment

1. **render.yaml**: Blueprint for your Render services
2. **Procfile**: Defines process types for your application
3. **requirements.txt**: Updated with all necessary dependencies
4. **settings.py**: Modified for production environment

## Deployment Steps

### Option 1: Deploy via Blueprint (Recommended)

1. Log in to your Render account
2. Click "New" and select "Blueprint"
3. Connect your Git repository
4. Render will automatically detect the `render.yaml` file and create all services
5. Review the configuration and click "Apply"
6. Render will create and deploy all services defined in your blueprint

### Option 2: Manual Deployment

If you prefer to set up services manually:

#### Step 1: Create a PostgreSQL Database

1. In your Render dashboard, click "New" and select "PostgreSQL"
2. Name: pickmetrend-db
3. Database: pickmetrend
4. User: pickmetrend
5. Select a region close to your users
6. Choose a plan (Free tier available)
7. Click "Create Database"
8. Note the Internal Database URL

#### Step 2: Create a Redis Service

1. Click "New" and select "Redis"
2. Name: pickmetrend-redis
3. Choose a plan (Free tier available)
4. Click "Create Redis"
5. Note the Internal Redis URL

#### Step 3: Create the Web Service

1. Click "New" and select "Web Service"
2. Connect your Git repository
3. Name: pickmetrend-web
4. Root Directory: dropshipping_backend
5. Environment: Python
6. Build Command: `pip install -r requirements.txt && python manage.py collectstatic --noinput`
7. Start Command: `gunicorn dropshipping_backend.wsgi:application`
8. Add the following environment variables:
   - `DATABASE_URL`: [Internal Database URL from Step 1]
   - `REDIS_URL`: [Internal Redis URL from Step 2]
   - `DEBUG`: false
   - `SECRET_KEY`: [Generate a secure random key]
   - `SENDGRID_API_KEY`: YOUR_SENDGRID_API_KEY
9. Click "Create Web Service"

#### Step 4: Create the Celery Worker

1. Click "New" and select "Background Worker"
2. Connect your Git repository
3. Name: pickmetrend-worker
4. Root Directory: dropshipping_backend
5. Environment: Python
6. Build Command: `pip install -r requirements.txt`
7. Start Command: `celery -A dropshipping_backend worker -l info`
8. Add the same environment variables as the web service
9. Click "Create Background Worker"

#### Step 5: Create the Celery Beat Worker

1. Click "New" and select "Background Worker"
2. Connect your Git repository
3. Name: pickmetrend-beat
4. Root Directory: dropshipping_backend
5. Environment: Python
6. Build Command: `pip install -r requirements.txt`
7. Start Command: `celery -A dropshipping_backend beat -l info --scheduler django_celery_beat.schedulers:DatabaseScheduler`
8. Add the same environment variables as the web service
9. Click "Create Background Worker"

## Post-Deployment Steps

After successful deployment:

### Step 1: Run Migrations

1. Go to your web service in the Render dashboard
2. Click "Shell"
3. Run: `python manage.py migrate`

### Step 2: Create a Superuser

1. In the shell, run: `python manage.py createsuperuser`
2. Follow the prompts to create an admin user

### Step 3: Test Your Application

1. Visit your application URL (e.g., https://pickmetrend.onrender.com)
2. Log in to the admin panel (e.g., https://pickmetrend.onrender.com/admin)
3. Test all functionality, especially:
   - Product management
   - Order processing
   - Printify integration
   - Email sending

## Monitoring and Maintenance

Render provides several tools for monitoring your application:

1. **Logs**: View real-time logs for each service
2. **Metrics**: Monitor CPU and memory usage
3. **Alerts**: Set up alerts for service issues

## Custom Domain Setup

To use your own domain (e.g., pickmetrend.com):

1. Go to your web service in the Render dashboard
2. Click "Settings" and scroll to "Custom Domain"
3. Click "Add Custom Domain"
4. Enter your domain name (e.g., pickmetrend.com)
5. Follow the instructions to update your DNS records

## Scaling Your Application

As your business grows, you can easily scale your Render services:

1. Go to the service you want to scale
2. Click "Settings" and scroll to "Instance Type"
3. Select a larger instance type
4. Click "Save Changes"

## Troubleshooting

If you encounter issues:

1. **Check Logs**: View the logs for each service to identify errors
2. **Verify Environment Variables**: Make sure all environment variables are set correctly
3. **Check Database Connection**: Ensure your application can connect to the database
4. **Restart Services**: Sometimes a simple restart can fix issues

## Support

If you need help with your Render deployment:

1. Render Documentation: https://render.com/docs
2. Render Support: https://render.com/support
3. Django on Render Guide: https://render.com/docs/deploy-django
