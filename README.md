# phpVMS Pilot Tracker for Home Assistant

A custom Home Assistant integration to track pilot statistics and status from a **phpVMS v7** server via its REST API.

## Features
* Flight hours and completed flights tracking
* Current airport and home base airport (ICAO)
* Current rank, balance, and active bids count
* Full UI configuration (Config Flow) with multi-pilot/airline support

## Installation via HACS
1. Open **HACS** in your Home Assistant instance.
2. Click the three dots in the top right corner -> **Custom repositories**.
3. Paste the URL of this repository, select **Integration** as the category, and click **Add**.
4. Find **phpVMS Pilot Tracker** in HACS and click **Download**.
5. Restart Home Assistant.
6. Go to **Settings -> Devices & Services -> Add Integration** and search for **phpVMS Pilot Tracker**.

