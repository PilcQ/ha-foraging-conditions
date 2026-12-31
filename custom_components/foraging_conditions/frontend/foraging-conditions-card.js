/**
 * Foraging Conditions Card
 * A dashboard card for the Foraging Conditions integration:
 * https://github.com/PilcQ/ha-foraging-conditions
 */

const CARD_VERSION = "0.4.2";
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

// Species-true icons, 24x24.
export const ICON_SVG = {
  // Golden chanterelle: wavy funnel cap, false gills running down a short stem.
  chanterelle: `<svg viewBox="0 0 24 24"><path d="M2.5 6.5Q5 4.6 7.6 6q2.2-1.9 4.4-.4 2.2-1.5 4.4.4 2.6-1.4 5.1.5L14.3 13l-.4 7.2q-1.9 1.6-3.8 0L9.7 13Z" fill="#E9A21A"/><path d="M2.5 6.5Q5 4.6 7.6 6q2.2-1.9 4.4-.4 2.2-1.5 4.4.4 2.6-1.4 5.1.5Q16 8.6 12 8.3 8 8.6 2.5 6.5Z" fill="#F4C04A"/><path d="M5.5 8.2 10.2 13M9 8.6l1.9 4.6M12 8.6V13m3-4.4-1.9 4.6m5.4-5-4.7 4.8" stroke="#C17A08" stroke-width=".7" fill="none" stroke-linecap="round"/></svg>`,
  // Porcini: brown bun-shaped cap, pale pores, thick club stem with a fine net.
  bolete: `<svg viewBox="0 0 24 24"><path d="M8.2 12.4q-1.9 5 .4 8.6h6.8q2.3-3.6.4-8.6Z" fill="#EBDDBF"/><path d="M9.5 15.5h5M9.2 17.5h5.6M9.6 19.4h4.8" stroke="#CDB98F" stroke-width=".5"/><path d="M1.8 11.2Q2 3 12 3t10.2 8.2Z" fill="#7A4826"/><path d="M5 6.2q2.2-2 5-2.3" stroke="#9C6640" stroke-width="1.1" fill="none" stroke-linecap="round"/><rect x="2.3" y="11" width="19.4" height="1.8" rx=".9" fill="#E3D29A"/></svg>`,
  // Funnel chanterelle: dark brown funnel with a hollow centre, yellowish stem.
  autumn_mushrooms: `<svg viewBox="0 0 24 24"><path d="M9.9 12.2 9.4 20.3q2.6 1.6 5.2 0l-.5-8.1Z" fill="#C9A23A"/><path d="M2.4 5.2Q12 9 21.6 5.2 20.4 9.6 14.6 13H9.4Q3.6 9.6 2.4 5.2Z" fill="#5B4331"/><path d="M5.5 8.4 10 12.6m-1.6-3 2.4 3.1m3.4-3.1-2.4 3.1m5.2-4.3L13.9 12.6" stroke="#8C7350" stroke-width=".6" fill="none"/><ellipse cx="12" cy="6.6" rx="3.6" ry="1.1" fill="#2E2219"/><path d="M2.4 5.2Q12 9 21.6 5.2" stroke="#3E2D20" stroke-width=".9" fill="none" stroke-linecap="round"/></svg>`,
  // Saffron milk cap: orange cap with a dip in the middle and darker rings.
  milk_cap: `<svg viewBox="0 0 24 24"><path d="M9.6 11.5 9.2 20q2.8 1.5 5.6 0l-.4-8.5Z" fill="#E7A271"/><path d="M2.3 10.5Q2.8 5 12 5t9.7 5.5Q17 12.3 12 9.5q-5 2.8-9.7 1Z" fill="#D9692C"/><path d="M5 9.3q7-4 14 0M7.6 7.8q4.4-2 8.8 0" stroke="#B04E1C" stroke-width=".7" fill="none"/><path d="M2.3 10.5Q7 12.3 12 9.5q5 2.8 9.7 1" stroke="#C25A22" stroke-width=".6" fill="none"/></svg>`,
  // Morel: tall honeycomb cap, pale hollow stem.
  morel: `<svg viewBox="0 0 24 24"><path d="M9.2 14.5 8.6 20.4q3.4 1.5 6.8 0l-.6-5.9Z" fill="#EFE3C9"/><path d="M12 2.2q5 1.6 4.8 7.4-.2 3.6-2 5.2H9.2q-1.8-1.6-2-5.2Q7 3.8 12 2.2Z" fill="#B08452"/><g fill="#5F4124"><ellipse cx="10.2" cy="5.6" rx="1" ry="1.5"/><ellipse cx="13.6" cy="5.4" rx="1" ry="1.5"/><ellipse cx="9" cy="9.3" rx="1" ry="1.6"/><ellipse cx="12" cy="8.8" rx="1" ry="1.6"/><ellipse cx="15" cy="9.3" rx="1" ry="1.6"/><ellipse cx="10.4" cy="12.8" rx="1" ry="1.3"/><ellipse cx="13.7" cy="12.8" rx="1" ry="1.3"/></g></svg>`,
  // Bilberry: dusky blue berries with a crown on top, green leaves.
  bilberry: `<svg viewBox="0 0 24 24"><path d="M14.5 4.2q5.2-1.6 7 1.6-4.6 2.3-7-1.6Z" fill="#4E8B3A"/><circle cx="8.3" cy="14.3" r="5" fill="#2B3A6E"/><circle cx="16" cy="15.8" r="4.3" fill="#233160"/><circle cx="13" cy="8.7" r="3.6" fill="#33447E"/><g fill="#7C8BC0" opacity=".55"><ellipse cx="6.6" cy="12.4" rx="1.5" ry="1"/><ellipse cx="14.6" cy="14.1" rx="1.2" ry=".8"/><ellipse cx="11.8" cy="7.4" rx="1" ry=".7"/></g><g fill="#141C3A"><circle cx="8.3" cy="14.3" r=".9"/><circle cx="16" cy="15.8" r=".8"/><circle cx="13" cy="8.7" r=".7"/></g></svg>`,
  // Lingonberry: glossy red berries in a cluster, small dark green leaves.
  lingonberry: `<svg viewBox="0 0 24 24"><ellipse cx="5.5" cy="7" rx="3.4" ry="1.8" transform="rotate(-30 5.5 7)" fill="#2F6B2C"/><ellipse cx="18.5" cy="6.5" rx="3.4" ry="1.8" transform="rotate(30 18.5 6.5)" fill="#2F6B2C"/><path d="M12 3v6M12 6l-4 5m4-5 4 5" stroke="#5A7A2A" stroke-width=".7" fill="none"/><circle cx="8" cy="14" r="3.6" fill="#C21A2E"/><circle cx="15.7" cy="14.2" r="3.6" fill="#B3142A"/><circle cx="11.8" cy="18.6" r="3.6" fill="#D0223A"/><g fill="#fff" opacity=".7"><circle cx="6.8" cy="12.7" r=".9"/><circle cx="14.6" cy="12.9" r=".9"/><circle cx="10.6" cy="17.3" r=".9"/></g></svg>`,
  // Cloudberry: amber raspberry-like berry of round drupelets, green sepals.
  cloudberry: `<svg viewBox="0 0 24 24"><path d="M12 20.5 6.5 22l2.2-3.6L4.5 17l4.6-.6m2.9 4.1 5.5 1.5-2.2-3.6 4.2-1.4-4.6-.6" fill="#4C8A3A"/><g fill="#EE9A2A" stroke="#C9741A" stroke-width=".5"><circle cx="12" cy="5.5" r="2.4"/><circle cx="9.3" cy="8.5" r="2.4"/><circle cx="14.7" cy="8.5" r="2.4"/><circle cx="7.4" cy="12" r="2.4"/><circle cx="12" cy="11" r="2.4"/><circle cx="16.6" cy="12" r="2.4"/><circle cx="9.6" cy="15.2" r="2.4"/><circle cx="14.4" cy="15.2" r="2.4"/></g><g fill="#FFD27A" opacity=".8"><circle cx="11.3" cy="4.8" r=".6"/><circle cx="8.6" cy="7.8" r=".6"/><circle cx="11.3" cy="10.3" r=".6"/></g></svg>`,
};

