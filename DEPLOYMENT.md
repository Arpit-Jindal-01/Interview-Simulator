# Deployment Guide

## 🚀 Deployment Options

This guide covers multiple deployment strategies for the AI Interview Simulator.

---

## Option 1: Docker Deployment

### Create Dockerfile

Create `backend/Dockerfile`:

```dockerfile
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port
EXPOSE 8000

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PORT=8000

# Run the application
CMD ["python", "-m", "app.main"]
```

### Create docker-compose.yml

Create `docker-compose.yml` in project root:

```yaml
version: '3.8'

services:
  api:
    build:
      context: ./backend
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
    environment:
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
      - PORT=8000
    volumes:
      - ./backend:/app
    restart: unless-stopped
```

### Build and Run

```bash
# Build image
docker-compose build

# Run container
docker-compose up -d

# View logs
docker-compose logs -f

# Stop container
docker-compose down
```

---

## Option 2: Render Deployment

### Prepare for Render

1. **Create `render.yaml`:**

```yaml
services:
  - type: web
    name: interview-simulator
    env: python
    region: oregon
    plan: starter
    buildCommand: "cd backend && pip install -r requirements.txt"
    startCommand: "cd backend && python -m app.main"
    envVars:
      - key: ANTHROPIC_API_KEY
        sync: false
      - key: PORT
        value: 8000
      - key: PYTHON_VERSION
        value: 3.11.0
```

2. **Push to GitHub**

```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin <your-repo-url>
git push -u origin main
```

3. **Deploy on Render:**
   - Go to https://render.com
   - Connect your GitHub repository
   - Add `ANTHROPIC_API_KEY` in environment variables
   - Deploy!

---

## Option 3: Railway Deployment

### Deploy to Railway

1. **Install Railway CLI:**

```bash
npm install -g @railway/cli
```

2. **Login and Initialize:**

```bash
railway login
railway init
```

3. **Add Environment Variables:**

```bash
railway variables set ANTHROPIC_API_KEY=your_key_here
```

4. **Deploy:**

```bash
railway up
```

5. **Get URL:**

```bash
railway domain
```

---

## Option 4: AWS EC2 Deployment

### Step 1: Launch EC2 Instance

1. Go to AWS EC2 Console
2. Launch instance:
   - AMI: Ubuntu 22.04 LTS
   - Instance type: t3.medium (min 2GB RAM)
   - Security group: Allow ports 22 (SSH) and 8000 (API)

### Step 2: Connect and Setup

```bash
# SSH into instance
ssh -i your-key.pem ubuntu@your-instance-ip

# Update system
sudo apt update && sudo apt upgrade -y

# Install Python 3.11
sudo apt install -y python3.11 python3.11-venv python3-pip

# Install Git
sudo apt install -y git

# Clone repository
git clone <your-repo-url>
cd Interview\ Simulator/backend

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Configure Environment

```bash
# Create .env file
nano .env

# Add:
ANTHROPIC_API_KEY=your_key_here
PORT=8000
```

### Step 4: Run with systemd (Production)

Create `/etc/systemd/system/interview-api.service`:

```ini
[Unit]
Description=Interview Simulator API
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/Interview Simulator/backend
Environment="PATH=/home/ubuntu/Interview Simulator/backend/venv/bin"
ExecStart=/home/ubuntu/Interview Simulator/backend/venv/bin/python -m app.main
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
# Enable and start service
sudo systemctl enable interview-api
sudo systemctl start interview-api

# Check status
sudo systemctl status interview-api

# View logs
sudo journalctl -u interview-api -f
```

### Step 5: Setup Nginx (Optional)

```bash
# Install Nginx
sudo apt install -y nginx

# Create Nginx config
sudo nano /etc/nginx/sites-available/interview-api
```

Add:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/interview-api /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

---

## Option 5: Google Cloud Run

### Prepare for Cloud Run

1. **Install Google Cloud SDK:**

```bash
# Follow: https://cloud.google.com/sdk/docs/install
```

2. **Create cloudbuild.yaml:**

```yaml
steps:
  - name: 'gcr.io/cloud-builders/docker'
    args: ['build', '-t', 'gcr.io/$PROJECT_ID/interview-api', './backend']
  - name: 'gcr.io/cloud-builders/docker'
    args: ['push', 'gcr.io/$PROJECT_ID/interview-api']
  - name: 'gcr.io/google.com/cloudsdktool/cloud-sdk'
    entrypoint: gcloud
    args:
      - 'run'
      - 'deploy'
      - 'interview-api'
      - '--image'
      - 'gcr.io/$PROJECT_ID/interview-api'
      - '--region'
      - 'us-central1'
      - '--platform'
      - 'managed'
      - '--allow-unauthenticated'
