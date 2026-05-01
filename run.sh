#!/usr/bin/env bash
# run.sh — Convenience launcher for Guardian Bot
# Usage: bash run.sh

# Load .env if it exists
if [ -f ".env" ]; then
    echo "📂 Loading environment from .env …"
    export $(grep -v '^#' .env | xargs)
fi

# Check required vars
if [ -z "$BOT_TOKEN" ] || [ -z "$ADMIN_ID" ]; then
    echo "❌ ERROR: BOT_TOKEN and ADMIN_ID must be set."
    echo "   Copy .env.example → .env and fill in your values."
    exit 1
fi

echo "🤖 Starting Guardian Bot (Admin ID: $ADMIN_ID)…"
python main.py
