/**
 * Foraging Conditions Card
 * A dashboard card for the Foraging Conditions integration:
 * https://github.com/PilcQ/ha-foraging-conditions
 */

const CARD_VERSION = "0.6.0";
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

/** What comes next after an off-season: morels, or in early summer the rest. */
export function nextSeason(groups, month, latitude) {
  const north = latitude < 0 ? ((month + 5) % 12) + 1 : month;
  return groups.includes("morel") && north !== 6 && north !== 7 ? "next_spring" : "next_summer";
}

/** The top of the rain chart: a round number that fits the wettest day. */
export function rainScale(values) {
  const max = Math.max(...values.map(Number).filter(Number.isFinite), 0);
  return [5, 10, 20, 30, 40, 50, 75, 100, 150, 200, 300, 500].find((v) => v >= max) ?? Math.ceil(max);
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
    off_winter: "The forest is in its winter rest. Next up: {next}.",
    off_dry: "Too warm and dry for now. Mushrooms return after the next rains.",
    next_spring: "morels in spring",
    next_summer: "chanterelles and berries in summer",
    best: "Best",
    today: "today",
    flush_now: "Mushroom flush now",
    flush_in: "Mushroom flush in {d} d",
    no_flush: "No mushroom flush in sight",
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
    day_good: "Good day",
    day_fair: "Fair day",
    day_poor: "Poor day",
    day_none: "Not worth a trip today",
    day_later: "Better: {day}, {name} {score}",
    show_groups: "Show groups",
    hide_groups: "Hide groups",
    stale: "Latest weather data: {day}",
    ground: "ground",
    index_changed: "Index {a} → {b}",
    index_same: "Index unchanged",
    index_none: "does not affect the index",
    day_off: "Nothing is in season now",
    no_good_day: "No good day this week",
    weakest: "Weakest: {name}",
    all_good: "Everything looks good",
    history_link: "History",
    lvl_good: "good",
    lvl_fair: "fair",
    lvl_poor: "poor",
    off_why: "Out of season. The score stays at 0 until the season starts.",
    f_rain: "Rain, {d} d",
    f_air_temp: "Air temperature, {d} d",
    f_drought: "Days since proper rain",
    f_frost_nights: "Ground frost nights, {d} d",
    f_season: "Time of year",
    f_freezing_degree_days: "Winter frost so far",
    f_degree_days: "Ripeness (warmth so far)",
    f_hot_days: "Hot days, {d} d",
    f_flowering_frost_nights: "Frost nights at flowering",
    note_shock: "A cool spell 7–14 days ago helps",
    note_frost: "The first frost has sweetened the berries",
  },
  fi: {
    title: "Keräilyolosuhteet",
    out_of_season: "Ei kautta",
    off_title: "Kaikki lajit ovat kauden ulkopuolella",
    off_rest: "Metsä lepää. Seuraavaksi: {next}.",
    off_winter: "Metsä on talvilevossa. Seuraavaksi: {next}.",
    off_dry: "Liian lämmintä ja kuivaa. Sienet palaavat seuraavien sateiden jälkeen.",
    next_spring: "huhtasienet keväällä",
    next_summer: "kantarellit ja marjat kesällä",
    best: "Paras",
    today: "tänään",
    flush_now: "Sienisato nyt",
    flush_in: "Sienisato {d} vrk päästä",
    no_flush: "Ei sienisatoa näköpiirissä",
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
    day_good: "Hyvä päivä",
    day_fair: "Kohtalainen päivä",
    day_poor: "Heikko päivä",
    day_none: "Tänään ei kannata lähteä",
    day_later: "Parempi: {day}, {name} {score}",
    show_groups: "Näytä lajit",
    hide_groups: "Piilota lajit",
    stale: "Viimeisimmät säätiedot: {day}",
    ground: "maan pinta",
    index_changed: "Indeksi {a} → {b}",
    index_same: "Indeksi ei muuttunut",
    index_none: "ei vaikuta indeksiin",
    day_off: "Mikään laji ei ole nyt kaudella",
    no_good_day: "Ei hyvää päivää viikkoon",
    weakest: "Heikoin: {name}",
    all_good: "Kaikki on kohdallaan",
    history_link: "Historia",
    lvl_good: "hyvä",
    lvl_fair: "kohtalainen",
    lvl_poor: "heikko",
    off_why: "Ei kautta. Pisteet pysyvät nollassa, kunnes kausi alkaa.",
    f_rain: "Sade, {d} vrk",
    f_air_temp: "Ilman lämpötila, {d} vrk",
    f_drought: "Päiviä kunnon sateesta",
    f_frost_nights: "Hallaöitä, {d} vrk",
    f_season: "Vuodenaika",
    f_freezing_degree_days: "Talven pakkaset tähän asti",
    f_degree_days: "Kypsyys (kertynyt lämpö)",
    f_hot_days: "Hellepäiviä, {d} vrk",
    f_flowering_frost_nights: "Hallaöitä kukinnan aikaan",
    note_shock: "Viileä jakso 7–14 päivää sitten auttaa",
    note_frost: "Ensimmäinen halla on makeuttanut marjat",
  },
  sv: {
    title: "Plockförhållanden",
    out_of_season: "Utanför säsong",
    off_title: "Alla grupper är utanför säsong",
    off_rest: "Skogen vilar. Härnäst: {next}.",
    off_winter: "Skogen har vintervila. Härnäst: {next}.",
    off_dry: "För varmt och torrt just nu. Svampen kommer tillbaka efter nästa regn.",
    next_spring: "murklor på våren",
    next_summer: "kantareller och bär på sommaren",
    best: "Bäst",
    today: "i dag",
    flush_now: "Svampskörd nu",
    flush_in: "Svampskörd om {d} d",
    no_flush: "Ingen svampskörd i sikte",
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
    day_good: "Bra dag",
    day_fair: "Hygglig dag",
    day_poor: "Svag dag",
    day_none: "Inte värt en tur i dag",
    day_later: "Bättre: {day}, {name} {score}",
    show_groups: "Visa grupper",
    hide_groups: "Dölj grupper",
    stale: "Senaste väderdata: {day}",
    ground: "markytan",
    index_changed: "Index {a} → {b}",
    index_same: "Indexet ändrades inte",
    index_none: "påverkar inte indexet",
    day_off: "Inget är i säsong nu",
    no_good_day: "Ingen bra dag den här veckan",
    weakest: "Svagast: {name}",
    all_good: "Allt ser bra ut",
    history_link: "Historik",
    lvl_good: "bra",
    lvl_fair: "hyggligt",
    lvl_poor: "svagt",
    off_why: "Utanför säsong. Poängen är 0 tills säsongen börjar.",
    f_rain: "Regn, {d} d",
    f_air_temp: "Lufttemperatur, {d} d",
    f_drought: "Dagar sedan ordentligt regn",
    f_frost_nights: "Nätter med markfrost, {d} d",
    f_season: "Tid på året",
    f_freezing_degree_days: "Vinterns kyla hittills",
    f_degree_days: "Mognad (samlad värme)",
    f_hot_days: "Heta dagar, {d} d",
    f_flowering_frost_nights: "Frostnätter under blomningen",
    note_shock: "En sval period för 7–14 dagar sedan hjälper",
    note_frost: "Den första frosten har gjort bären sötare",
  },
  de: {
    title: "Sammelbedingungen",
    out_of_season: "Keine Saison",
    off_title: "Alle Gruppen haben keine Saison",
    off_rest: "Der Wald ruht. Als Nächstes: {next}.",
    off_winter: "Der Wald hält Winterruhe. Als Nächstes: {next}.",
    off_dry: "Zu warm und trocken. Pilze kommen nach dem nächsten Regen zurück.",
    next_spring: "Morcheln im Frühling",
    next_summer: "Pfifferlinge und Beeren im Sommer",
    best: "Bester Tag",
    today: "heute",
    flush_now: "Pilzschub jetzt",
    flush_in: "Pilzschub in {d} T.",
    no_flush: "Kein Pilzschub in Sicht",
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
    day_good: "Guter Tag",
    day_fair: "Mäßiger Tag",
    day_poor: "Schwacher Tag",
    day_none: "Heute lohnt es sich nicht",
    day_later: "Besser: {day}, {name} {score}",
    show_groups: "Gruppen anzeigen",
    hide_groups: "Gruppen ausblenden",
    stale: "Letzte Wetterdaten: {day}",
    ground: "Boden",
    index_changed: "Index {a} → {b}",
    index_same: "Index unverändert",
    index_none: "wirkt nicht auf den Index",
    day_off: "Zurzeit hat nichts Saison",
    no_good_day: "Kein guter Tag in dieser Woche",
    weakest: "Am schwächsten: {name}",
    all_good: "Alles sieht gut aus",
    history_link: "Verlauf",
    lvl_good: "gut",
    lvl_fair: "mäßig",
    lvl_poor: "schwach",
    off_why: "Keine Saison. Der Wert bleibt bei 0, bis die Saison beginnt.",
    f_rain: "Regen, {d} T.",
    f_air_temp: "Lufttemperatur, {d} T.",
    f_drought: "Tage seit kräftigem Regen",
    f_frost_nights: "Nächte mit Bodenfrost, {d} T.",
    f_season: "Jahreszeit",
    f_freezing_degree_days: "Winterkälte bisher",
    f_degree_days: "Reife (gesammelte Wärme)",
    f_hot_days: "Heiße Tage, {d} T.",
    f_flowering_frost_nights: "Frostnächte zur Blütezeit",
    note_shock: "Eine kühle Phase vor 7–14 Tagen hilft",
    note_frost: "Der erste Frost hat die Beeren süßer gemacht",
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

/** Score as a level: "good" from 70, "fair" from 45, "poor" from 20, otherwise "none". */
export function scoreLevel(score) {
  if (score >= 70) return "good";
  if (score >= 45) return "fair";
  return score >= 20 ? "poor" : "none";
}

/** What a score attribute of the integration says: "42.0 mm (1.00)" and its name "rain_26d". */
export function parseFactor(name, text) {
  const match = /^(unknown|-?[\d.]+)\s*(.*?)\s*\((\d+(?:\.\d+)?)\)$/.exec(String(text ?? ""));
  if (!match) return undefined;
  const [, base, days] = /^(.*?)(?:_(\d+)d)?$/.exec(name);
  if (!(`f_${base}` in STRINGS.en)) return undefined;
  return {
    base,
    days,
    value: match[1] === "unknown" ? null : Number(match[1]),
    unit: match[2],
    score: Number(match[3]),
  };
}

// Shown without the number: a day of the year or a frost sum says nothing to the reader.
const NO_VALUE = ["season", "freezing_degree_days", "degree_days"];

const NOTES = {
  "cold-shock trigger 7-14 days ago": "note_shock",
  "first frost has sweetened the berries": "note_frost",
};

const MUSHROOMS = ["chanterelle", "bolete", "autumn_mushrooms", "milk_cap", "morel"];

// The weather is fetched every 3 hours; older than this is worth a mention.
const STALE_HOURS = 12;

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
  if (score != null && scoreLevel(score) === "none") return t(lang, "no_good_day");
  if (!isoDate || isoDate === "unknown" || isoDate === "unavailable") return "";
  const label = isoDate === isoDay(hass, today)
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
  .header { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px; }
  .title { font-size: 1.2em; font-weight: 500; }
  .chip { font-size: 0.85em; padding: 4px 10px; border-radius: 12px;
          background: var(--secondary-background-color); white-space: nowrap; cursor: pointer; }
  .chip.on { background: rgba(46,125,50,.15); color: color-mix(in srgb, var(--success-color, #2e7d32) 50%, var(--primary-text-color, #212121)); font-weight: 500; }
  .stats { display: flex; gap: 4px 16px; margin: 8px 0 12px; color: var(--secondary-text-color);
           font-size: 0.85em; flex-wrap: wrap; }
  .stats span { cursor: pointer; }
  .verdict { margin-top: 8px; font-size: 1.05em; font-weight: 500; }
  .verdict span { display: block; font-size: 0.85em; font-weight: 400; color: var(--secondary-text-color); }
  .row { display: grid; grid-template-columns: 30px 1fr 40px; align-items: center; width: 100%;
         gap: 8px; padding: 6px 0; cursor: pointer; box-sizing: border-box;
         font: inherit; color: inherit; text-align: start; background: none; border: 0; }
  .row > span { display: block; }
  .row > .icon { display: flex; }
  .row .name, .row .sub, .row .bar, .row .fill { display: block; }
  .row.off .icon, .row.off .bar { opacity: .45; }
  .row.off .name { color: var(--secondary-text-color); }
  .row:focus-visible, .why button:focus-visible {
    outline: 2px solid var(--primary-color, #03a9f4); outline-offset: 2px; border-radius: 4px; }
  /* Half text colour: readable on the card whatever the theme's own greens and ambers are. */
  .good { --level: var(--success-color, #2e7d32); }
  .fair { --level: #7cb342; }
  .poor { --level: var(--warning-color, #f9a825); }
  .good, .fair, .poor { color: color-mix(in srgb, var(--level) 50%, var(--primary-text-color, #212121)); }
  .none { color: var(--secondary-text-color); }
  .why { margin: 2px 0 10px 38px; padding: 10px 12px; border-radius: 8px; font-size: 0.9em;
         background: var(--secondary-background-color); }
  .why p { margin: 0 0 6px; }
  .why .weakest { font-weight: 500; }
  .why .factor { display: grid; grid-template-columns: 1fr auto 6.5em; gap: 8px; padding: 3px 0; }
  .why .factor > :last-child { text-align: end; font-weight: 500; }
  .why button { font: inherit; cursor: pointer; background: none; border: 0; min-height: 44px; padding: 0;
                color: color-mix(in srgb, var(--primary-color, #03a9f4) 60%, var(--primary-text-color, #212121)); }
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
  .history .read { min-height: 1.5em; font-size: 0.9em; margin-bottom: 8px; }
  .plot { display: grid; grid-template-columns: auto 1fr; column-gap: 6px; font-size: 0.72em;
          color: var(--secondary-text-color); }
  .scale { display: flex; flex-direction: column; justify-content: space-between; height: calc(48px + 1em);
           text-align: end; line-height: 1; margin-top: -0.5em; white-space: nowrap; }
  .bars { display: flex; height: 62px;
          background: linear-gradient(var(--divider-color, #e0e0e0), var(--divider-color, #e0e0e0)) 0 0 / 100% 1px no-repeat,
                      linear-gradient(var(--divider-color, #e0e0e0), var(--divider-color, #e0e0e0)) 0 47px / 100% 1px no-repeat; }
  .day { flex: 1; min-width: 0; padding: 0 1px; display: flex; flex-direction: column; border: 0;
         background: none; cursor: pointer; font: inherit; }
  .day[aria-pressed="true"] { background: color-mix(in srgb, var(--info-color, #039be5) 18%, transparent); }
  .day:focus-visible { outline: 2px solid var(--primary-color, #03a9f4); outline-offset: -2px; }
  .rain { display: flex; align-items: flex-end; height: 48px; width: 100%; }
  .rain i { display: block; width: 100%; background: var(--info-color, #039be5); border-radius: 3px 3px 0 0; }
  .frost { font-size: 10px; height: 14px; line-height: 14px; width: 100%; text-align: center;
           color: color-mix(in srgb, #4fc3f7 50%, var(--primary-text-color, #212121)); }
  .ends { grid-column: 2; display: flex; justify-content: space-between; }
  .toggle { font: inherit; cursor: pointer; background: none; border: 0; min-height: 44px; padding: 0;
            color: color-mix(in srgb, var(--primary-color, #03a9f4) 60%, var(--primary-text-color, #212121)); }
  .toggle:focus-visible { outline: 2px solid var(--primary-color, #03a9f4); outline-offset: 2px; border-radius: 4px; }
  .empty { color: var(--secondary-text-color); }
  .offseason { border-radius: 12px; overflow: hidden; margin: 10px 0 4px; }
  .offseason svg { display: block; width: 100%; height: 110px; }
  .offseason.msg { padding: 10px 2px 2px; }
  .offseason.msg b { display: block; font-weight: 500; }
  .finds { margin-top: 12px; }
  .finds[hidden] { display: none; }
  .finds button { font: inherit; color: inherit; cursor: pointer; background: none; border: 0; }
  .finds .open { width: 100%; min-height: 44px; border-radius: 12px; font-weight: 500;
                 background: rgba(46,125,50,.15);
                 color: color-mix(in srgb, var(--success-color, #2e7d32) 50%, var(--primary-text-color, #212121)); }
  .finds.small { margin-top: 4px; }
  .finds.small .open { width: auto; padding: 0; background: none; font-weight: 400; }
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
  .finds .status small { display: block; color: var(--secondary-text-color); }
  .finds .status.error { color: var(--error-color, #db4437); }
  .finds .label { font-size: 0.78em; color: var(--secondary-text-color); margin-top: 8px; }
  .finds .find { display: flex; align-items: center; gap: 8px; font-size: 0.9em; }
  .finds .find .icon, .finds .find .icon svg { width: 22px; height: 22px; }
  .finds .find > span:nth-child(2) { flex: 1; }
  .finds .find small { display: block; color: var(--secondary-text-color); }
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
    // Home Assistant calls this on every state change in the house.
    const inputs = this._inputs();
    const same = this._last?.length === inputs.length && inputs.every((v, i) => v === this._last[i]);
    if (same) return;
    this._last = inputs;
    this._render();
  }

  connectedCallback() {
    this._render();
  }

  /** Everything the card shows; add to this list whatever the card starts to use. */
  _inputs() {
    const hass = this._hass;
    if (!this._config || !hass) return [];
    const ents = this._ents();
    const ids = [
      ...Object.values(ents.index), ...Object.values(ents.best),
      ents.flush, ents.rain_14d, ents.frost_nights_14d, ents.soil_temp_7d,
    ];
    return [
      hass.entities, hass.devices, hass.locale, hass.language, hass.config, hass.services,
      isoDay(hass), this._staleSince(ents), ...ids.map((id) => this._state(id)),
    ];
  }

  /** The entities of the shown forest; looked up again only when the registry changes. */
  _ents() {
    const key = this._hass.entities;
    const wanted = this._config.device_id;
    if (!this._found || this._foundIn !== key || this._foundFor !== wanted) {
      this._device = wanted || findDevices(this._hass)[0];
      this._found = discover(this._hass, this._device);
      this._foundIn = key;
      this._foundFor = wanted;
    }
    return this._found;
  }

  /** When the weather was last fetched, if that is long ago. */
  _staleSince(ents) {
    const states = Object.values(ents.index).map((id) => this._state(id));
    const updated = states.find((s) => s?.attributes?.weather_updated)?.attributes.weather_updated;
    const hours = (Date.now() - Date.parse(updated)) / 3600000;
    return hours >= STALE_HOURS ? updated : undefined;
  }

  getCardSize() {
    if (!this._config || !this._hass) return 5;
    return this._compact ? 5 : 3 + Object.keys(this._ents().index).length;
  }

  getGridOptions() {
    return { columns: 12, min_columns: 6, rows: "auto" };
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
    const ents = this._ents();
    const deviceId = this._device;
    const device = deviceId ? this._hass.devices?.[deviceId] : undefined;
    const title = this._config.title ?? device?.name_by_user ?? device?.name ?? t(lang, "title");

    if (!deviceId || Object.keys(ents.index).length === 0) {
      this._html = undefined;
      main.innerHTML = `<div class="empty">${esc(t(lang, "no_device"))}</div>`;
      this._updateFinds(lang, undefined, []);
      return;
    }

    const wanted = this._config.groups?.length ? this._config.groups : GROUPS;
    const entries = wanted
      .filter((g) => ents.index[g])
      .map((g) => {
        const st = this._state(ents.index[g]);
        const best = this._state(ents.best[g]);
        return {
          g,
          attributes: st?.attributes || {},
          score: st ? Number(st.state) : null,
          inSeason: st?.attributes?.in_season !== false,
          bestDay: best?.state,
          bestScore: best?.attributes?.score,
        };
      });
    // Best first and out of season last, unless the user chose an order of their own.
    if (!this._config.groups?.length) {
      const rank = (e) => (e.inSeason && Number.isFinite(e.score) ? e.score : -1);
      entries.sort((a, b) => rank(b) - rank(a));
    }
    const shown = entries.map((e) => e.g);
    const resting = entries.length > 0 && entries.every((e) => !e.inSeason);
    const hide = this._config.hide_out_of_season;
    this._compact = resting && (hide || !this._showAll);
    const rows = entries
      .filter((e) => e.inSeason || !(hide || this._compact))
      .map((e) => this._row(lang, e, ents.index[e.g]))
      .join("");

    const toggle = resting && !hide
      ? `<button type="button" class="toggle" data-toggle="1" aria-expanded="${!this._compact}">${esc(t(lang, this._compact ? "show_groups" : "hide_groups"))}</button>`
      : "";
    let scene = "";
    if (resting) {
      // Nothing to pick: a forest scene and what comes next instead of a list of zeros.
      const kind = sceneKind(
        this._state(ents.frost_nights_14d)?.state,
        this._state(ents.soil_temp_7d)?.state,
      );
      const month = Number(isoDay(this._hass).slice(5, 7));
      const next = t(lang, nextSeason(shown, month, this._hass.config?.latitude));
      scene = `<div class="offseason scene-${kind}">${offSeasonSvg(kind)}</div>
        <div class="offseason msg"><b>${esc(t(lang, "off_title"))}</b>
        <span>${esc(t(lang, `off_${kind}`, { next }))}</span></div>`;
    }
    const verdict = resting ? "" : this._verdict(lang, entries);

    const flush = this._state(ents.flush);
    // The flush is about mushrooms only, so it says nothing when none are in season.
    const showFlush = flush && entries.some((e) => e.inSeason && MUSHROOMS.includes(e.g));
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

    const history = this._config.show_history
      ? this._history(lang, rain?.attributes?.daily, frost?.attributes?.daily_ground_min || {})
      : "";
    const since = this._staleSince(ents);
    const stale = since
      ? `<span class="stale">${esc(t(lang, "stale", { day: formatDay(this._hass, isoDay(this._hass, new Date(since)), true) }))}</span>`
      : "";

    const html = `
        <div class="header">
          <div class="title">${esc(title)}</div>
          ${showFlush ? `<div class="chip ${flushOn ? "on" : ""}" data-entity="${esc(ents.flush)}">${esc(flushText(lang, flush.state))}</div>` : ""}
        </div>
        ${scene}
        ${verdict}
        <div class="stats">${stats}${stale}</div>
        ${toggle}
        ${rows}
        ${history}`;
    this._updateFinds(lang, deviceId, wanted.filter((g) => ents.index[g]));
    this._finds.classList.toggle("small", this._compact && !this._panel.open);

    if (html === this._html) return;
    this._html = html;
    const active = this.shadowRoot.activeElement;
    const attribute = main.contains(active)
      ? ["history", "row", "day", "toggle"].find((name) => active.dataset[name])
      : undefined;
    const focused = attribute && active.dataset[attribute];
    main.innerHTML = html;
    main.querySelectorAll("[data-entity]").forEach((el) => {
      el.addEventListener("click", () => this._moreInfo(el.dataset.entity));
    });
    main.querySelectorAll("[data-row]").forEach((el) => {
      el.addEventListener("click", () => {
        this._openRow = this._openRow === el.dataset.row ? undefined : el.dataset.row;
        this._render();
      });
    });
    main.querySelector("[data-toggle]")?.addEventListener("click", () => {
      this._showAll = this._compact;
      this._render();
    });
    const days = [...main.querySelectorAll("[data-day]")];
    const choose = (el, focus) => {
      const same = !focus && this._day === el.dataset.day;
      this._day = same ? undefined : el.dataset.day;
      if (focus) el.focus();
      this._render();
    };
    days.forEach((el, i) => {
      el.addEventListener("click", () => choose(el));
      el.addEventListener("keydown", (ev) => {
        const to = days[i + ({ ArrowLeft: -1, ArrowRight: 1 }[ev.key] || NaN)];
        if (!to) return;
        ev.preventDefault();
        choose(to, true);
      });
    });
    if (focused) {
      const again = (name) => main.querySelector(`[data-${name}="${focused}"]`);
      (again(attribute) || (attribute === "history" && again("row")))?.focus();
    }
  }

  /** Daily rain with its scale; tap a day for its numbers. */
  _history(lang, daily, ground) {
    const days = Object.entries(daily || {});
    if (!days.length) return "";
    const top = rainScale(days.map(([, mm]) => mm));
    const chosen = days.some(([day]) => day === this._day) ? this._day : undefined;
    const last = days[days.length - 1][0];
    const isFrost = (day) => ground[day] != null && Number(ground[day]) < -2;
    const describe = (day, mm) =>
      `${formatDay(this._hass, day, true)}: ${formatNumber(this._hass, mm)} mm` +
      (ground[day] != null ? `, ${t(lang, "ground")} ${formatNumber(this._hass, ground[day])} °C` : "") +
      (isFrost(day) ? " ❄" : "");
    const bars = days
      .map(([day, mm]) => {
        const h = Number(mm) > 0 ? Math.max(1, Math.round((Number(mm) / top) * 48)) : 0;
        // One stop for the Tab key; the arrow keys move from day to day.
        return `<button type="button" class="day" data-day="${esc(day)}" tabindex="${day === (chosen || last) ? 0 : -1}"
            aria-pressed="${day === chosen}" aria-label="${esc(describe(day, mm))}" title="${esc(describe(day, mm))}">
            <span class="rain"><i style="height:${h}px"></i></span>
            <span class="frost">${isFrost(day) ? "❄" : ""}</span></button>`;
      })
      .join("");
    const end = (day) => esc(day === isoDay(this._hass) ? t(lang, "today") : formatDay(this._hass, day, true));
    return `<div class="history">
        <div class="label read" role="status">${esc(chosen ? describe(chosen, daily[chosen]) : t(lang, "history"))}</div>
        <div class="plot"><div class="scale" aria-hidden="true"><span>${top} mm</span><span>0</span></div>
          <div class="bars">${bars}</div>
          <div class="ends" aria-hidden="true"><span>${end(days[0][0])}</span><span>${end(last)}</span></div></div></div>`;
  }

  /** One line that says whether to go today, and for what. */
  _verdict(lang, entries) {
    const scored = entries.filter((e) => e.inSeason && Number.isFinite(e.score));
    const line = (text, more = "") =>
      `<div class="verdict">${esc(text)}${more ? `<span>${esc(more)}</span>` : ""}</div>`;
    if (!scored.length) return entries.some((e) => e.inSeason) ? "" : line(t(lang, "day_off"));

    const name = (e) => t(lang, `group_${e.g}`);
    const top = [...scored].sort((a, b) => b.score - a.score);
    const level = scoreLevel(top[0].score);
    const same = top.filter((e) => scoreLevel(e.score) === level).slice(0, 2);
    const text =
      level === "none"
        ? t(lang, "day_none")
        : `${t(lang, `day_${level}`)}: ${same.map((e) => `${name(e)} ${e.score}`).join(", ")}`;

    // A day that reaches a better level later in the week is worth waiting for.
    const order = ["none", "poor", "fair", "good"];
    const later = [...scored]
      .filter((e) => /^\d{4}-/.test(e.bestDay || "") && Number.isFinite(e.bestScore))
      .sort((a, b) => b.bestScore - a.bestScore)[0];
    const better =
      later && later.bestScore >= 45 && order.indexOf(scoreLevel(later.bestScore)) > order.indexOf(level);
    return line(
      text,
      better
        ? t(lang, "day_later", { day: formatDay(this._hass, later.bestDay, true), name: name(later), score: later.bestScore })
        : "",
    );
  }

  _row(lang, e, entityId) {
    const { g, score, inSeason } = e;
    const change = score - Number(e.attributes.base_score ?? score);
    const own = inSeason && change ? ` · ${t(lang, "own_finds")} ${change > 0 ? "+" : ""}${change}` : "";
    const sub = inSeason
      ? bestText(lang, e.bestDay, e.bestScore, new Date(), this._hass) + own
      : t(lang, "out_of_season");
    const pct = Number.isFinite(score) ? Math.max(0, Math.min(100, score)) : 0;
    const open = this._openRow === g;
    return `
      <button type="button" class="row ${inSeason ? "" : "off"}" data-row="${esc(g)}" aria-expanded="${open}">
        <span class="icon" aria-hidden="true">${ICON_SVG[g] || ""}</span>
        <span>
          <span class="name">${esc(t(lang, `group_${g}`))}</span>
          <span class="sub">${esc(sub)}</span>
          <span class="bar"><span class="fill" style="width:${pct}%;background:${scoreColor(score)}"></span></span>
        </span>
        <span class="score ${scoreLevel(score)}">${Number.isFinite(score) ? score : "–"}</span>
      </button>${open ? this._why(lang, e, entityId) : ""}`;
  }

  /** What the score is made of, weakest factor first. */
  _why(lang, e, entityId) {
    const factors = Object.entries(e.attributes)
      .map(([name, text]) => parseFactor(name, text))
      .filter(Boolean)
      .sort((a, b) => a.score - b.score);
    const label = (f) => t(lang, `f_${f.base}`, { d: f.days });
    const lines = factors
      .map((f) => {
        const level = scoreLevel(f.score * 100);
        const shown = NO_VALUE.includes(f.base) || f.value == null
          ? ""
          : `${formatNumber(this._hass, f.value)}${["mm", "°C"].includes(f.unit) ? ` ${f.unit}` : ""}`;
        return `<div class="factor"><span>${esc(label(f))}</span><span>${esc(shown)}</span>
          <span class="${level}">${esc(t(lang, `lvl_${level === "none" ? "poor" : level}`))}</span></div>`;
      })
      .join("");
    let summary = "";
    if (!e.inSeason) summary = t(lang, "off_why");
    else if (factors.length)
      summary = factors[0].score < 0.7 ? t(lang, "weakest", { name: label(factors[0]) }) : t(lang, "all_good");
    const notes = (Array.isArray(e.attributes.notes) ? e.attributes.notes : [])
      .filter((n) => NOTES[n])
      .map((n) => `<p>${esc(t(lang, NOTES[n]))}</p>`)
      .join("");
    return `<div class="why">${summary ? `<p class="weakest">${esc(summary)}</p>` : ""}${notes}${lines}
      <button type="button" data-entity="${esc(entityId)}" data-history="${esc(e.g)}">${esc(t(lang, "history_link"))}</button></div>`;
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
      return {
        group, day, created: response.created, id: response.find.id,
        index: response.index, affects: response.find.affects_index,
      };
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

  /** What a saved find did to the index; older integrations do not tell. */
  _effect(lang, { index, affects }) {
    if (affects === false) {
      const text = t(lang, "index_none");
      return text[0].toUpperCase() + text.slice(1);
    }
    if (!index) return "";
    return index.before === index.after
      ? t(lang, "index_same")
      : t(lang, "index_changed", { a: index.before, b: index.after });
  }

  _drawFinds() {
    this._finds.classList.toggle("small", Boolean(this._compact) && !this._panel.open);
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
      const effect = status.created ? this._effect(lang, status) : "";
      if (effect) message += `<small>${esc(effect)}</small>`;
    }
    const latest = (panel.latest || [])
      .map(
        (f) => `<div class="find"><span class="icon" aria-hidden="true">${ICON_SVG[f.group] || ""}</span>
          <span>${text(`group_${f.group}`)} · ${esc(formatDay(this._hass, f.date))}${f.affects_index === false ? `<small>${text("index_none")}</small>` : ""}</span>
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

export const editorSchema = (lang) => [
  { name: "device_id", selector: { device: { integration: DOMAIN } } },
  { name: "title", selector: { text: {} } },
  {
    name: "groups",
    selector: {
      select: {
        multiple: true,
        mode: "list",
        options: GROUPS.map((g) => ({ value: g, label: t(lang, `group_${g}`) })),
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
    const lang = this._hass.locale?.language || this._hass.language;
    if (this._lang !== lang) {
      this._lang = lang;
      this._form.schema = editorSchema(lang);
    }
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