```

3. **Deploy:**

```bash
gcloud builds submit --config cloudbuild.yaml
```

---

## Environment Variables Management

### Production Best Practices

1. **Never commit secrets to Git**
2. **Use secret management services:**
   - AWS Secrets Manager
   - Google Secret Manager
   - HashiCorp Vault
   - Render/Railway built-in secrets

3. **Rotate API keys regularly**

---

## Health Checks

All platforms should use:

**Health Check URL:** `GET /api/v1/health`

**Expected Response:**
```json
{
  "status": "healthy",
  "message": "Interview Simulator API is running"
}
```

---

## Scaling Considerations

### Horizontal Scaling

For high traffic, deploy multiple instances behind a load balancer:

```
           Load Balancer (ALB/NGINX)
                    |
        ┌───────────┼───────────┐
        │           │           │
    Instance 1  Instance 2  Instance 3
```

### Vertical Scaling

Minimum requirements:
- **CPU:** 2 cores
- **RAM:** 2GB (4GB recommended)
- **Storage:** 10GB

For 100+ concurrent users:
- **CPU:** 4+ cores
- **RAM:** 8GB+
- **Consider:** Redis cache for embeddings

---

## Monitoring Setup

### Application Logs

```python
# Add to app/main.py
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

### Health Monitoring

Use services like:
- UptimeRobot
- Pingdom
- Datadog
- New Relic

**Monitor:**
- API availability (uptime)
- Response times
- Error rates
- Claude API quota usage

---

## Cost Estimation

### AWS EC2 (t3.medium)
- Instance: ~$30/month
- Data transfer: ~$10/month
- **Total: ~$40/month**

### Render (Starter Plan)
- **$7/month** (with sleep on idle)

### Railway
- **$5-20/month** (based on usage)

### Claude API Costs
- Input: $3 per million tokens
- Output: $15 per million tokens
- **Estimate:** ~$0.02-0.05 per evaluation

**Example:** 1000 evaluations/month ≈ $20-50 for Claude API

---

## Backup Strategy

### Database Backups (Future)

When database is added:
```bash
# Automated daily backups
pg_dump interview_db > backup_$(date +%Y%m%d).sql

# Upload to S3
aws s3 cp backup_*.sql s3://your-bucket/backups/
```

### Code Backups

- Use Git with remote repository (GitHub/GitLab)
- Tag releases: `git tag v1.0.0`
- Keep production branch separate

---

## Troubleshooting Deployment

### Issue: Out of Memory

**Solution:**
- Increase instance RAM
- Limit concurrent requests
- Use smaller embedding model

### Issue: Slow Response Times

**Solutions:**
1. Cache embeddings for ideal answers
2. Use faster Claude model variant
3. Implement request queuing
4. Add CDN for static assets

### Issue: Claude API Rate Limits

**Solutions:**
1. Implement exponential backoff
2. Use rate limiting middleware
3. Queue evaluation requests
4. Consider Claude's batch API

---

## Security Checklist

- [ ] API keys in environment variables (not code)
- [ ] HTTPS enabled in production
- [ ] CORS properly configured
- [ ] Rate limiting implemented
- [ ] Input validation on all endpoints
- [ ] Regular security updates
- [ ] Firewall rules configured
- [ ] Monitoring and alerting setup

---

## Post-Deployment Testing

```bash
# Test health endpoint
curl https://your-api-url.com/api/v1/health

# Test question generation
curl -X POST https://your-api-url.com/api/v1/generate-question \
  -H "Content-Type: application/json" \
  -d '{"role": "ml_engineer", "difficulty": "medium"}'

# Run full test suite
python test_api.py
```

---

**Deployment Checklist:**
- [ ] Code pushed to repository
- [ ] Environment variables configured
- [ ] Health checks passing
- [ ] API documentation accessible
- [ ] Monitoring setup complete
- [ ] Backup strategy in place
- [ ] Security measures implemented
- [ ] Load testing completed (for production)

---

**Need Help?** Check the troubleshooting section in [README.md](README.md) or create an issue on GitHub.
