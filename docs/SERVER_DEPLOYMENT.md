# Dedicated Server Deployment Guide

## Current Status
All services are stopped. The project is ready for dedicated server deployment.

---

## Server Provider Recommendations

### 🥇 **Best Overall: Hetzner Cloud**
| Spec | Price | Why |
|------|-------|-----|
| CPX31 (4 vCPU, 8GB RAM, 160GB SSD) | **€15.59/mo (~$17)** | Best price/performance in EU/US |
| CPX41 (8 vCPU, 16GB RAM, 240GB SSD) | **€29.59/mo (~$32)** | Room to grow |

**Pros:**
- Cheapest for the specs (3-5x cheaper than AWS/GCP)
- Excellent network (20TB included)
- EU and US datacenters (Ashburn, VA)
- Native Docker support
- Snapshots for backup

**Cons:**
- Less ecosystem than AWS
- No managed Postgres/Redis (but you're using Docker anyway)

---

### 🥈 **Runner-up: DigitalOcean**
| Spec | Price | Why |
|------|-------|-----|
| Premium Droplet (4 vCPU, 8GB RAM, 160GB SSD) | **$48/mo** | Simple, reliable |
| Premium Droplet (8 vCPU, 16GB RAM, 320GB SSD) | **$96/mo** | Production-ready |

**Pros:**
- Very beginner-friendly UI
- 1-click Docker image
- Good documentation
- Managed databases available (extra cost)

**Cons:**
- 2-3x more expensive than Hetzner
- Bandwidth costs can add up

---

### 🥉 **Budget Option: Vultr / Linode**
| Provider | Spec | Price |
|----------|------|-------|
| Vultr | 4 vCPU, 8GB RAM, 160GB NVMe | **$48/mo** |
| Linode | 4 vCPU, 8GB RAM, 160GB SSD | **$48/mo** |

Similar to DigitalOcean in price and features.

---

### ⚠️ **Avoid for This Project**
| Provider | Why |
|----------|-----|
| AWS EC2 | Complex pricing, overkill for single-server deploy |
| GCP | Same as AWS, plus egress costs |
| Vercel/Netlify | Not suitable for Docker/backend services |
| Railway/Render | Good but expensive at scale, less control |

---

## Recommended Minimum Specs

Based on your stack (7 containers + Postgres + Redis):

| Component | Requirement |
|-----------|-------------|
| **CPU** | 4 vCPU minimum (8 recommended) |
| **RAM** | 8GB minimum (16GB recommended) |
| **Storage** | 80GB SSD minimum (160GB recommended) |
| **OS** | Ubuntu 22.04 LTS or Debian 12 |
| **Network** | 1Gbps, 5TB+ transfer |

---

## Quick Deploy Steps

### 1. Provision Server (Hetzner Example)

```bash
# Create server via Hetzner Cloud Console or CLI
# Choose: CPX31, Ubuntu 22.04, Ashburn datacenter
```

### 2. Initial Server Setup

```bash
# SSH into your new server
ssh root@YOUR_SERVER_IP

# Update system
apt update && apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com | sh

# Install Docker Compose v2
apt install docker-compose-plugin -y

# Verify
docker --version
docker compose version
```

### 3. Clone and Configure

```bash
# Clone your repo
git clone https://github.com/YOUR_USERNAME/moon-dev-ai-agents.git
cd moon-dev-ai-agents

# Create environment file
cp .env.example .env
nano .env  # Fill in your values
```

### 4. Required Environment Variables

Create `.env` with these values:

```bash
# Database
POSTGRES_PASSWORD=your_secure_password_here

# Stripe (get from https://dashboard.stripe.com/apikeys)
STRIPE_SECRET_KEY=sk_live_...
STRIPE_WEBHOOK_SECRET=whsec_...
PRICE_ID_PRO=price_...
PRICE_ID_TEAM=price_...
PRICE_ID_ENTERPRISE=price_...

# Alerts (optional)
ALERTS_DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/...
```

### 5. Deploy

```bash
# Production deployment
./scripts/deploy.sh prod

# Or manually:
docker compose -f docker-compose.prod.yml up -d --build
```

### 6. Set Up Reverse Proxy (Caddy - Recommended)

```bash
# Install Caddy
apt install -y debian-keyring debian-archive-keyring apt-transport-https
curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' | tee /etc/apt/sources.list.d/caddy-stable.list
apt update && apt install caddy -y
```

Create `/etc/caddy/Caddyfile`:

```
yourdomain.com {
    reverse_proxy /api/* localhost:8010
    reverse_proxy /billing/* localhost:8011
    reverse_proxy /alerts/* localhost:8012
    reverse_proxy /dashboard/* localhost:8002
    reverse_proxy /docs/* localhost:8000
    reverse_proxy /* localhost:8080
}
```

```bash
# Reload Caddy (auto-SSL)
systemctl reload caddy
```

---

## Firewall Setup

```bash
# Install UFW
apt install ufw -y

# Allow SSH, HTTP, HTTPS
ufw allow 22/tcp
ufw allow 80/tcp
ufw allow 443/tcp

# Enable firewall
ufw enable
```

---

## Monitoring & Maintenance

### View Logs
```bash
docker compose -f docker-compose.prod.yml logs -f
docker compose -f docker-compose.prod.yml logs -f api-gateway  # specific service
```

### Restart Services
```bash
docker compose -f docker-compose.prod.yml restart
```

### Stop Everything
```bash
docker compose -f docker-compose.prod.yml down
```

### Backup Database
```bash
docker exec falcon-postgres pg_dump -U postgres falcon_finance_db > backup_$(date +%Y%m%d).sql
```

---

## Cost Comparison Summary

| Provider | 4 vCPU / 8GB | 8 vCPU / 16GB | Verdict |
|----------|--------------|---------------|---------|
| **Hetzner** | $17/mo | $32/mo | 🏆 Best value |
| DigitalOcean | $48/mo | $96/mo | Easy but pricey |
| Vultr | $48/mo | $96/mo | Good alternative |
| AWS t3.large | ~$60/mo | ~$120/mo | Overkill |

---

## My Recommendation

**Start with Hetzner CPX31 ($17/mo)**:
1. Enough power for your stack
2. Easy to upgrade later
3. Saves ~$30/mo vs DigitalOcean
4. US datacenter available (Ashburn, VA)

Sign up: https://www.hetzner.com/cloud

---

## Next Steps

1. [ ] Choose provider and provision server
2. [ ] Point your domain's A record to server IP
3. [ ] SSH in and run the setup commands above
4. [ ] Configure `.env` with your Stripe keys
5. [ ] Run `./scripts/deploy.sh prod`
6. [ ] Set up Caddy for SSL
7. [ ] Test the full checkout flow
