#!/bin/bash
set -e

echo "=== Fun Flick Server Setup ==="

# 1. System update
echo "[1/8] Updating system..."
apt update && apt upgrade -y

# 2. Install dependencies
echo "[2/8] Installing dependencies..."
apt install -y python3 python3-pip python3-venv nginx certbot python3-certbot-nginx git

# 3. Create app directory
echo "[3/8] Setting up app directory..."
mkdir -p /opt/funflick
cd /opt/funflick

# 4. Create virtual environment
echo "[4/8] Creating Python virtual environment..."
python3 -m venv venv
source venv/bin/activate

# 5. Create swap (for pip install safety on 2GB RAM)
echo "[5/8] Creating swap file..."
if [ ! -f /swapfile ]; then
    fallocate -l 2G /swapfile
    chmod 600 /swapfile
    mkswap /swapfile
    swapon /swapfile
    echo '/swapfile none swap sw 0 0' >> /etc/fstab
    echo "Swap created."
else
    echo "Swap already exists."
fi

echo "[6/8] Installing Python dependencies..."
pip install --upgrade pip
pip install flask gunicorn flask-cors
pip install numpy
pip install mlx  # or torch, depending on what ml.py uses
pip install sentence-transformers

# 7. Configure Gunicorn systemd service
echo "[7/8] Configuring systemd service..."
cat > /etc/systemd/system/funflick.service << 'EOF'
[Unit]
Description=Fun Flick API Server
After=network.target

[Service]
User=root
WorkingDirectory=/opt/funflick/Backend
Environment="PATH=/opt/funflick/venv/bin"
ExecStart=/opt/funflick/venv/bin/gunicorn --bind 127.0.0.1:5000 --workers 1 --timeout 120 api:app
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

# 8. Configure Nginx
echo "[8/8] Configuring Nginx..."
cat > /etc/nginx/sites-available/funflick << 'EOF'
server {
    listen 80;
    server_name _;

    # Frontend (built static files)
    location / {
        root /opt/funflick/Frontend/web/dist;
        try_files $uri $uri/ /index.html;
    }

    # Backend API proxy
    location /api/ {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_read_timeout 120s;
    }
}
EOF

ln -sf /etc/nginx/sites-available/funflick /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default
nginx -t && systemctl restart nginx

echo ""
echo "=== Setup complete! ==="
echo "Next steps:"
echo "  1. Upload project files to /opt/funflick/"
echo "  2. Build frontend: cd /opt/funflick/Frontend/web && npm run build"
echo "  3. Start backend: systemctl start funflick"
echo "  4. Check: curl http://localhost:5000/api/login -d 'email=test@test.com'"
