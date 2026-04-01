#!/usr/bin/env bash
set -euo pipefail

# ============================================
# JyotishAI Local Development Setup
# Run with: sudo bash setup-local.sh
# ============================================

echo "=== JyotishAI Local Setup ==="

# --- Check running as root / sudo ---
if [ "$EUID" -ne 0 ]; then
  echo "Please run with sudo: sudo bash setup-local.sh"
  exit 1
fi

REAL_USER="${SUDO_USER:-$USER}"
REAL_HOME=$(eval echo "~$REAL_USER")

# --- 1. PostgreSQL ---
echo ""
echo "--- Installing PostgreSQL 16 ---"
if command -v psql &>/dev/null; then
  echo "PostgreSQL already installed: $(psql --version)"
else
  apt-get update -qq
  apt-get install -y -qq postgresql postgresql-contrib
  echo "PostgreSQL installed: $(psql --version)"
fi

# Start PostgreSQL
echo "Starting PostgreSQL..."
systemctl enable postgresql
systemctl start postgresql

# Create database and user
echo "Configuring database..."
su - postgres -c "psql -tc \"SELECT 1 FROM pg_roles WHERE rolname='jyotishai'\" | grep -q 1 || psql -c \"CREATE USER jyotishai WITH PASSWORD 'jyotishai_local_dev';\""
su - postgres -c "psql -tc \"SELECT 1 FROM pg_database WHERE datname='jyotishai'\" | grep -q 1 || psql -c \"CREATE DATABASE jyotishai OWNER jyotishai;\""
su - postgres -c "psql -c \"GRANT ALL PRIVILEGES ON DATABASE jyotishai TO jyotishai;\""

# Allow local password auth (md5) for the jyotishai user
PG_HBA=$(su - postgres -c "psql -t -c 'SHOW hba_file'" | xargs)
if ! grep -q "jyotishai" "$PG_HBA" 2>/dev/null; then
  # Add before the first local line
  sed -i '/^# "local" is for Unix domain socket connections only/a local   jyotishai   jyotishai                               md5' "$PG_HBA"
  sed -i '/^# "local" is for Unix domain socket connections only/a host    jyotishai   jyotishai   127.0.0.1/32            md5' "$PG_HBA"
  systemctl reload postgresql
  echo "PostgreSQL auth configured for jyotishai user"
fi

echo "PostgreSQL ready: localhost:5432, db=jyotishai, user=jyotishai"

# --- 2. Redis ---
echo ""
echo "--- Installing Redis ---"
if command -v redis-server &>/dev/null; then
  echo "Redis already installed: $(redis-server --version)"
else
  apt-get install -y -qq redis-server
  echo "Redis installed: $(redis-server --version)"
fi

echo "Starting Redis..."
systemctl enable redis-server
systemctl start redis-server
echo "Redis ready: localhost:6379"

# --- 3. Qdrant ---
echo ""
echo "--- Installing Qdrant ---"
QDRANT_DIR="$REAL_HOME/.local/bin"
QDRANT_DATA="$REAL_HOME/.local/share/qdrant"

if [ -f "$QDRANT_DIR/qdrant" ]; then
  echo "Qdrant binary already exists at $QDRANT_DIR/qdrant"
else
  echo "Downloading Qdrant..."
  mkdir -p "$QDRANT_DIR"
  QDRANT_VERSION="v1.12.1"
  curl -sL "https://github.com/qdrant/qdrant/releases/download/${QDRANT_VERSION}/qdrant-x86_64-unknown-linux-musl.tar.gz" \
    -o /tmp/qdrant.tar.gz
  tar -xzf /tmp/qdrant.tar.gz -C "$QDRANT_DIR"
  rm /tmp/qdrant.tar.gz
  chown "$REAL_USER:$REAL_USER" "$QDRANT_DIR/qdrant"
  chmod +x "$QDRANT_DIR/qdrant"
  echo "Qdrant installed to $QDRANT_DIR/qdrant"
fi

mkdir -p "$QDRANT_DATA/storage"

# Create Qdrant config file
cat > "$QDRANT_DATA/config.yaml" <<EOF
storage:
  storage_path: $QDRANT_DATA/storage
service:
  host: 0.0.0.0
  http_port: 6333
  grpc_port: 6334
EOF
chown -R "$REAL_USER:$REAL_USER" "$QDRANT_DATA"

# Create systemd user service for Qdrant
SYSTEMD_DIR="$REAL_HOME/.config/systemd/user"
mkdir -p "$SYSTEMD_DIR"
cat > "$SYSTEMD_DIR/qdrant.service" <<EOF
[Unit]
Description=Qdrant Vector Database
After=network.target

[Service]
Type=simple
WorkingDirectory=$QDRANT_DATA
ExecStart=$QDRANT_DIR/qdrant --config-path $QDRANT_DATA/config.yaml
Restart=on-failure
RestartSec=5

[Install]
WantedBy=default.target
EOF
chown -R "$REAL_USER:$REAL_USER" "$REAL_HOME/.config/systemd"
echo "Qdrant systemd user service created"

# --- 4. Create .env if not exists ---
echo ""
echo "--- Environment Configuration ---"
ENV_FILE="$REAL_HOME/.env"
PROJECT_ENV="$REAL_HOME/.env"
if [ ! -f "$PROJECT_ENV" ] || ! grep -q "DATABASE_URL" "$PROJECT_ENV" 2>/dev/null; then
  cat > "$PROJECT_ENV" <<'ENVEOF'
# JyotishAI Local Development Environment
JYOTISH_ENV=development

# PostgreSQL (local)
DATABASE_URL=postgresql://jyotishai:jyotishai_local_dev@localhost:5432/jyotishai
PGHOST=localhost
PGPORT=5432
PGUSER=jyotishai
PGPASSWORD=jyotishai_local_dev
PGDATABASE=jyotishai

# Redis (local)
REDIS_URL=redis://localhost:6379/0
CACHE_ENABLED=true
CACHE_TTL=3600

# Qdrant (local)
QDRANT_HOST=localhost
QDRANT_PORT=6333
QDRANT_URL=http://localhost:6333

# LLM - set your provider and keys
LLM_PROVIDER=mock
# DEEPSEEK_API_KEY=sk-your-key
# OPENAI_API_KEY=sk-your-key

# Feature Flags
FEATURE_STREAMING=true
FEATURE_WEB_SEARCH=false
FEATURE_CHART_COMPARISON=true
FEATURE_DASHA=true
FEATURE_YOGA=true
FEATURE_DIVISIONAL=true
FEATURE_ASHTAKAVARGA=true
ENVEOF
  chown "$REAL_USER:$REAL_USER" "$PROJECT_ENV"
  echo "Created .env with local connection strings"
else
  echo ".env already exists, skipping"
fi

# --- 5. Add ~/.local/bin to PATH hint ---
echo ""
echo "=== Setup Complete ==="
echo ""
echo "Services:"
echo "  PostgreSQL : localhost:5432 (user=jyotishai, db=jyotishai)"
echo "  Redis      : localhost:6379"
echo "  Qdrant     : ~/.local/bin/qdrant (run manually or enable user service)"
echo ""
echo "To start Qdrant:"
echo "  cd ~/.local/share/qdrant && ~/.local/bin/qdrant --config-path ~/.local/share/qdrant/config.yaml &"
echo "  OR"
echo "  systemctl --user enable --now qdrant"
echo ""
echo "To verify:"
echo "  pg_isready -h localhost"
echo "  redis-cli ping"
echo "  curl http://localhost:6333/healthz"
echo ""
echo "Next steps:"
echo "  cd frontend && npm install"
echo "  cd backend && python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload"
