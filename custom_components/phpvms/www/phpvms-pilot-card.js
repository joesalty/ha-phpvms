class PhpVMSPilotCard extends HTMLElement {
  static getConfigElement() {
    return document.createElement("phpvms-pilot-card-editor");
  }

  static getStubConfig() {
    return {
      entity: "",
    };
  }

  setConfig(config) {
    this.config = config;
  }

  set hass(hass) {
    if (!this.content) {
      this.innerHTML = `
        <ha-card>
          <style>
            .card-wrap { padding: 16px; font-family: var(--paper-font-body1_-_font-family); }
            .header { display: flex; align-items: center; gap: 16px; margin-bottom: 16px; }
            .avatar { width: 64px; height: 64px; border-radius: 50%; object-fit: cover; border: 2px solid var(--primary-color); background: var(--secondary-background-color); }
            .title { font-size: 1.25em; font-weight: bold; color: var(--primary-text-color); }
            .subtitle { font-size: 0.95em; color: var(--secondary-text-color); margin-top: 2px; }
            .grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; margin-bottom: 14px; }
            .box { background: var(--secondary-background-color); padding: 10px 12px; border-radius: 10px; }
            .box-label { font-size: 0.78em; color: var(--secondary-text-color); text-transform: uppercase; letter-spacing: 0.5px; }
            .box-val { font-size: 1.15em; font-weight: 600; color: var(--primary-text-color); margin-top: 2px; }
            .pirep { border-top: 1px solid var(--divider-color); padding-top: 12px; display: flex; justify-content: space-between; font-size: 0.9em; color: var(--secondary-text-color); }
            .pirep span b { color: var(--primary-text-color); }
            .placeholder { padding: 16px; color: var(--secondary-text-color); text-align: center; }
          </style>
          <div class="card-wrap" id="container"></div>
        </ha-card>
      `;
      this.content = this.querySelector("#container");
    }

    const rankEntityId = this.config?.entity;
    if (!rankEntityId) {
      this.content.innerHTML = `<div class="placeholder">Please select a phpVMS Rank entity in the visual editor.</div>`;
      return;
    }

    const rankObj = hass.states[rankEntityId];
    if (!rankObj) {
      this.content.innerHTML = `<div class="placeholder">Entity not found: ${rankEntityId}</div>`;
      return;
    }

    const prefix = rankEntityId.replace(/_rank$/, "");
    const getVal = (suffix, fallback = "-") => {
      const st = hass.states[`${prefix}_${suffix}`];
      if (!st || st.state === "unknown" || st.state === "unavailable") return fallback;
      const unit = st.attributes.unit_of_measurement ? ` ${st.attributes.unit_of_measurement}` : "";
      return `${st.state}${unit}`;
    };

    const avatar = rankObj.attributes.entity_picture || "";
    const ident = rankObj.attributes.pilot_ident || "";
    const rawName = rankObj.attributes.friendly_name || "Pilot";
    const pilotName = rawName.replace(/^phpVMS\s+/i, "").replace(/\s+Rank$/i, "");

    this.content.innerHTML = `
      <div class="header">
        ${avatar ? `<img class="avatar" src="${avatar}" alt="Avatar">` : ""}
        <div>
          <div class="title">${pilotName} ${ident ? `(${ident})` : ""}</div>
          <div class="subtitle">${rankObj.state}</div>
        </div>
      </div>
      <div class="grid">
        <div class="box"><div class="box-label">Flight Hours</div><div class="box-val">${getVal("flight_hours")}</div></div>
        <div class="box"><div class="box-label">Flights</div><div class="box-val">${getVal("completed_flights")}</div></div>
        <div class="box"><div class="box-label">Location</div><div class="box-val">${getVal("current_airport")}</div></div>
        <div class="box"><div class="box-label">Home Base</div><div class="box-val">${getVal("home_airport")}</div></div>
      </div>
      <div class="pirep">
        <span>Last: <b>${getVal("last_flight_route")}</b></span>
        <span>Rate: <b>${getVal("last_landing_rate")}</b></span>
        <span>Score: <b>${getVal("last_flight_score")}</b></span>
      </div>
    `;
  }

  getCardSize() {
    return 4;
  }
}

class PhpVMSPilotCardEditor extends HTMLElement {
  setConfig(config) {
    this._config = config;
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    if (this._form) {
      this._form.hass = hass;
    } else {
      this._render();
    }
  }

  _render() {
    if (!this._hass || !this._config) return;

    if (!this._form) {
      this._form = document.createElement("ha-form");
      this._form.schema = [
        {
          name: "entity",
          required: true,
          selector: {
            entity: {
              domain: "sensor",
            },
          },
        },
      ];
      this._form.computeLabel = () => "Pilot Rank Entity (e.g. sensor.phpvms_..._rank)";
      this._form.addEventListener("value-changed", (ev) => {
        const newConfig = { ...this._config, ...ev.detail.value };
        this.dispatchEvent(
          new CustomEvent("config-changed", {
            detail: { config: newConfig },
            bubbles: true,
            composed: true,
          })
        );
      });
      this.appendChild(this._form);
    }

    this._form.hass = this._hass;
    this._form.data = this._config;
  }
}

customElements.define("phpvms-pilot-card", PhpVMSPilotCard);
customElements.define("phpvms-pilot-card-editor", PhpVMSPilotCardEditor);

window.customCards = window.customCards || [];
window.customCards.push({
  type: "phpvms-pilot-card",
  name: "phpVMS Pilot Card",
  description: "Displays pilot avatar, rank, flight stats, and last PIREP.",
  preview: true,
});
