# phpVMS Pilot Tracker for Home Assistant

[![Validate with HACS](https://img.shields.io/badge/HACS-Valid-success?style=for-the-badge)](https://github.com)
[![Validate with hassfest](https://img.shields.io/badge/hassfest-Valid-success?style=for-the-badge)](https://github.com)
[![License](https://img.shields.io/badge/License-MIT-success?style=for-the-badge)](#)

A custom Home Assistant integration that connects to any **phpVMS v7** Virtual Airline server via its official REST API to track pilot statistics, current location, rank, and last flight report (PIREP).

It also includes a **built-in custom Lovelace card** (`phpVMS Pilot Card`) with full visual editor support to display your pilot avatar, stats, and latest flight details on your dashboard.

---

## Features

* **Pilot Profile & Career Stats:** Track total flight hours, completed flights, current rank, and active flight bids.
* **Location Tracking:** Monitor your current airport and home base airport (ICAO codes).
* **Last Flight Report (PIREP):** Automatically fetches details from your most recent flight, including route, landing rate (`ft/min`), distance (`nmi`), and flight score.
* **Built-in Lovelace Card:** Includes a custom `phpVMS Pilot Card` that automatically registers in Home Assistant—no extra frontend resources or manual YAML configuration required.
* **Full UI Configuration:** Easy setup via Config Flow and runtime adjustments (polling interval, API key) via Options Flow.
* **Multi-Pilot / Multi-Airline Support:** Add multiple instances to track different Virtual Airlines or pilot accounts simultaneously.

---

## Provided Sensors

Each configured pilot profile creates a dedicated device (`Pilot Name (Airline Name)`) with the following sensors:

| Sensor | Description | Unit |
| :--- | :--- | :---: |
| **Flight Hours** | Total logged flight time | `h` |
| **Completed Flights** | Total number of accepted flights | `flights` |
| **Current Airport** | Current pilot location (ICAO) | — |
| **Home Airport** | Assigned home hub/base (ICAO) | — |
| **Rank** | Current pilot rank (includes pilot avatar & ident attributes) | — |
| **Active Bids** | Number of currently booked flights | `bids` |
| **Last Flight Route** | Departure and arrival ICAO of the last PIREP (e.g. `LHBP - EDDM`) | — |
| **Last Landing Rate** | Touchdown vertical speed of the last flight | `ft/min` |
| **Last Flight Distance** | Total flown distance of the last flight | `nmi` |
| **Last Flight Score** | Score awarded for the last PIREP | — |

![phpVMS entities](https://github.com/joesalty/ha-phpvms/blob/main/phpvms_entities.png?raw=true)

---

## Installation

### Method 1: Via HACS (Recommended)

1. Open **HACS** in your Home Assistant instance.
2. Click the three dots (`⋮`) in the top right corner and select **Custom repositories**.
3. Add the repository URL:
   ```text
   https://github.com/joesalty/ha-phpvms
   ```
4. Select **Integration** as the category and click **Add**.
5. Find **phpVMS Pilot Tracker** in HACS and click **Download**.
6. **Restart Home Assistant**.

### Method 2: Manual Installation

1. Download the latest release from the [Releases](https://github.com/joesalty/ha-phpvms/releases) page.
2. Copy the `custom_components/phpvms` folder into your Home Assistant's `config/custom_components/` directory.
3. **Restart Home Assistant**.

---

## Configuration

1. Go to **Settings** -> **Devices & Services**.
2. Click **+ Add Integration** in the bottom right corner.
3. Search for **phpVMS Pilot Tracker** and select it.
4. Enter the required details:
   * **Server URL:** The base URL of your Virtual Airline (e.g., `https://yourairline.com`).
   * **Pilot API Key:** Found on your pilot profile page inside phpVMS.
   * **Update interval:** Polling frequency in seconds (default: `60`, range: `15–3600`).
5. Click **Submit**.

You can update your API key or polling interval anytime by clicking **Configure** on the integration card.

---

## Built-in Lovelace Card (`phpVMS Pilot Card`)

This integration automatically bundles and registers a custom dashboard card that displays your pilot avatar, callsign, rank, key stats, and last PIREP summary.

### Adding via Visual Editor
1. Open your Home Assistant Dashboard and click **Edit Dashboard** (pencil icon).
2. Click **+ Add Card** and search for **phpVMS Pilot Card**.
3. Select your pilot's **Rank** sensor (e.g., `sensor.yourname_s_rank`) from the dropdown menu.
4. Click **Save**. *(Tip: Refresh your browser with `Ctrl + F5` after installation if the card does not appear immediately.)*

![Lovelace card](https://github.com/joesalty/ha-phpvms/blob/main/phpvms_custom_card.png?raw=true)

### YAML Example
```yaml
type: custom:phpvms-pilot-card
entity: sensor.yourname_s_rank
```

---

## Contributing & Issues

Found a bug or have a feature request? Please open an issue on the [GitHub Issues](https://github.com/joesalty/ha-phpvms/issues) page.