// Off-season scenes, shown when every group is out of season and hidden.
// The scene follows the local weather, so it fits anywhere in the world.
const SPRUCE = "M52 96 36 96 46 80 39 80 48 66 42 66 52 48 62 66 56 66 65 80 58 80 68 96Z";
const SPRUCE_SNOW =
  "M52 48 46 59 52 56 58 59ZM42 66 48 70 52 66 56 70 62 66 59 66 52 60 45 66ZM39 80 46 84 52 80 58 84 65 80 60 79 52 74 44 79Z";
const SCENES = {
  // Frost and snow: dusk, moon, snowy spruces.
  winter: { sky: ["#1B2A4A", "#4A6A96"], hill: "#DDE7F2", front: "#F4F8FC", tree: "#1F4A3A",
            snow: true, moon: true, stars: true },
  // Cool and wet, no frost: grey sky, dark spruces, brown forest floor.
  rest: { sky: ["#7D8A99", "#B9C3CC"], hill: "#6E7F5A", front: "#7A5C3E", tree: "#2D4F3C",
          rain: true },
  // Hot and dry: pale sky, sun, dry grass.
  dry: { sky: ["#8EC5E8", "#F2E2B6"], hill: "#C9B26B", front: "#D8C07A", tree: "#3F5E36",
         sun: true },
};

