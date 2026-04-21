# Quick File Reference - Climate Carbon Component

**Use this if copying files manually via File Editor**

## Files to Copy (7 total)

### Location on Your MacBook:
```
/Users/mossopa/Projects/CatHack2026/home-assistant-plugin/custom_components/climate_carbon/
```

### Destination on Raspberry Pi:
```
/root/config/custom_components/climate_carbon/
```

---

## Main Files (Copy to `/climate_carbon/`)

| File | Size | Purpose |
|------|------|---------|
| `__init__.py` | ~2KB | Component entry point - REQUIRED |
| `const.py` | ~1KB | Constants (domain, services, events) - REQUIRED |
| `coordinator.py` | ~8KB | Device management & API calls - REQUIRED |
| `services.py` | ~4KB | Service definitions - REQUIRED |
| `manifest.json` | ~1KB | Component metadata - REQUIRED |

## Platform Files (Copy to `/climate_carbon/platforms/`)

| File | Size | Purpose |
|------|------|---------|
| `button.py` | ~3KB | Import & Fetch buttons - REQUIRED |
| `sensor.py` | ~2KB | Metric sensors - REQUIRED |

---

## Copy Instructions (Via File Editor)

1. **Create folder structure:**
   - Create: `/root/config/custom_components/climate_carbon/`
   - Create: `/root/config/custom_components/climate_carbon/platforms/`

2. **For each main file:**
   - Open file in VS Code on MacBook
   - Select all: **Cmd+A**
   - Copy: **Cmd+C**
   - In Home Assistant File Editor, create file with same name
   - Paste: **Cmd+V**
   - Click **Save**

3. **For platform files:**
   - Same process, but save them inside `platforms/` folder

4. **Verify all 7 files exist:**
   ```bash
   ssh root@192.168.1.104 "find /root/config/custom_components/climate_carbon -type f | wc -l"
   # Should output: 7
   ```

---

## Better: Use Git Instead!

See: [INSTALL_VIA_GIT.md](INSTALL_VIA_GIT.md)

Just one command instead of copying 7 files manually!

```bash
ssh root@192.168.1.104 "cd /root/config/custom_components && git clone https://github.com/yourusername/CatHack2026.git temp && cp -r temp/home-assistant-plugin/custom_components/climate_carbon . && rm -rf temp"
```
