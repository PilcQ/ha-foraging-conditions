/**
 * Foraging Conditions Card
 * A dashboard card for the Foraging Conditions integration:
 * https://github.com/PilcQ/ha-foraging-conditions
 */

const CARD_VERSION = "0.1.0";
const DOMAIN = "foraging_conditions";

export const GROUPS = [
  "chanterelle",
  "bolete",
  "autumn_mushrooms",
  "milk_cap",
  "morel",
  "bilberry",
  "lingonberry",
  "cloudberry",
];

const ICONS = {
  chanterelle: "mdi:mushroom",
  bolete: "mdi:mushroom-outline",
  autumn_mushrooms: "mdi:leaf-maple",
  milk_cap: "mdi:mushroom",
  morel: "mdi:sprout",
  bilberry: "mdi:fruit-grapes",
  lingonberry: "mdi:fruit-cherries",
  cloudberry: "mdi:fruit-citrus",
};

const STRINGS = {
  en: {
    title: "Foraging conditions",
    out_of_season: "Out of season",
    best: "Best",
    today: "today",
    flush_now: "Mushroom flush now",
    flush_in: "Flush in {d} d",
    no_flush: "No flush expected",
    rain_14d: "Rain 14 d",
    frost: "Ground frost",
    soil: "Soil",
    nights: "nights",
    no_device: "No Foraging Conditions device found. Add the integration first.",
    history: "Rain and ground frost, last 14 days",
    group_chanterelle: "Chanterelle",
    group_bolete: "Bolete",
    group_autumn_mushrooms: "Autumn mushrooms",
    group_milk_cap: "Milk caps",
    group_morel: "Morels",
    group_bilberry: "Bilberry",
    group_lingonberry: "Lingonberry",
    group_cloudberry: "Cloudberry",
  },
  fi: {
    title: "Keräilyolosuhteet",
    out_of_season: "Ei kautta",
    best: "Paras",
    today: "tänään",
    flush_now: "Sienisato nyt",
    flush_in: "Sato {d} vrk päästä",
    no_flush: "Ei odotettua satoa",
    rain_14d: "Sade 14 vrk",
    frost: "Maanpinnan halla",
    soil: "Maa",
    nights: "yötä",
    no_device: "Foraging Conditions -laitetta ei löytynyt. Lisää integraatio ensin.",
    history: "Sade ja maanpinnan halla, 14 vrk",
    group_chanterelle: "Kantarelli",
    group_bolete: "Tatit",
    group_autumn_mushrooms: "Syyssienet",
    group_milk_cap: "Rouskut",
    group_morel: "Huhtasienet",
    group_bilberry: "Mustikka",
    group_lingonberry: "Puolukka",
    group_cloudberry: "Lakka",
  },
  sv: {
    title: "Plockförhållanden",
    out_of_season: "Utanför säsong",
    best: "Bäst",
    today: "i dag",
    flush_now: "Svampskörd nu",
    flush_in: "Skörd om {d} d",
    no_flush: "Ingen skörd väntas",
    rain_14d: "Regn 14 d",
    frost: "Markfrost",
    soil: "Mark",
    nights: "nätter",
    no_device: "Ingen Foraging Conditions-enhet hittades. Lägg till integrationen först.",
    history: "Regn och markfrost, senaste 14 dygnen",
    group_chanterelle: "Kantarell",
    group_bolete: "Soppar",
    group_autumn_mushrooms: "Höstsvampar",
    group_milk_cap: "Riskor",
    group_morel: "Murklor",
    group_bilberry: "Blåbär",
    group_lingonberry: "Lingon",
    group_cloudberry: "Hjortron",
  },
  de: {
    title: "Sammelbedingungen",
    out_of_season: "Keine Saison",
    best: "Bester Tag",
    today: "heute",
    flush_now: "Pilzschub jetzt",
    flush_in: "Pilzschub in {d} T.",
    no_flush: "Kein Pilzschub erwartet",
    rain_14d: "Regen 14 T.",
    frost: "Bodenfrost",
    soil: "Boden",
    nights: "Nächte",
    no_device: "Kein Foraging-Conditions-Gerät gefunden. Bitte zuerst die Integration hinzufügen.",
    history: "Regen und Bodenfrost, letzte 14 Tage",
    group_chanterelle: "Pfifferling",
    group_bolete: "Steinpilz",
    group_autumn_mushrooms: "Herbstpilze",
    group_milk_cap: "Milchlinge",
    group_morel: "Morcheln",
    group_bilberry: "Heidelbeere",
    group_lingonberry: "Preiselbeere",
    group_cloudberry: "Moltebeere",
  },
};

