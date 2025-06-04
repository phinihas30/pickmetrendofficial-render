
# Render Deployment Checklist

## Pre-Deployment Steps

### 1. Fix Common Issues
- [x] Python version consistency (runtime.txt matches render.yaml)
- [x] SECRET_KEY uses environment variable
- [x] Removed fix_database_schema from startCommand (optional)
- [x] Updated gunicorn command with proper binding and timeout

### 2. Environment Variables (Set in Render Dashboard)
- [ ] SECRET_KEY (auto-generated)
- [ ] DEBUG=false
- [ ] DATABASE_URL (auto-configured from database)
- [ ] DJANGO_SUPERUSER_USERNAME=admin
- [ ] DJANGO_SUPERUSER_EMAIL=admin@pickmetrend.com
- [ ] DJANGO_SUPERUSER_PASSWORD (auto-generated)
- [ ] SENDGRID_API_KEY (if using email)

### 3. Database Setup
- [ ] PostgreSQL database created in Render
- [ ] Database connected to web service
- [ ] Migrations will run automatically on deployment

### 4. Static Files
- [ ] collectstatic runs during build
- [ ] whitenoise configured for static file serving

## Deployment Process

1. **Push to GitHub**
   ```bash
   git add .
   git commit -m "Fix Render deployment issues"
   git push origin master
   ```

2. **Create Render Service**
   - Connect GitHub repository
   - Select "Web Service"
   - Use render.yaml for configuration

3. **Monitor Deployment**
   - Check build logs for errors
   - Verify migrations run successfully
   - Test API endpoints

## Post-Deployment Verification

### Test These URLs:
- [ ] https://your-app.onrender.com/ (should show Django page)
- [ ] https://your-app.onrender.com/api/ (should show API root)
- [ ] https://your-app.onrender.com/admin/ (should show admin login)
- [ ] https://your-app.onrender.com/api/products/items/ (should show products)

### Common Issues & Solutions:

1. **Bad Gateway (502)**
   - Check if gunicorn is binding to correct port
   - Verify DATABASE_URL is set correctly
   - Check for migration errors in logs

2. **Application Error**
   - Check environment variables
   - Verify SECRET_KEY is set
   - Check for missing dependencies

3. **Static Files Not Loading**
   - Ensure collectstatic runs in build
   - Check whitenoise configuration
   - Verify STATIC_ROOT setting

4. **Database Connection Error**
   - Verify DATABASE_URL format
   - Check database service is running
   - Ensure migrations completed

## Troubleshooting Commands

If deployment fails, you can run these in Render shell:

```bash
# Check environment
env | grep DJANGO
env | grep DATABASE

# Test database connection
python manage.py dbshell

# Run migrations manually
python manage.py migrate

# Create superuser manually
python manage.py createsu

# Check static files
python manage.py collectstatic --noinput

# Test Django setup
python manage.py check
```
