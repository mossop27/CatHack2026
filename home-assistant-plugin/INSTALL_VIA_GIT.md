# Install Climate Carbon Component via Git

This is the **easiest way** to install the component on your Raspberry Pi!

## Prerequisites

Home Assistant OS on Raspberry Pi with git support (built-in).

## Method 1: Clone Repository to Custom Components (RECOMMENDED)

**From your MacBook terminal:**

```bash
# SSH into the Pi
ssh root@192.168.1.104

# Navigate to custom_components
cd /root/config/custom_components

# Clone the climate_carbon component
git clone https://github.com/yourusername/CatHack2026.git temp-clone

# Copy just the climate_carbon component to the right place
cp -r temp-clone/home-assistant-plugin/custom_components/climate_carbon ./climate_carbon

# Clean up
rm -rf temp-clone

# Verify
ls -la climate_carbon/

# Exit SSH
exit

# Then restart Home Assistant in web UI: Settings → System → Restart
```

## Method 2: Use File Editor's Git Integration (If Available)

1. Open: `http://192.168.1.104:8123`
2. Go to: **Settings → System → File Editor**
3. Look for the **Git icon** (in the toolbar)
4. Click it and follow the prompts to:
   - Clone repository: `https://github.com/yourusername/CatHack2026`
   - Branch: `main`
   - Target: `/root/config/custom_components/climate_carbon`

## Method 3: Add as Git Submodule (Most Elegant)

```bash
ssh root@192.168.1.104

# Go to config directory
cd /root/config

# Add as submodule
git submodule add https://github.com/yourusername/CatHack2026 cathack-repo

# Link the component
ln -s cathack-repo/home-assistant-plugin/custom_components/climate_carbon custom_components/climate_carbon

# Exit
exit

# Restart Home Assistant
```

## Verify Installation

**Check files exist:**
```bash
ssh root@192.168.1.104 "ls -la /root/config/custom_components/climate_carbon/"

# Should show: __init__.py, const.py, button.py, sensor.py, etc.
```

**Check Home Assistant logs:**
1. `http://192.168.1.104:8123` → **Settings → System → Logs**
2. Search: `climate_carbon`
3. Should see "loaded successfully"

**Restart Home Assistant:**
1. `http://192.168.1.104:8123` → **Settings → System → Restart**
2. Wait 30 seconds
3. Refresh browser

## Update Component Later

Once set up with git, updating is super easy:

```bash
ssh root@192.168.1.104

cd /root/config/custom_components/climate_carbon

git pull  # Get latest changes

exit

# Then restart Home Assistant
```

---

## Troubleshooting

**"git: command not found"**
- Home Assistant OS should have git installed
- If not, check `/root/config/` to see if there's already a git repo

**"Repository not found"**
- Make sure your GitHub repo is public or use HTTPS with token
- Or use: `git clone --depth 1 https://github.com/yourusername/CatHack2026`

**"Permission denied"**
- Make sure you're running commands as `root` (using `ssh root@...`)
- Check: `whoami` (should return `root`)
