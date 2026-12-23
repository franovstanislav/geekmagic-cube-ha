# GeekMagic Cube (H2) for Home Assistant

Custom Home Assistant integration for **GeekMagic Cube Max (H2)** devices (local LAN control).

It uses the device's built-in local web API (`/set?...` and JSON status endpoints) and exposes:
- sensors (model/firmware, current screen, brightness, storage, weather city, monitor host, etc.)
- binary sensor (night mode enabled)
- controls: brightness slider, screen selector, navigation buttons (left/right/enter), refresh, reboot

> Tested against a Cube Max H2 firmware reporting `H2-V3.3.50EN`. Other GeekMagic models/firmwares may work if they expose the same endpoints, but this is not guaranteed.

## Features (what you can do in HA)

- Switch screen/app: Bitcoin / Stocks / Weather / Picture / Monitor / Clock / Ideas
- Set brightness (0-100%)
- Navigate pages (left/right/enter) like the web UI buttons
- Read status: current screen, brightness, storage free/total, night mode settings, weather city/code, monitor IP/interval, configured coin/stock
- Reboot the device (button)

## Installation (HACS, via GitHub link)

1. Push this repository to GitHub (see "Publish to GitHub" below).
2. In Home Assistant open **HACS**.
3. Click the 3 dots (top right) -> **Custom repositories**.
4. Paste your repository URL (e.g. `https://github.com/YOUR_GITHUB_USERNAME/geekmagic-cube-ha`).
5. Category: **Integration** -> **Add**.
6. In HACS, find **GeekMagic Cube** and install it.
7. Restart Home Assistant.
8. Go to **Settings -> Devices & services -> Add integration** -> search for **GeekMagic Cube**.
9. Enter your device IP/host (example format: `192.168.1.100`). **Do not publish your real IP publicly.**

## Manual installation (without HACS)

1. Copy `custom_components/geekmagic_cube` into your HA config folder:
   - `<config>/custom_components/geekmagic_cube`
2. Restart Home Assistant.
3. Add the integration via UI and enter the device host/IP.

## Entities created

- Sensors: model, firmware, current app, brightness (% and raw), storage, night mode hours/brightness, weather city, monitor IP/interval, coin 1, stock 1
- Binary sensor: night mode enabled
- Number: brightness
- Select: screen
- Buttons: navigate left/right, enter/exit, refresh state, reboot device

## Automation ideas

- Dim at night / brighten in morning (time or sun trigger + brightness number)
- Show Monitor screen when your PC is on, show Clock when PC is off
- Show Weather in the morning, Clock in the evening
- Turn brightness to 0 when nobody is home

Example automation (dim at night):

```yaml
automation:
  - alias: "GeekMagic: night brightness"
    trigger:
      - platform: time
        at: "23:00:00"
    action:
      - service: number.set_value
        target:
          entity_id: number.geekmagic_cube_brightness
        data:
          value: 10
```

## Notes / limitations

- Local LAN only. The device API has **no authentication**; keep it on a trusted network.
- The API is undocumented and based on the device web UI; endpoints may change with firmware updates.
- The "factory reset" action exists in the device UI but is intentionally **not exposed** as a button here to avoid accidents. Reboot is exposed.
- This integration does not upload images or configure stocks/coins/weather fields yet (can be added as services).

## Publish to GitHub

```bash
git init
git add .
git commit -m "Initial GeekMagic Cube HA integration"
git branch -M main
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/geekmagic-cube-ha.git
git push -u origin main
```

Then add the repo to HACS as a custom repository (Integration).

## Privacy

Do **not** commit real device IPs, Wi-Fi SSIDs, Wi-Fi passwords, tokens, or screenshots containing them.
Use placeholders like `192.168.1.100` in docs and examples.
