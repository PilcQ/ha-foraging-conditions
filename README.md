# Foraging Conditions for Home Assistant

[![Validate](https://github.com/PilcQ/ha-foraging-conditions/actions/workflows/validate.yml/badge.svg)](https://github.com/PilcQ/ha-foraging-conditions/actions/workflows/validate.yml)
[![Tests](https://github.com/PilcQ/ha-foraging-conditions/actions/workflows/tests.yml/badge.svg)](https://github.com/PilcQ/ha-foraging-conditions/actions/workflows/tests.yml)
[![Marketplace](https://img.shields.io/badge/Home%20Assistant-Marketplace-41BDF5.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=PilcQ&repository=ha-foraging-conditions&category=integration)
[![Release](https://img.shields.io/github/v/release/PilcQ/ha-foraging-conditions)](https://github.com/PilcQ/ha-foraging-conditions/releases)
[![License](https://img.shields.io/github/license/PilcQ/ha-foraging-conditions)](LICENSE)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2025.3%2B-41BDF5?logo=homeassistant&logoColor=white)](https://www.home-assistant.io/)
[![Installations](https://img.shields.io/badge/dynamic/json?color=41BDF5&logo=home-assistant&label=installations&query=%24.foraging_conditions.total&url=https%3A%2F%2Fanalytics.home-assistant.io%2Fcustom_integrations.json)](https://analytics.home-assistant.io/)
[![Last commit](https://img.shields.io/github/last-commit/PilcQ/ha-foraging-conditions)](https://github.com/PilcQ/ha-foraging-conditions/commits/main)
[![Issues](https://img.shields.io/github/issues/PilcQ/ha-foraging-conditions)](https://github.com/PilcQ/ha-foraging-conditions/issues)
[![Stars](https://img.shields.io/github/stars/PilcQ/ha-foraging-conditions?style=flat)](https://github.com/PilcQ/ha-foraging-conditions/stargazers)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-pilcq-FFDD00?logo=buymeacoffee&logoColor=black)](https://www.buymeacoffee.com/pilcq)

How good are the conditions in the forest right now? This integration turns free weather data from [Open-Meteo](https://open-meteo.com/) into a **0–100 index** for mushroom and berry picking, plus rain, ground-frost and soil-temperature history. It works anywhere in the world with no API key.

<p align="center"><img src="https://raw.githubusercontent.com/PilcQ/ha-foraging-conditions/main/images/card.png" alt="Foraging Conditions card" width="420"></p>

> 🇫🇮 **Suomeksi:** Sieni- ja marjakeli Home Assistantiin. Integraatio laskee 0–100-indeksin kantarelleille, herkkutateille, suppilovahveroille, rouskuille, huhtasienille, mustikalle, puolukalle ja hillalle. Suomessa se käyttää Ilmatieteen laitoksen (FMI) havaintoja, muualla Open-Meteoa. Käyttöliittymä on suomeksi.

> 🌐 **Suomeksi, kuvien kanssa:** [mitä integraatio tekee ja miten saat sen käyttöön](https://www.kulppalabs.fi/home-assistant/foraging-conditions/) · *Introduction in Finnish at Kulppa Labs*

## Features

- **Eight foraging indexes (0–100):** chanterelle, bolete (porcini), autumn mushrooms (funnel chanterelle, hedgehog), milk caps, spring morels, bilberry / blueberry, lingonberry / cranberry and cloudberry.
- **Always something to show:** the last weather is kept on disk, so the sensors work right after a restart and when a weather service is down.
- **Explained scores:** every index shows what drives it as attributes, such as `rain_14d: 42.0 mm (1.00)` or `soil_temp_7d: 12.4 °C (0.90)`.
- **Weather-driven seasons:** indexes drop to 0 out of season. The season comes from the weather (soil temperature, snow cover, growing degree days), so it works at any latitude without set dates.
- **Measured data in Finland:** in Finland the integration uses the nearest [Finnish Meteorological Institute](https://en.ilmatieteenlaitos.fi/open-data) stations for past rain, temperatures, ground minimum and snow, instead of model estimates. Soil temperature and the forecast still come from Open-Meteo.
- **Ground frost, not air frost:** frost is read from the 0 cm ground temperature, which hits the forest floor before the 2 m air reading does.
- **Best day this week:** for each group, the day in the next 7 days with the highest forecast score, with daily scores and a trend for days 8–16.
- **Next mushroom flush:** after a soaking rain (15 mm in 3 days on warm soil), counts down the roughly 10 days until mushrooms are expected.
- **Learns from your finds:** log what you found from the card, and the index gradually adapts to your own forest.
- **History sensors:** rain over 7 and 14 days, ground-frost nights over 14 days, 7-day soil temperature and growing degree days, with daily values as attributes for charts.
- **Languages:** English, Finnish, Swedish and German.
- **Dashboard card included:** installs and registers itself together with the integration.
- **Multiple forests:** add the integration once per place you forage.

## Installation

### Marketplace (recommended)

[![Open your Home Assistant instance and open this repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=PilcQ&repository=ha-foraging-conditions&category=integration)

The Marketplace is built into Home Assistant 2026.11 and later.

1. Open **Settings → Marketplace** and search for **Foraging Conditions**, or open the integration directly with the button above.
2. Choose **Download** and restart Home Assistant.
3. Continue with [Configuration](#configuration).

**If the search does not find it**, add it as a custom repository: **Settings → Marketplace → ⋮ → Custom repositories**, address `https://github.com/PilcQ/ha-foraging-conditions`, type **Integration**. Then install it the same way.

New versions appear under **Settings → Updates**. The Release badge at the top shows the latest version, and the [release notes](https://github.com/PilcQ/ha-foraging-conditions/releases) list the changes.

### Manual

1. Download `foraging_conditions.zip` from the [latest release](https://github.com/PilcQ/ha-foraging-conditions/releases/latest).
2. Unpack it into `config/custom_components/foraging_conditions` (create the folder if needed).
3. Restart Home Assistant.

## Configuration

[![Add the integration to your Home Assistant.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=foraging_conditions)

1. Go to **Settings → Devices & services → Add integration → Foraging Conditions**.
2. Give it a name and drop the pin on your forest (it defaults to your home).
3. Under **Configure**, choose which groups get an index sensor and the weather data source:
   - **Auto** (default): FMI stations plus Open-Meteo in Finland, Open-Meteo elsewhere.
   - **Open-Meteo only**.
   - **FMI stations + Open-Meteo**: also works near the border, if an FMI station is within 60 km.

   The same page has **Fit the indexes to my own finds** (on by default), see [Your own finds](#your-own-finds).

   If you deselect a group, its index and best-day sensors are removed from Home Assistant. Your finds are kept, and the sensors come back when you select the group again.

To rename a forest or move its pin, choose **Reconfigure** from its menu (⋮). Entity IDs and history stay the same.

The `rain_14d` sensor shows the distance to the nearest FMI station for each measurement in its `fmi_station_distance_km` attribute.

## Sensors

| Sensor | Unit | Description |
| --- | --- | --- |
| Chanterelle index | 0–100 | 26-day and 7-day rain, 20-day air temperature, dry spell, frost, time of year, winter frost sum |
| Bolete index | 0–100 | 26-day and 7-day rain, 20-day air temperature, dry spell, frost, time of year, winter frost sum; bonus after a cold-shock trigger |
| Autumn mushroom index | 0–100 | 35-day and 7-day rain, cool 20-day air temperature, time of year, winter frost sum; tolerant of light frost |
| Milk cap index | 0–100 | 35-day and 7-day rain, cool 20-day air temperature, frost, time of year, winter frost sum |
| Morel index | 0–100 | Spring only (best at 60–260 °Cd, over by 550 °Cd): 35-day and 7-day rain, cool 20-day air temperature |
| Bilberry index | 0–100 | Ripeness from growing degree days, rain, heat; capped after frost at flowering |
| Lingonberry index | 0–100 | Ripeness from growing degree days until winter (a week of snow, or a 10-day mean below 0 °C); frost at flowering caps it, first autumn frost adds a bonus |
| Cloudberry index | 0–100 | Early ripeness from growing degree days; frost at flowering hits hard |
| Best day for chanterelles (and each other group) | date | Best day in the next 7 days; attributes `score`, `daily`, `trend`. Unknown when every day scores 0, such as out of season, or when the stored forecast has run out |
| Next mushroom flush | days | 0 = flush window open now, unknown = no soaking rain in the last 14 or next 7 days |
| Rain last 7 / 14 days | mm | Sum of daily precipitation |
| Ground frost nights last 14 days | nights | Nights with ground temperature below −2 °C |
| Soil temperature 7-day mean | °C | Mean temperature at 6 cm depth |
| Growing degree days | °Cd | Sum of (daily mean − 5 °C) since 1 January (1 July in the southern hemisphere) |

Data refreshes every 3 hours. The latest weather is stored on disk. If a weather service does not answer, the sensors go on with the stored weather and its forecast, and the service is tried again every 15 minutes. The `weather_updated` attribute of the index sensors tells when the forecast last arrived. Home Assistant's start does not wait for the weather services, except right after you add a forest or move its pin (at most about 45 seconds).

Each index sensor shows a drawing of its species. If you choose an icon of your own for a sensor, that is shown instead.

## How the score works

Each index multiplies a season score by a weighted sum of factor scores. Each factor is scored 0–1: 0 below a minimum and 1 across an ideal band; temperatures fall back to 0 above a maximum, but heavy rain never lowers a mushroom score. The mushroom season builds up over the summer by calendar (shifted by half a year in the southern hemisphere), and morels follow degree days. It ends when winter comes: the score fades as frost adds up (10–40 freezing degree days, the sum of daily means below 0 °C) and stays at 0 through a midwinter thaw. Where winters are mild, the season goes on past New Year. For mushrooms, the weaker of rain and warmth also caps the total, so a warm but dry week stays near 0. Frost and late spring frost lower the cap.

The mushroom thresholds were fitted to public finds from 2016–2025 (GBIF, including iNaturalist) in Europe, North America, Asia and Oceania, compared with how many plant observations people made in the same place, and checked on places left out of the fitting. Time of year explains most of the result; within the same weeks of the year, weather picks the better year only moderately well (about 60% of comparisons, where 50% is chance). Berry thresholds come from Swedish phenology data. Bilberry and lingonberry limits are scaled to the local climate (the mean degree-day sum of the last three full years), because berries ripen on less warmth where summers are cold.

The models are built for temperate and boreal forest (35–70° latitude). Outside that band the sensors still work, but the `experimental_location` attribute is `true`.

> The index is a guide, not a guarantee. Always identify mushrooms with certainty before eating them. True morels share their season with false morels (*Gyromitra*), which are poisonous.

## Your own finds

Every forest is different. Tap **I found some!** in the dashboard card, choose the species, and the integration saves the day and the group.

<p align="center"><img src="https://raw.githubusercontent.com/PilcQ/ha-foraging-conditions/main/images/finds.png" alt="Logging a find: choose the day, tap the species, undo if needed" width="420"></p>

**How the index adapts.** The weather model stays as it is, and your finds are a separate layer on top of it. If you find chanterelles on days the model scored only 40, then 40 is already a good day in your forest, and the scale is stretched towards that. The change is gradual:

| Finds logged on days with score 40 | A score of 40 is shown as |
| --- | --- |
| 0 | 40 |
| 1 | 43 |
| 5 | 51 |
| 10 | 56 |

- Each group in each forest learns only from its own finds.
- Finds on days that already scored 70 or more confirm the model and change nothing.
- An index never goes down because of your finds, and an out-of-season 0 stays 0.
- Finds the model has no in-season score for, such as those from earlier years, are saved but do not affect the index. The card tells you so, and the actions return it as `affects_index`.
- The index sensor shows the plain weather score as `base_score`, and your finds as `finds` and `last_find`.

To see only the weather model, turn off **Fit the indexes to my own finds** under **Configure**. Your finds are kept.

**Privacy.** Finds are stored only in your own Home Assistant, and only the day, the group and the score are saved, not the place. They are deleted if you delete the forest from the integration.

**Actions.** You can also log finds from automations, scripts and voice assistants. `device_id` is needed only if you have more than one forest.

| Action | What it does |
| --- | --- |
| `foraging_conditions.log_find` | Saves a find: `group`, and `date` if it was not today. Returns the find, and the index before and after it |
| `foraging_conditions.get_finds` | Returns the finds, newest first |
| `foraging_conditions.remove_find` | Removes the find with the given `find_id` |

```yaml
action: foraging_conditions.log_find
data:
  group: chanterelle
  date: "2026-08-20"
```

## Dashboard card

The [Foraging Conditions Card](https://github.com/PilcQ/foraging-conditions-card) **comes bundled with the integration** and is registered in your dashboards automatically. No separate install and no resource to add. Just add it to a dashboard: search the card picker for **Foraging Conditions**, or use:

```yaml
type: custom:foraging-conditions-card
```

It says in one line whether today is a good day and for which groups, and shows every index with the best first, the best days, the flush countdown and a 14-day rain and frost history. Tap a row to see what its score is made of, the weakest factor first, or a day in the chart to see its rain and ground temperature. The card finds the sensors by itself. If your browser shows an old card after an update, reload the page.

Turn on **Hide groups that are out of season** in the card settings to save space. When nothing is in season, the card shows a forest scene and what comes next instead of a list of zeros:

<p align="center"><img src="https://raw.githubusercontent.com/PilcQ/ha-foraging-conditions/main/images/out-of-season.png" alt="The card when nothing is in season: a forest scene and what comes next" width="420"></p>

The scene follows your local weather:

<p align="center"><img src="https://raw.githubusercontent.com/PilcQ/ha-foraging-conditions/main/images/off-season-scenes.png" alt="Off-season scenes: frost and snow, cool and wet, hot and dry" width="760"></p>

Without the card, a plain entities card works too:

```yaml
type: entities
title: Foraging conditions
entities:
  - sensor.foraging_conditions_chanterelle_index
  - sensor.foraging_conditions_bolete_index
  - sensor.foraging_conditions_bilberry_index
  - sensor.foraging_conditions_best_day_for_chanterelles
  - sensor.foraging_conditions_next_mushroom_flush
  - sensor.foraging_conditions_rain_last_14_days
  - sensor.foraging_conditions_ground_frost_nights_last_14_days
```

## Notifications

Two ready-made blueprints send the notifications to your phone. Use either one or both.

### Good conditions today

This blueprint notifies your phone when conditions are good for mushrooms or berries, for example *Home forest: Chanterelle 84, Bilberry 73*.

[![Import the blueprint into Home Assistant](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FPilcQ%2Fha-foraging-conditions%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fforaging_conditions%2Fgood_conditions.yaml)

Import the blueprint, choose **Create automation**, pick your phone and save. By default it checks every forest and group at 8:00, notifies when an index is at least 70 and in season, and waits at least 4 days before the next notification. You can change all of these, and the title. Source: [`good_conditions.yaml`](blueprints/automation/foraging_conditions/good_conditions.yaml)

<details>
<summary>Your own automation in YAML</summary>

```yaml
alias: Good day for chanterelles
triggers:
  - trigger: time
    at: "08:00:00"
conditions:
  - condition: numeric_state
    entity_id: sensor.home_forest_chanterelle_index
    above: 69
actions:
  - action: notify.mobile_app_phone
    data:
      title: "🍄 Good day for foraging"
      message: "Chanterelle index {{ states('sensor.home_forest_chanterelle_index') }}"
```

</details>

### Best day ahead

This blueprint notifies you in advance when the best day in the forecast is near, for example *Home forest: Best day for chanterelles Sat 15 Aug (84)*.

[![Import the blueprint into Home Assistant](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FPilcQ%2Fha-foraging-conditions%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fforaging_conditions%2Fbest_day_ahead.yaml)

Import the blueprint, choose **Create automation**, pick your phone and save. By default it checks every forest and group at 18:00, notifies when the best day is tomorrow or the day after with a forecast index of at least 70, and waits at least 4 days before the next notification. You can change all of these, and the title. Source: [`best_day_ahead.yaml`](blueprints/automation/foraging_conditions/best_day_ahead.yaml)

<details>
<summary>Your own automation in YAML</summary>

```yaml
alias: Best day for chanterelles is tomorrow
triggers:
  - trigger: time
    at: "18:00:00"
conditions:
  - condition: template
    value_template: >-
      {% set best = 'sensor.home_forest_best_day_for_chanterelles' %}
      {{ states(best) == (now() + timedelta(days=1)).date() | string
        and state_attr(best, 'score') >= 70 }}
actions:
  - action: notify.mobile_app_phone
    data:
      title: "🧺 Best foraging day ahead"
      message: "Tomorrow is the best day for chanterelles"
```

</details>

## Troubleshooting

| Problem | What to do |
| --- | --- |
| Every index is 0 | The groups are out of season. This is normal in winter: see the `in_season` attribute. |
| An index seems wrong | Its attributes show what drives it. Check that the pin is in the right forest. |
| Degree days are too low | The weather archive did not answer. It is tried again every 15 minutes. |
| No FMI measurements in Finland | Check the data source under **Configure**. Stations must be within 60 km; otherwise Open-Meteo is used. FMI's service at times answers without any observations: it is then asked again at once, and every 15 minutes for the next updates. |
| The values do not change | See `weather_updated` in an index sensor. If it is old, Open-Meteo has not answered: it is tried again every 15 minutes, and the last weather is shown until then. |
| A best-day sensor is unknown | Every day of the coming week scores 0. |
| Setup of a new forest keeps retrying | Open-Meteo did not answer. Home Assistant tries again by itself. |
| The card is missing or old | Restart Home Assistant and reload the page. In the mobile app, reset the frontend cache in the app's debugging settings. |

When you [report a problem](https://github.com/PilcQ/ha-foraging-conditions/issues), attach the diagnostics file: **Settings → Devices & services → Foraging Conditions → ⋮ → Download diagnostics**. It does not contain your forest's location.

## Removal

1. Remove the Foraging Conditions cards from your dashboards.
2. Go to **Settings → Devices & services → Foraging Conditions** and choose **Delete** from the menu (⋮) of each forest.
3. Remove the integration in the Marketplace, or delete `config/custom_components/foraging_conditions` if you installed it manually.
4. Restart Home Assistant.

## Contributing

Issues and pull requests are welcome. Good bug reports include your approximate location (latitude to one decimal is plenty) and what you found in the forest compared to the index.

## Data sources

- [Open-Meteo](https://open-meteo.com/) (CC BY 4.0)
- In Finland also the [Finnish Meteorological Institute](https://en.ilmatieteenlaitos.fi/open-data) (CC BY 4.0)

## Support

- Questions and bugs: [GitHub issues](https://github.com/PilcQ/ha-foraging-conditions/issues)
- More integrations and phone apps for Finland: [Kulppa Labs](https://www.kulppalabs.fi/home-assistant/)

If this integration helps you find a basket full of chanterelles, you can [buy me a coffee](https://www.buymeacoffee.com/pilcq):

[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-pilcq-FFDD00?style=for-the-badge&logo=buymeacoffee&logoColor=black)](https://www.buymeacoffee.com/pilcq)