export function sceneKind(frostNights, soilTemp) {
  const frost = Number(frostNights);
  const soil = Number(soilTemp);
  if ((Number.isFinite(frost) && frost >= 3) || (Number.isFinite(soil) && soil < 2)) return "winter";
  if (Number.isFinite(soil) && soil >= 16) return "dry";
  return "rest";
}

export function offSeasonSvg(kind) {
  const c = SCENES[kind] || SCENES.rest;
  const tree = (x, y, k, shade) =>
    `<g transform="translate(${x} ${y}) scale(${k})"><path d="${SPRUCE}" fill="${shade || c.tree}"/>` +
    (c.snow ? `<path d="${SPRUCE_SNOW}" fill="#F4F8FC"/>` : "") +
    `<rect x="50" y="96" width="4" height="6" fill="#4A3426"/></g>`;
  const stars = c.stars
    ? `<g fill="#fff" opacity=".85">${[[40, 18], [96, 30], [150, 14], [205, 34], [300, 50], [20, 52], [120, 56]]
        .map(([x, y]) => `<circle cx="${x}" cy="${y}" r="1.1"/>`).join("")}</g>`
    : "";
  const moon = c.moon
    ? `<circle cx="262" cy="26" r="11" fill="#F3EFD8"/><circle cx="267" cy="22" r="10" fill="${c.sky[0]}"/>`
    : "";
  const sun = c.sun
    ? `<circle cx="262" cy="28" r="14" fill="#FFD54F"/><circle cx="262" cy="28" r="22" fill="#FFD54F" opacity=".25"/>`
    : "";
  const rain = c.rain
    ? `<g stroke="#E3EAF0" stroke-width="1" opacity=".6">${[20, 60, 100, 140, 180, 220, 260, 300]
        .map((x, i) => `<path d="M${x} ${10 + (i % 3) * 12}l-4 10"/>`).join("")}</g>`
    : "";
  const grass = kind === "dry"
    ? `<g stroke="#A88B3E" stroke-width="1">${[30, 85, 130, 190, 245, 290]
        .map((x) => `<path d="M${x} 108l-2-7M${x + 3} 108l1-8M${x + 6} 108l3-6"/>`).join("")}</g>`
    : "";
  const shroom = `<g transform="translate(168 86)"><path d="M3 10 2.6 4h4.8L7 10Z" fill="#C9A23A"/>` +
    `<path d="M-3 5Q5 -1 13 5Q5 7-3 5Z" fill="#E9A21A"/>` +
    (c.snow ? `<path d="M-3.5 4.6Q5 -3 13.5 4.6Q5 1.5-3.5 4.6Z" fill="#fff"/>` : "") + `</g>`;
  return `<svg viewBox="0 0 320 120" preserveAspectRatio="xMidYMid slice" role="img" aria-hidden="true">
<defs><linearGradient id="fcsky-${kind}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${c.sky[0]}"/><stop offset="1" stop-color="${c.sky[1]}"/></linearGradient></defs>
<rect width="320" height="120" fill="url(#fcsky-${kind})"/>${stars}${moon}${sun}${rain}
<path d="M0 92Q80 78 160 88T320 84V120H0Z" fill="${c.hill}"/>
${tree(150, 10, 0.65)}${tree(58, 6, 0.8)}${tree(0, 0, 1)}${tree(200, -8, 1.1)}${shroom}
<path d="M0 104Q90 96 180 102T320 100V120H0Z" fill="${c.front}"/>${grass}
</svg>`;
}

