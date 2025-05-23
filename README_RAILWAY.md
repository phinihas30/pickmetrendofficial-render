# PickMeTrend Backend Deployment on Railway

This README provides instructions for deploying the PickMeTrend backend to Railway with MySQL database.

## Prerequisites

- A Railway account (sign up at https://railway.app)
- Git repository with your code

## Quick Start

1. Fork or clone this repository
2. Sign up for Railway
3. Create a new project in Railway from your GitHub repository
4. Add a MySQL database service
5. Configure environment variables
6. Deploy!

## Detailed Deployment Steps

### Step 1: Prepare Your Repository

Make sure your repository includes:
- `requirements.txt` with all dependencies
- `railway.toml` configuration file
- `Procfile` for web and worker processes

### Step 2: Create a New Project in Railway

1. Log in to Railway Dashboard: https://railway.app/dashboard
2. Click "New Project"
3. Select "Deploy from GitHub repo"
4. Connect your GitHub account if not already connected
5. Select your repository

### Step 3: Add MySQL Database Service

1. In your project, click "New"
2. Select "Database" → "MySQL"
3. Wait for the database to be provisioned

### Step 4: Configure Environment Variables

1. Go to your web service
2. Click on the "Variables" tab
3. Add the following environment variables:
   - `DEBUG`: false
   - `SECRET_KEY`: (use a secure random key)
   - `ALLOWED_HOSTS`: .railway.app,pickmetrend.com,*.pickmetrend.com
   - `USE_SQLITE`: false
   - `SENDGRID_API_KEY`: (your SendGrid API key)
   - `RAZORPAY_KEY_ID`: rzp_test_RFROlcqlSc1bpM
   - `RAZORPAY_KEY_SECRET`: zLwVXZzKgDPsWn5W9fNskYDZ
   - `PRINTIFY_API_TOKEN`: (your Printify API token)
   - `PRINTIFY_SHOP_ID`: 22150635
   - `CORS_ALLOWED_ORIGINS`: http://localhost:3000,https://pickmetrend-frontend-cwie66ow1-phinihas-projects-6aed2c47.vercel.app,https://pickmetrend.com
   - `SITE_URL`: https://pickmetrend.up.railway.app

4. Railway will automatically add the MySQL connection variables:
   - `MYSQL_URL`: (automatically added by Railway)
   - `DATABASE_URL`: (automatically added by Railway)

### Step 5: Run Migrations

After deployment:

1. Go to your web service in the Railway dashboard
2. Click on the "Shell" tab
3. Run the following commands:
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```

### Step 6: Set Up Celery Workers (Optional)

If you need background task processing:

1. In your project, click "New"
2. Select "Service" → "Empty Service"
3. Configure the service:
   - Name: pickmetrend-worker
   - Start Command: `celery -A dropshipping_backend worker -l info`
4. Copy all environment variables from your web service to this worker service

### Step 7: Set Up Celery Beat (Optional)

For scheduled tasks:

1. In your project, click "New"
2. Select "Service" → "Empty Service"
3. Configure the service:
   - Name: pickmetrend-beat
   - Start Command: `celery -A dropshipping_backend beat -l info --scheduler django_celery_beat.schedulers:DatabaseScheduler`
4. Copy all environment variables from your web service to this beat service

## Connecting to Your Frontend

Update your frontend's API URL to point to your Railway backend:

```
REACT_APP_API_URL=https://your-railway-app-url.railway.app
```

## Troubleshooting

### Database Connection Issues

If you encounter database connection issues:

1. Check that the `USE_SQLITE` environment variable is set to `false`
2. Verify that Railway has correctly set up the `DATABASE_URL` environment variable
3. Check the logs for any database connection errors

### Static Files Issues

If static files are not being served correctly:

1. Make sure `STATIC_URL` and `STATIC_ROOT` are correctly configured in settings.py
2. Run `python manage.py collectstatic --noinput` in the Railway shell

### CORS Issues

If you encounter CORS issues:

1. Make sure your frontend URL is included in the `CORS_ALLOWED_ORIGINS` environment variable
2. Check that the CORS middleware is correctly configured in settings.py

## Monitoring and Scaling

Railway provides built-in monitoring and scaling options:

1. Go to your service in the Railway dashboard
2. Click on the "Metrics" tab to view performance metrics
3. To scale your application, go to the "Settings" tab and adjust the resources