export function t(lang, key, vars = {}) {
  const table = STRINGS[(lang || "en").split("-")[0]] || STRINGS.en;
  let text = table[key] ?? STRINGS.en[key] ?? key;
  for (const [k, v] of Object.entries(vars)) text = text.replace(`{${k}}`, v);
  return text;
}

/** Colour for a 0-100 score: grey, amber, light green, green. */
export function scoreColor(score) {
  if (score == null || Number.isNaN(score)) return "var(--disabled-text-color, #9e9e9e)";
  if (score >= 70) return "var(--success-color, #2e7d32)";
  if (score >= 45) return "#7cb342";
  if (score >= 20) return "var(--warning-color, #f9a825)";
  return "var(--disabled-text-color, #9e9e9e)";
}

/** All Foraging Conditions device ids found in the entity registry. */
export function findDevices(hass) {
  const ids = new Set();
  for (const entry of Object.values(hass?.entities || {})) {
    if (entry.platform === DOMAIN && entry.device_id) ids.add(entry.device_id);
  }
  return [...ids];
}

/**
 * Map a device's entities by role, using the integration's translation keys:
 * { index: {group: id}, best: {group: id}, flush, rain_14d, frost_nights_14d, soil_temp_7d }
 */
export function discover(hass, deviceId) {
  const found = { index: {}, best: {} };
  for (const entry of Object.values(hass?.entities || {})) {
    if (entry.platform !== DOMAIN) continue;
    if (deviceId && entry.device_id !== deviceId) continue;
    const key = entry.translation_key || "";
    if (key.startsWith("index_")) found.index[key.slice(6)] = entry.entity_id;
    else if (key.startsWith("best_day_")) found.best[key.slice(9)] = entry.entity_id;
    else if (key === "next_flush") found.flush = entry.entity_id;
    else if (["rain_14d", "frost_nights_14d", "soil_temp_7d"].includes(key))
      found[key] = entry.entity_id;
  }
  return found;
}

export function flushText(lang, state) {
  if (state == null || state === "unknown" || state === "unavailable") return t(lang, "no_flush");
  const days = Number(state);
  if (Number.isNaN(days)) return t(lang, "no_flush");
  return days <= 0 ? t(lang, "flush_now") : t(lang, "flush_in", { d: days });
}

export function bestText(lang, isoDate, score, today = new Date()) {
  if (!isoDate || isoDate === "unknown" || isoDate === "unavailable") return "";
  const day = new Date(`${isoDate}T12:00:00`);
  const sameDay = day.toDateString() === today.toDateString();
  const label = sameDay
    ? t(lang, "today")
    : day.toLocaleDateString(lang || "en", { weekday: "short", day: "numeric", month: "numeric" });
  return `${t(lang, "best")}: ${label}${score != null ? ` · ${score}` : ""}`;
}

