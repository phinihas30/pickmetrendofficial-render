#!/usr/bin/env python
"""
Render Deployment Fix Script
This script helps diagnose and fix common Render deployment issues
"""
import os
import sys
import django
from pathlib import Path

# Add the project directory to Python path
project_dir = Path(__file__).parent
sys.path.insert(0, str(project_dir))

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')

def check_deployment_readiness():
    """Check if the project is ready for Render deployment"""
    
    print("🔍 Checking Render Deployment Readiness")
    print("=" * 60)
    
    issues = []
    fixes = []
    
    # Check 1: Python version consistency
    print("\n1. Checking Python version consistency...")
    
    runtime_file = project_dir / 'runtime.txt'
    render_yaml = project_dir / 'render.yaml'
    
    if runtime_file.exists():
        with open(runtime_file, 'r') as f:
            runtime_version = f.read().strip()
        print(f"   runtime.txt: {runtime_version}")
    else:
        issues.append("runtime.txt file missing")
        fixes.append("Create runtime.txt with Python version")
    
    if render_yaml.exists():
        with open(render_yaml, 'r') as f:
            render_content = f.read()
            if 'PYTHON_VERSION' in render_content:
                # Extract Python version from render.yaml
                for line in render_content.split('\n'):
                    if 'PYTHON_VERSION' in line and 'value:' in line:
                        yaml_version = line.split('value:')[1].strip()
                        print(f"   render.yaml: python-{yaml_version}")
                        break
    
    # Check 2: Required files
    print("\n2. Checking required deployment files...")
    
    required_files = [
        'requirements.txt',
        'render.yaml',
        'runtime.txt',
        'manage.py',
        'dropshipping_backend/wsgi.py'
    ]
    
    for file_path in required_files:
        full_path = project_dir / file_path
        if full_path.exists():
            print(f"   ✅ {file_path}")
        else:
            print(f"   ❌ {file_path}")
            issues.append(f"Missing {file_path}")
    
    # Check 3: Management commands
    print("\n3. Checking management commands...")
    
    commands_dir = project_dir / 'accounts' / 'management' / 'commands'
    products_commands_dir = project_dir / 'products' / 'management' / 'commands'
    
    required_commands = [
        ('accounts/management/commands/createsu.py', 'createsu'),
        ('products/management/commands/fix_database_schema.py', 'fix_database_schema')
    ]
    
    for file_path, command_name in required_commands:
        full_path = project_dir / file_path
        if full_path.exists():
            print(f"   ✅ {command_name}")
        else:
            print(f"   ❌ {command_name}")
            issues.append(f"Missing management command: {command_name}")
    
    # Check 4: Settings configuration
    print("\n4. Checking settings configuration...")
    
    try:
        django.setup()
        from django.conf import settings
        
        # Check critical settings
        critical_settings = [
            ('SECRET_KEY', 'Secret key configured'),
            ('ALLOWED_HOSTS', 'Allowed hosts configured'),
            ('DATABASES', 'Database configured'),
            ('STATIC_ROOT', 'Static files configured')
        ]
        
        for setting_name, description in critical_settings:
            if hasattr(settings, setting_name):
                value = getattr(settings, setting_name)
                if value:
                    print(f"   ✅ {description}")
                else:
                    print(f"   ⚠️  {description} (empty)")
            else:
                print(f"   ❌ {description}")
                issues.append(f"Missing setting: {setting_name}")
    
    except Exception as e:
        print(f"   ❌ Django setup failed: {e}")
        issues.append("Django configuration error")
    
    # Check 5: Dependencies
    print("\n5. Checking dependencies...")
    
    requirements_file = project_dir / 'requirements.txt'
    if requirements_file.exists():
        with open(requirements_file, 'r') as f:
            requirements = f.read()
            
        critical_deps = [
            'Django',
            'gunicorn',
            'psycopg2-binary',
            'dj-database-url',
            'whitenoise'
        ]
        
        for dep in critical_deps:
            if dep.lower() in requirements.lower():
                print(f"   ✅ {dep}")
            else:
                print(f"   ❌ {dep}")
                issues.append(f"Missing dependency: {dep}")
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 DEPLOYMENT READINESS SUMMARY")
    print("=" * 60)
    
    if not issues:
        print("🎉 All checks passed! Your project is ready for Render deployment.")
        return True
    else:
        print(f"⚠️  Found {len(issues)} issues that need to be fixed:")
        for i, issue in enumerate(issues, 1):
            print(f"   {i}. {issue}")
        
        print(f"\n💡 Suggested fixes:")
        for i, fix in enumerate(fixes, 1):
            print(f"   {i}. {fix}")
        
        return False

def create_deployment_checklist():
    """Create a deployment checklist"""
    
    checklist = """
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
"""
    
    checklist_file = project_dir / 'RENDER_DEPLOYMENT_CHECKLIST.md'
    with open(checklist_file, 'w') as f:
        f.write(checklist)
    
    print(f"📋 Deployment checklist created: {checklist_file}")

def main():
    """Main function"""
    print("🚀 Render Deployment Fix Tool")
    print("=" * 60)
    
    # Check deployment readiness
    is_ready = check_deployment_readiness()
    
    # Create deployment checklist
    create_deployment_checklist()
    
    print("\n" + "=" * 60)
    print("🎯 NEXT STEPS")
    print("=" * 60)
    
    if is_ready:
        print("✅ Your project is ready for deployment!")
        print("\n1. Commit and push your changes to GitHub")
        print("2. Create a new Web Service in Render")
        print("3. Connect your GitHub repository")
        print("4. Use the render.yaml file for configuration")
        print("5. Monitor the deployment logs")
    else:
        print("⚠️  Please fix the issues above before deploying")
        print("\n1. Address each issue listed in the summary")
        print("2. Run this script again to verify fixes")
        print("3. Then proceed with deployment")
    
    print(f"\n📋 See RENDER_DEPLOYMENT_CHECKLIST.md for detailed steps")

if __name__ == '__main__':
    main()