const STRINGS = {
  en: {
    title: "Foraging conditions",
    out_of_season: "Out of season",
    off_title: "All groups are out of season",
    off_rest: "The forest is resting. Next up: {next}.",
    off_winter: "Frost and snow in the forest. Next up: {next}.",
    off_dry: "Too warm and dry for now. Mushrooms return after the next rains.",
    next_spring: "morels in spring",
    next_summer: "chanterelles and berries in summer",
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
    found: "I found some!",
    found_what: "What did you find?",
    found_day: "Day",
    yesterday: "yesterday",
    close: "Close",
    found_saved: "{name} saved, {day}",
    found_exists: "{name} was already saved, {day}",
    undo: "Undo",
    found_latest: "Latest finds",
    remove: "Remove",
    found_error: "Saving failed: {error}",
    own_finds: "own finds",
  },
  fi: {
    title: "Keräilyolosuhteet",
    out_of_season: "Ei kautta",
    off_title: "Kaikki lajit ovat kauden ulkopuolella",
    off_rest: "Metsä lepää. Seuraavaksi: {next}.",
    off_winter: "Metsässä on routaa ja lunta. Seuraavaksi: {next}.",
    off_dry: "Liian lämmintä ja kuivaa. Sienet palaavat seuraavien sateiden jälkeen.",
    next_spring: "huhtasienet keväällä",
    next_summer: "kantarellit ja marjat kesällä",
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
    found: "Löysin!",
    found_what: "Mitä löysit?",
    found_day: "Päivä",
    yesterday: "eilen",
    close: "Sulje",
    found_saved: "{name} tallennettu, {day}",
    found_exists: "{name} oli jo tallennettu, {day}",
    undo: "Kumoa",
    found_latest: "Viimeisimmät löydöt",
    remove: "Poista",
    found_error: "Tallennus ei onnistunut: {error}",
    own_finds: "omat löydöt",
  },
  sv: {
    title: "Plockförhållanden",
    out_of_season: "Utanför säsong",
    off_title: "Alla grupper är utanför säsong",
    off_rest: "Skogen vilar. Härnäst: {next}.",
    off_winter: "Frost och snö i skogen. Härnäst: {next}.",
    off_dry: "För varmt och torrt just nu. Svampen kommer tillbaka efter nästa regn.",
    next_spring: "murklor på våren",
    next_summer: "kantareller och bär på sommaren",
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
    found: "Jag hittade!",
    found_what: "Vad hittade du?",
    found_day: "Dag",
    yesterday: "i går",
    close: "Stäng",
    found_saved: "{name} sparad, {day}",
    found_exists: "{name} var redan sparad, {day}",
    undo: "Ångra",
    found_latest: "Senaste fynden",
    remove: "Ta bort",
    found_error: "Det gick inte att spara: {error}",
    own_finds: "egna fynd",
  },
  de: {
    title: "Sammelbedingungen",
    out_of_season: "Keine Saison",
    off_title: "Alle Gruppen haben keine Saison",
    off_rest: "Der Wald ruht. Als Nächstes: {next}.",
    off_winter: "Frost und Schnee im Wald. Als Nächstes: {next}.",
    off_dry: "Zu warm und trocken. Pilze kommen nach dem nächsten Regen zurück.",
    next_spring: "Morcheln im Frühling",
    next_summer: "Pfifferlinge und Beeren im Sommer",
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
    found: "Gefunden!",
    found_what: "Was hast du gefunden?",
    found_day: "Tag",
    yesterday: "gestern",
    close: "Schließen",
    found_saved: "{name} gespeichert, {day}",
    found_exists: "{name} war schon gespeichert, {day}",
    undo: "Rückgängig",
    found_latest: "Letzte Funde",
    remove: "Entfernen",
    found_error: "Speichern fehlgeschlagen: {error}",
    own_finds: "eigene Funde",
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

export function bestText(lang, isoDate, score, today = new Date(), hass = undefined) {
  if (!isoDate || isoDate === "unknown" || isoDate === "unavailable") return "";
  const day = new Date(`${isoDate}T12:00:00`);
  const sameDay = day.toDateString() === today.toDateString();
  const label = sameDay
    ? t(lang, "today")
    : formatDay(hass ?? { language: lang }, isoDate, true);
  return `${t(lang, "best")}: ${label}${score != null ? ` · ${score}` : ""}`;
}

// The user's number format setting in Home Assistant; "language" uses the language itself.
const NUMBER_LOCALES = {
  comma_decimal: ["en-US"],
  decimal_comma: ["de"],
  space_comma: ["fr"],
  quote_decimal: ["de-CH"],
  none: ["en-US"],
  system: undefined,
};

/** A number in the user's own format; anything else, such as "unavailable", as it is. */
export function formatNumber(hass, value) {
  const number = Number(value);
  if (value == null || value === "" || !Number.isFinite(number)) return String(value ?? "");
  const format = hass?.locale?.number_format;
  const locales =
    format in NUMBER_LOCALES ? NUMBER_LOCALES[format] : hass?.locale?.language || hass?.language || "en";
  return new Intl.NumberFormat(locales, {
    maximumFractionDigits: 2,
    useGrouping: format !== "none",
  }).format(number);
}

/** ISO date in Home Assistant's own time zone, because the integration counts days in it. */
export function isoDay(hass, date = new Date()) {
  const timeZone = hass?.config?.time_zone;
  const parts = new Intl.DateTimeFormat("en-US", {
    timeZone, year: "numeric", month: "2-digit", day: "2-digit",
  }).formatToParts(date);
  const get = (type) => parts.find((p) => p.type === type).value;
  return `${get("year")}-${get("month")}-${get("day")}`;
}

/** ISO date moved by whole days. */
export function shiftDay(iso, days) {
  const date = new Date(`${iso}T12:00:00Z`);
  date.setUTCDate(date.getUTCDate() + days);
  return date.toISOString().slice(0, 10);
}

/** A date in the format the user chose in Home Assistant. Short: weekday and no year. */
export function formatDay(hass, iso, short = false) {
  const date = new Date(`${iso}T12:00:00Z`);
  const format = hass?.locale?.date_format;
  const lang = format === "system" ? undefined : hass?.locale?.language || hass?.language || "en";
  const formatter = new Intl.DateTimeFormat(lang, {
    timeZone: "UTC", month: "numeric", day: "numeric",
    ...(short ? { weekday: "short" } : { year: "numeric" }),
  });
  const order = { DMY: ["day", "month", "year"], MDY: ["month", "day", "year"], YMD: ["year", "month", "day"] }[format];
  if (!order) return formatter.format(date);
  const parts = formatter.formatToParts(date);
  const value = (type) => parts.find((p) => p.type === type)?.value;
  // The separator is the text right after the first number.
  const first = parts.findIndex((p) => p.type === "day" || p.type === "month" || p.type === "year");
  const separator = parts[first + 1]?.value.trim() || "/";
  const day = order.map(value).filter(Boolean).join(separator);
  return short ? `${value("weekday")} ${day}` : day;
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
  .row { display: grid; grid-template-columns: 30px 1fr 40px; align-items: center;
         gap: 8px; padding: 6px 0; cursor: pointer; }
  .row.off { opacity: .45; }
  .name { font-size: 0.95em; }
  .sub { font-size: 0.78em; color: var(--secondary-text-color); }
  .bar { height: 6px; border-radius: 3px; background: var(--divider-color, #e0e0e0);
         overflow: hidden; margin-top: 4px; }
  .fill { height: 100%; border-radius: 3px; }
  .score { text-align: right; font-weight: 600; font-size: 1.05em; }
  .icon { display: flex; width: 28px; height: 28px; }
  .icon svg { width: 28px; height: 28px; }
  .history { margin-top: 12px; }
  .history .label { font-size: 0.78em; color: var(--secondary-text-color); margin-bottom: 4px; }
  .bars { display: flex; align-items: flex-end; gap: 3px; height: 48px; }
  .day { flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: flex-end;
         height: 100%; }
  .rain { width: 100%; background: var(--info-color, #039be5); border-radius: 2px 2px 0 0;
          min-height: 1px; }
  .frost { font-size: 9px; height: 11px; line-height: 11px; color: #4fc3f7; }
  .empty { color: var(--secondary-text-color); }
  .offseason { border-radius: 12px; overflow: hidden; margin: 4px 0; }
  .offseason svg { display: block; width: 100%; height: 120px; }
  .offseason.msg { padding: 10px 2px 2px; }
  .offseason.msg b { display: block; font-weight: 500; }
  .finds { margin-top: 12px; }
  .finds[hidden] { display: none; }
  .finds button { font: inherit; color: inherit; cursor: pointer; background: none; border: 0; }
  .finds .open { width: 100%; min-height: 44px; border-radius: 12px; font-weight: 500;
                 background: rgba(46,125,50,.15); color: var(--success-color, #2e7d32); }
  .finds .panel { border-top: 1px solid var(--divider-color, #e0e0e0); padding-top: 12px; }
  .finds .top { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
  .finds .top b { font-weight: 500; }
  .finds .link { min-height: 44px; min-width: 44px; padding: 0 8px; color: var(--primary-color, #03a9f4); }
  .finds label { display: flex; align-items: center; gap: 8px; margin: 4px 0 10px;
                 color: var(--secondary-text-color); font-size: 0.9em; }
  .finds select { font: inherit; min-height: 44px; flex: 1; padding: 0 8px; border-radius: 8px;
                  color: var(--primary-text-color); border: 1px solid var(--divider-color, #e0e0e0);
                  background: var(--card-background-color, #fff); }
  .finds .species { display: grid; grid-template-columns: repeat(auto-fill, minmax(84px, 1fr)); gap: 8px; }
  .finds .species button { display: flex; flex-direction: column; align-items: center; gap: 4px;
                           padding: 10px 4px; border-radius: 12px; font-size: 0.8em;
                           overflow-wrap: anywhere; background: var(--secondary-background-color); }
  .finds .species button[aria-disabled="true"] { opacity: .5; cursor: default; }
  .finds button:focus-visible, .finds select:focus-visible {
    outline: 2px solid var(--primary-color, #03a9f4); outline-offset: 2px; }
  .finds .status { display: flex; align-items: center; justify-content: space-between; gap: 8px;
                   min-height: 24px; margin-top: 8px; font-size: 0.9em; }
  .finds .status.error { color: var(--error-color, #db4437); }
  .finds .label { font-size: 0.78em; color: var(--secondary-text-color); margin-top: 8px; }
  .finds .find { display: flex; align-items: center; gap: 8px; font-size: 0.9em; }
  .finds .find .icon, .finds .find .icon svg { width: 22px; height: 22px; }
  .finds .find span:nth-child(2) { flex: 1; }
  .offseason.msg span { font-size: 0.85em; color: var(--secondary-text-color); }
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
    this._config = { show_history: true, hide_out_of_season: false, show_find_button: true, ...config };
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
    if (!this.shadowRoot) {
      // Sensor updates redraw only .main. The find panel stays untouched beside it,
      // so an update never closes an open day list.
      this.attachShadow({ mode: "open" });
      this.shadowRoot.innerHTML = `<style>${STYLE}</style>
        <ha-card><div class="main"></div><div class="finds"></div></ha-card>`;
    }
    const main = this.shadowRoot.querySelector(".main");
    const lang = this._hass.locale?.language || this._hass.language || "en";
    const deviceId = this._deviceId();
    const ents = discover(this._hass, deviceId);
    const device = deviceId ? this._hass.devices?.[deviceId] : undefined;
    const title = this._config.title ?? device?.name_by_user ?? device?.name ?? t(lang, "title");

    if (!deviceId || Object.keys(ents.index).length === 0) {
      main.innerHTML = `<div class="empty">${esc(t(lang, "no_device"))}</div>`;
      this._updateFinds(lang, undefined, []);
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
        const change = score - Number(st?.attributes?.base_score ?? score);
        const own = inSeason && change ? ` · ${t(lang, "own_finds")} ${change > 0 ? "+" : ""}${change}` : "";
        const sub = inSeason
          ? bestText(lang, best?.state, best?.attributes?.score, new Date(), this._hass) + own
          : t(lang, "out_of_season");
        const pct = Number.isFinite(score) ? Math.max(0, Math.min(100, score)) : 0;
        return `
          <div class="row ${inSeason ? "" : "off"}" data-entity="${esc(ents.index[g])}">
            <span class="icon" aria-hidden="true">${ICON_SVG[g] || ""}</span>
            <div>
              <div class="name">${esc(name)}</div>
              <div class="sub">${esc(sub)}</div>
              <div class="bar"><div class="fill" style="width:${pct}%;background:${scoreColor(score)}"></div></div>
            </div>
            <div class="score" style="color:${scoreColor(score)}">${Number.isFinite(score) ? score : "–"}</div>
          </div>`;
      })
      .join("");

    let body = rows;
    const shown = wanted.filter((g) => ents.index[g]);
    if (!rows.trim() && shown.length) {
      // Everything is hidden as out of season: show a winter scene instead of an empty card.
      const kind = sceneKind(
        this._state(ents.frost_nights_14d)?.state,
        this._state(ents.soil_temp_7d)?.state,
      );
      const next = t(lang, shown.includes("morel") ? "next_spring" : "next_summer");
      body = `<div class="offseason scene-${kind}">${offSeasonSvg(kind)}</div>
        <div class="offseason msg"><b>${esc(t(lang, "off_title"))}</b>
        <span>${esc(t(lang, `off_${kind}`, { next }))}</span></div>`;
    }

    const flush = this._state(ents.flush);
    const flushOn = flush && Number(flush.state) >= 0 && Number(flush.state) <= 3;
    const rain = this._state(ents.rain_14d);
    const frost = this._state(ents.frost_nights_14d);
    const soil = this._state(ents.soil_temp_7d);
    const unit = (s) => s?.attributes?.unit_of_measurement || "";

    const stats = [
      rain && `<span data-entity="${esc(ents.rain_14d)}">${esc(t(lang, "rain_14d"))}: ${esc(formatNumber(this._hass, rain.state))} ${esc(unit(rain))}</span>`,
      frost && `<span data-entity="${esc(ents.frost_nights_14d)}">${esc(t(lang, "frost"))}: ${esc(frost.state)} ${esc(t(lang, "nights"))}</span>`,
      soil && `<span data-entity="${esc(ents.soil_temp_7d)}">${esc(t(lang, "soil"))}: ${esc(formatNumber(this._hass, soil.state))} ${esc(unit(soil))}</span>`,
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
          return `<div class="day" title="${esc(formatDay(this._hass, day))}: ${esc(formatNumber(this._hass, mm))} mm${g != null ? `, ${esc(formatNumber(this._hass, g))} °C` : ""}">
            <div class="rain" style="height:${h}px"></div>
            <div class="frost">${isFrost ? "❄" : ""}</div></div>`;
        })
        .join("");
      history = `<div class="history"><div class="label">${esc(t(lang, "history"))}</div>
        <div class="bars">${bars}</div></div>`;
    }

    main.innerHTML = `
        <div class="header">
          <div class="title">${esc(title)}</div>
          ${flush ? `<div class="chip ${flushOn ? "on" : ""}" data-entity="${esc(ents.flush)}">${esc(flushText(lang, flush.state))}</div>` : ""}
        </div>
        <div class="stats">${stats}</div>
        ${body}
        ${history}`;
    this._updateFinds(lang, deviceId, wanted.filter((g) => ents.index[g]));

    main.querySelectorAll("[data-entity]").forEach((el) => {
      el.addEventListener("click", () => this._moreInfo(el.dataset.entity));
    });
  }

  /** Draw the find panel only when something it depends on has changed. */
  _updateFinds(lang, deviceId, groups) {
    const supported = Boolean(this._hass.services?.[DOMAIN]?.log_find);
    const show = Boolean(deviceId) && this._config.show_find_button && supported;
    const key = JSON.stringify([show, lang, deviceId, groups, this._hass.locale?.date_format]);
    if (this._findsKey === key) return;
    if (!show || this._findsDevice !== deviceId) this._panel = { open: false };
    this._findsKey = key;
    this._findsDevice = deviceId;
    this._findsGroups = groups;
    this._finds = this.shadowRoot.querySelector(".finds");
    this._finds.hidden = !show;
    if (show) this._renderFinds();
    else this._finds.innerHTML = "";
  }

  _call(service, data, response) {
    return this._hass.callWS({
      type: "call_service",
      domain: DOMAIN,
      service,
      service_data: { device_id: this._findsDevice, ...data },
      ...(response ? { return_response: true } : {}),
    });
  }

  _dayLabel(iso) {
    const lang = this._hass.locale?.language || this._hass.language || "en";
    const today = isoDay(this._hass);
    const day = formatDay(this._hass, iso);
    if (iso === today) return `${t(lang, "today")} ${day}`;
    if (iso === shiftDay(today, -1)) return `${t(lang, "yesterday")} ${day}`;
    return day;
  }

  async _loadFinds() {
    const device = this._findsDevice;
    try {
      const result = await this._call("get_finds", {}, true);
      if (device === this._findsDevice) this._panel.latest = (result?.response?.finds || []).slice(0, 5);
    } catch (err) {
      this._panel.latest = [];
    }
  }

  async _change(action) {
    if (this._panel.busy) return;
    const panel = this._panel;
    panel.busy = true;
    this._renderFinds();
    try {
      panel.status = await action();
      await this._loadFinds();
    } catch (err) {
      panel.status = { error: err?.message || String(err) };
    }
    panel.busy = false;
    this._renderFinds();
  }

  _saveFind(group) {
    const { day } = this._panel;
    return this._change(async () => {
      const { response } = await this._call("log_find", { group, date: day }, true);
      return { group, day, created: response.created, id: response.find.id };
    });
  }

  _removeFind(id) {
    return this._change(async () => {
      await this._call("remove_find", { find_id: id });
      return undefined;
    });
  }

  /** Redraw, and give the keyboard focus back to the same button. */
  _renderFinds() {
    const active = this.shadowRoot.activeElement;
    const inside = active && this._finds.contains(active);
    this._drawFinds();
    if (!inside) return;
    const group = active.dataset.group;
    const same = group && this._finds.querySelector(`[data-group="${group}"]`);
    (same || this._finds.querySelector(".close, .open"))?.focus();
  }

  _drawFinds() {
    const lang = this._hass.locale?.language || this._hass.language || "en";
    const root = this._finds;
    const panel = this._panel;
    const text = (key, vars) => esc(t(lang, key, vars));
    if (!panel.open) {
      root.innerHTML = `<button type="button" class="open">${text("found")}</button>`;
      root.querySelector(".open").addEventListener("click", async () => {
        this._panel = { open: true, day: isoDay(this._hass) };
        this._renderFinds();
        await this._loadFinds();
        this._renderFinds();
      });
      return;
    }

    const today = isoDay(this._hass);
    const { day } = panel;
    const days = Array.from({ length: 31 }, (_, i) => shiftDay(today, -i));
    const status = panel.status;
    let message = "";
    if (status?.error) message = text("found_error", { error: status.error });
    else if (status) {
      message = text(status.created ? "found_saved" : "found_exists", {
        name: t(lang, `group_${status.group}`),
        day: formatDay(this._hass, status.day),
      });
    }
    const latest = (panel.latest || [])
      .map(
        (f) => `<div class="find"><span class="icon" aria-hidden="true">${ICON_SVG[f.group] || ""}</span>
          <span>${text(`group_${f.group}`)} · ${esc(formatDay(this._hass, f.date))}</span>
          <button type="button" class="link remove" data-find="${esc(f.id)}" aria-label="${text("remove")}: ${text(`group_${f.group}`)} ${esc(formatDay(this._hass, f.date))}">${text("remove")}</button></div>`,
      )
      .join("");

    root.innerHTML = `<div class="panel">
      <div class="top"><b>${text("found_what")}</b>
        <button type="button" class="link close">${text("close")}</button></div>
      <label>${text("found_day")}<select>${days
        .map((d) => `<option value="${d}"${d === day ? " selected" : ""}>${esc(this._dayLabel(d))}</option>`)
        .join("")}</select></label>
      <div class="species">${this._findsGroups
        .map(
          (g) => `<button type="button" data-group="${esc(g)}"${panel.busy ? ' aria-disabled="true"' : ""}>
            <span class="icon" aria-hidden="true">${ICON_SVG[g] || ""}</span>${text(`group_${g}`)}</button>`,
        )
        .join("")}</div>
      <div class="status${status?.error ? " error" : ""}" role="status"><span>${message}</span>${
        status?.created ? `<button type="button" class="link undo">${text("undo")}</button>` : ""
      }</div>
      ${latest ? `<div class="label">${text("found_latest")}</div>${latest}` : ""}
    </div>`;

    root.querySelector("select").addEventListener("change", (ev) => {
      panel.day = ev.target.value;
    });
    root.querySelector(".close").addEventListener("click", () => {
      this._panel = { open: false };
      this._renderFinds();
    });
    root.querySelectorAll("[data-group]").forEach((el) =>
      el.addEventListener("click", () => this._saveFind(el.dataset.group)),
    );
    root.querySelector(".undo")?.addEventListener("click", () => this._removeFind(status.id));
    root.querySelectorAll("[data-find]").forEach((el) =>
      el.addEventListener("click", () => this._removeFind(el.dataset.find)),
    );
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
  { name: "show_find_button", selector: { boolean: {} } },
];

const EDITOR_LABELS = {
  en: {
    device_id: "Forest (device)",
    title: "Title",
    groups: "Groups to show (empty = all)",
    show_history: "Show rain and frost history",
    hide_out_of_season: "Hide groups that are out of season",
    show_find_button: "Show the \"I found some!\" button",
  },
  fi: {
    device_id: "Metsä (laite)",
    title: "Otsikko",
    groups: "Näytettävät lajit (tyhjä = kaikki)",
    show_history: "Näytä sade- ja hallahistoria",
    hide_out_of_season: "Piilota lajit, joiden kausi ei ole käynnissä",
    show_find_button: "Näytä Löysin!-painike",
  },
  sv: {
    device_id: "Skog (enhet)",
    title: "Rubrik",
    groups: "Grupper att visa (tom = alla)",
    show_history: "Visa regn- och frosthistorik",
    hide_out_of_season: "Dölj grupper som är utanför säsong",
    show_find_button: "Visa knappen \"Jag hittade!\"",
  },
  de: {
    device_id: "Wald (Gerät)",
    title: "Titel",
    groups: "Angezeigte Gruppen (leer = alle)",
    show_history: "Regen- und Frostverlauf anzeigen",
    hide_out_of_season: "Gruppen ohne Saison ausblenden",
    show_find_button: "Schaltfläche \"Gefunden!\" anzeigen",
  },
};

export function editorLabel(lang, name) {
  const base = (lang || "en").split("-")[0];
  return EDITOR_LABELS[base]?.[name] || EDITOR_LABELS.en[name] || name;
}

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
      this._form.computeLabel = (s) =>
        editorLabel(this._hass?.locale?.language || this._hass?.language, s.name);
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
    this._form.data = { show_history: true, hide_out_of_season: false, show_find_button: true, ...this._config };
  }
}

const registerCard = () => {
  if (customElements.get("foraging-conditions-card")) return;
  customElements.define("foraging-conditions-card", ForagingConditionsCard);
  customElements.define("foraging-conditions-card-editor", ForagingConditionsCardEditor);
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: "foraging-conditions-card",
    name: "Foraging Conditions",
    description: "Mushroom and berry indexes, best days, flush countdown and rain history.",
    preview: true,
    documentationURL: "https://github.com/PilcQ/ha-foraging-conditions",
  });
  console.info(
    `%c FORAGING-CONDITIONS-CARD %c ${CARD_VERSION} `,
    "color:#fff;background:#2e5e3e;font-weight:700",
    "color:#2e5e3e;background:#f0a828",
  );
};

// Home Assistant swaps window.customElements for its own registry while it starts, and a
// card defined before that is lost ("Custom element doesn't exist"). So wait for the app.
if (document.querySelector("home-assistant") && !customElements.get("home-assistant")) {
  customElements.whenDefined("home-assistant").then(registerCard);
} else {
  registerCard();
}
