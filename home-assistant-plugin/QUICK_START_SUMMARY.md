# ⚡ Quick Start - Three Issues Solved!

## Issue 1: Empty Dashboard ✅ SOLVED

**Problem**: You created the dashboard but it has no buttons or sensors on it.

**Why**: The dashboard container exists but needs cards added.

**Solution**: See [FIX_EMPTY_DASHBOARD.md](FIX_EMPTY_DASHBOARD.md)

**Quick Fix:**
```
Dashboard menu (•••) → Edit Dashboard → Code Editor → Paste YAML → Save
```

---

## Issue 2: Git is Better! ✅ YES!

**You're Right!** Using Git is **much easier** than manually copying 7 files.

**Why?** One command vs. 7 file copy-pastes + it's easier to update later.

**Solution**: See [INSTALL_VIA_GIT.md](INSTALL_VIA_GIT.md)

**One-Liner Installation:**
```bash
ssh root@192.168.1.104 "cd /root/config/custom_components && git clone https://github.com/yourusername/CatHack2026.git temp && cp -r temp/home-assistant-plugin/custom_components/climate_carbon . && rm -rf temp"
```

Then restart Home Assistant and you're done!

---

## Issue 3: Quick File Reference ✅ CREATED

If you still prefer manual copy-paste, see: [FILES_QUICK_REFERENCE.md](FILES_QUICK_REFERENCE.md)

Shows all 7 files with:
- ✅ Exact paths on MacBook
- ✅ Destination on Pi  
- ✅ Copy instructions

---

## Recommended Next Steps

### 1. Install Component (Choose One):

**Option A: Git (RECOMMENDED)**
```bash
ssh root@192.168.1.104 "cd /root/config/custom_components && git clone ... && cp -r ..."
# (See INSTALL_VIA_GIT.md for full command)
```

**Option B: Manual (if SSH not available)**
- See: [FILES_QUICK_REFERENCE.md](FILES_QUICK_REFERENCE.md)

### 2. Restart Home Assistant
- Web UI: `http://192.168.1.104:8123` → Settings → System → Restart
- Or: `ssh root@192.168.1.104 "systemctl restart homeassistant"`
- Wait 30 seconds

### 3. Populate Dashboard
- See: [FIX_EMPTY_DASHBOARD.md](FIX_EMPTY_DASHBOARD.md)
- Copy-paste the YAML dashboard config

### 4. Test Everything
- See: [QUICK_TEST_GUIDE.md](QUICK_TEST_GUIDE.md)
- Create test CSV file
- Click Import button
- Click Fetch button
- Verify metrics update

---

## File Locations

**Your MacBook:**
- Component code: `/Users/mossopa/Projects/CatHack2026/home-assistant-plugin/custom_components/climate_carbon/`

**Your Raspberry Pi:**
- Config: `/root/config/`
- Component: `/root/config/custom_components/climate_carbon/`
- CSV file: `/root/config/devices.csv`

---

## Still Need Help?

| Problem | Solution |
|---------|----------|
| How to install? | → [INSTALL_VIA_GIT.md](INSTALL_VIA_GIT.md) |
| Dashboard empty? | → [FIX_EMPTY_DASHBOARD.md](FIX_EMPTY_DASHBOARD.md) |
| Manual copy steps? | → [FILES_QUICK_REFERENCE.md](FILES_QUICK_REFERENCE.md) |
| How to test? | → [QUICK_TEST_GUIDE.md](QUICK_TEST_GUIDE.md) |
| Setup issues? | → [TESTING_AND_SETUP_GUIDE.md](TESTING_AND_SETUP_GUIDE.md) |

---

## TL;DR (Super Quick Version)

```bash
# 1. Install via Git
ssh root@192.168.1.104 "cd /root/config/custom_components && git clone https://github.com/yourusername/CatHack2026.git temp && cp -r temp/home-assistant-plugin/custom_components/climate_carbon . && rm -rf temp"

# 2. Restart
ssh root@192.168.1.104 "systemctl restart homeassistant"

# 3. Then add dashboard cards (see FIX_EMPTY_DASHBOARD.md)

# 4. Done! 🎉
```