function esc(value) {
  return String(value ?? "").replace(
    /[&<>"']/g,
    (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c],
  );
}

const STYLE = `
  ha-card { padding: 16px; }
  .header { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
  .title { font-size: 1.2em; font-weight: 500; }
  .chip { font-size: 0.85em; padding: 4px 10px; border-radius: 12px;
          background: var(--secondary-background-color); white-space: nowrap; cursor: pointer; }
  .chip.on { background: rgba(46,125,50,.15); color: var(--success-color, #2e7d32); font-weight: 500; }
  .stats { display: flex; gap: 16px; margin: 8px 0 12px; color: var(--secondary-text-color);
           font-size: 0.85em; flex-wrap: wrap; }
  .stats span { cursor: pointer; }
  .row { display: grid; grid-template-columns: 28px 1fr 40px; align-items: center;
         gap: 8px; padding: 6px 0; cursor: pointer; }
  .row.off { opacity: .45; }
  .name { font-size: 0.95em; }
  .sub { font-size: 0.78em; color: var(--secondary-text-color); }
  .bar { height: 6px; border-radius: 3px; background: var(--divider-color, #e0e0e0);
         overflow: hidden; margin-top: 4px; }
  .fill { height: 100%; border-radius: 3px; }
  .score { text-align: right; font-weight: 600; font-size: 1.05em; }
  ha-icon { color: var(--state-icon-color); --mdc-icon-size: 22px; }
  .history { margin-top: 12px; }
  .history .label { font-size: 0.78em; color: var(--secondary-text-color); margin-bottom: 4px; }
  .bars { display: flex; align-items: flex-end; gap: 3px; height: 48px; }
  .day { flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: flex-end;
         height: 100%; }
  .rain { width: 100%; background: var(--info-color, #039be5); border-radius: 2px 2px 0 0;
          min-height: 1px; }
  .frost { font-size: 9px; height: 11px; line-height: 11px; color: #4fc3f7; }
  .empty { color: var(--secondary-text-color); }
`;

class ForagingConditionsCard extends HTMLElement {
  static getConfigElement() {
    return document.createElement("foraging-conditions-card-editor");
  }

  static getStubConfig(hass) {
    const [device] = findDevices(hass);
    return device ? { device_id: device } : {};
  }

  setConfig(config) {
    this._config = { show_history: true, hide_out_of_season: false, ...config };
    if (this._hass) this._render();
  }

  set hass(hass) {
    this._hass = hass;
    this._render();
  }

  getCardSize() {
    return 3 + Object.keys(discover(this._hass, this._deviceId()).index).length;
  }

  getGridOptions() {
    return { columns: 12, min_columns: 6, rows: "auto" };
  }

  _deviceId() {
    return this._config?.device_id || findDevices(this._hass)[0];
  }

  _state(entityId) {
    return entityId ? this._hass.states[entityId] : undefined;
  }

  _moreInfo(entityId) {
    if (!entityId) return;
    this.dispatchEvent(
      new CustomEvent("hass-more-info", { detail: { entityId }, bubbles: true, composed: true }),
    );
  }

  _render() {
    if (!this._config || !this._hass) return;
    if (!this.shadowRoot) this.attachShadow({ mode: "open" });
    const lang = this._hass.locale?.language || this._hass.language || "en";
    const deviceId = this._deviceId();
    const ents = discover(this._hass, deviceId);
    const device = deviceId ? this._hass.devices?.[deviceId] : undefined;
    const title = this._config.title ?? device?.name_by_user ?? device?.name ?? t(lang, "title");

    if (!deviceId || Object.keys(ents.index).length === 0) {
      this.shadowRoot.innerHTML = `<style>${STYLE}</style><ha-card>
        <div class="empty">${esc(t(lang, "no_device"))}</div></ha-card>`;
      return;
    }

    const wanted = this._config.groups?.length ? this._config.groups : GROUPS;
    const rows = wanted
      .filter((g) => ents.index[g])
      .map((g) => {
        const st = this._state(ents.index[g]);
        const score = st ? Number(st.state) : null;
        const inSeason = st?.attributes?.in_season !== false;
        if (this._config.hide_out_of_season && !inSeason) return "";
        const best = this._state(ents.best[g]);
        const name = t(lang, `group_${g}`);
        const sub = inSeason
          ? bestText(lang, best?.state, best?.attributes?.score)
          : t(lang, "out_of_season");
        const pct = Number.isFinite(score) ? Math.max(0, Math.min(100, score)) : 0;
        return `
          <div class="row ${inSeason ? "" : "off"}" data-entity="${esc(ents.index[g])}">
            <ha-icon icon="${ICONS[g] || "mdi:pine-tree"}"></ha-icon>
            <div>
              <div class="name">${esc(name)}</div>
              <div class="sub">${esc(sub)}</div>
              <div class="bar"><div class="fill" style="width:${pct}%;background:${scoreColor(score)}"></div></div>
            </div>
            <div class="score" style="color:${scoreColor(score)}">${Number.isFinite(score) ? score : "–"}</div>
          </div>`;
      })
      .join("");

    const flush = this._state(ents.flush);
    const flushOn = flush && Number(flush.state) >= 0 && Number(flush.state) <= 3;
    const rain = this._state(ents.rain_14d);
    const frost = this._state(ents.frost_nights_14d);
    const soil = this._state(ents.soil_temp_7d);
    const unit = (s) => s?.attributes?.unit_of_measurement || "";

    const stats = [
      rain && `<span data-entity="${esc(ents.rain_14d)}">${esc(t(lang, "rain_14d"))}: ${esc(rain.state)} ${esc(unit(rain))}</span>`,
      frost && `<span data-entity="${esc(ents.frost_nights_14d)}">${esc(t(lang, "frost"))}: ${esc(frost.state)} ${esc(t(lang, "nights"))}</span>`,
      soil && `<span data-entity="${esc(ents.soil_temp_7d)}">${esc(t(lang, "soil"))}: ${esc(soil.state)} ${esc(unit(soil))}</span>`,
    ]
      .filter(Boolean)
      .join("");

    let history = "";
    const daily = rain?.attributes?.daily;
    if (this._config.show_history && daily && Object.keys(daily).length) {
      const ground = frost?.attributes?.daily_ground_min || {};
      const max = Math.max(5, ...Object.values(daily).map(Number));
      const bars = Object.entries(daily)
        .map(([day, mm]) => {
          const h = Math.round((Number(mm) / max) * 36);
          const g = ground[day];
          const isFrost = g != null && Number(g) < -2;
          return `<div class="day" title="${esc(day)}: ${esc(mm)} mm${g != null ? `, ${esc(g)} °C` : ""}">
            <div class="rain" style="height:${h}px"></div>
            <div class="frost">${isFrost ? "❄" : ""}</div></div>`;
        })
        .join("");
      history = `<div class="history"><div class="label">${esc(t(lang, "history"))}</div>
        <div class="bars">${bars}</div></div>`;
    }

    this.shadowRoot.innerHTML = `<style>${STYLE}</style>
      <ha-card>
        <div class="header">
          <div class="title">${esc(title)}</div>
          ${flush ? `<div class="chip ${flushOn ? "on" : ""}" data-entity="${esc(ents.flush)}">${esc(flushText(lang, flush.state))}</div>` : ""}
        </div>
        <div class="stats">${stats}</div>
        ${rows}
        ${history}
      </ha-card>`;

    this.shadowRoot.querySelectorAll("[data-entity]").forEach((el) => {
      el.addEventListener("click", () => this._moreInfo(el.dataset.entity));
    });
  }
}

const EDITOR_SCHEMA = [
  { name: "device_id", selector: { device: { integration: DOMAIN } } },
  { name: "title", selector: { text: {} } },
  {
    name: "groups",
    selector: {
      select: {
        multiple: true,
        mode: "list",
        options: GROUPS.map((g) => ({ value: g, label: g.replace("_", " ") })),
      },
    },
  },
  { name: "show_history", selector: { boolean: {} } },
  { name: "hide_out_of_season", selector: { boolean: {} } },
];

const EDITOR_LABELS = {
  device_id: "Forest (device)",
  title: "Title",
  groups: "Groups to show (empty = all)",
  show_history: "Show rain and frost history",
  hide_out_of_season: "Hide groups that are out of season",
};

class ForagingConditionsCardEditor extends HTMLElement {
  setConfig(config) {
    this._config = config;
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    this._render();
  }

  _render() {
    if (!this._hass || !this._config) return;
    if (!this._form) {
      this._form = document.createElement("ha-form");
      this._form.computeLabel = (s) => EDITOR_LABELS[s.name] || s.name;
      this._form.addEventListener("value-changed", (ev) => {
        this.dispatchEvent(
          new CustomEvent("config-changed", {
            detail: { config: ev.detail.value },
            bubbles: true,
            composed: true,
          }),
        );
      });
      this.appendChild(this._form);
    }
    this._form.hass = this._hass;
    this._form.schema = EDITOR_SCHEMA;
    this._form.data = { show_history: true, hide_out_of_season: false, ...this._config };
  }
}

if (!customElements.get("foraging-conditions-card")) {
  customElements.define("foraging-conditions-card", ForagingConditionsCard);
  customElements.define("foraging-conditions-card-editor", ForagingConditionsCardEditor);
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: "foraging-conditions-card",
    name: "Foraging Conditions",
    description: "Mushroom and berry indexes, best days, flush countdown and rain history.",
    preview: true,
    documentationURL: "https://github.com/PilcQ/foraging-conditions-card",
  });
  console.info(
    `%c FORAGING-CONDITIONS-CARD %c ${CARD_VERSION} `,
    "color:#fff;background:#2e5e3e;font-weight:700",
    "color:#2e5e3e;background:#f0a828",
  );
}
