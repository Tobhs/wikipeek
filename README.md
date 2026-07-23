![Wikipeek](https://raw.githubusercontent.com/Tobhs/wikipeek/main/assets/logo.png)

# Wikipeek

A Home Assistant custom integration (HACS-ready) that puts a **Wikipedia article
on your dashboard** (an image, a title, and a summary) and **opens the full
article when you tap it**. Like a little "peek at Wikipedia" widget for your wall
tablet or phone.

![Wikipeek card, light theme](https://raw.githubusercontent.com/Tobhs/wikipeek/main/assets/card-light.png)

![Wikipeek card, dark theme](https://raw.githubusercontent.com/Tobhs/wikipeek/main/assets/card-dark.png)

You choose what it shows:

| Mode | What you get |
|---|---|
| **Today's featured article** | Wikipedia's daily hand-picked article. A new one every day. |
| **Random article** | A fresh random article on each update; great for discovery. |
| **Specific article** | An article you name (e.g. a topic you care about). |
| **On this day** | A historical event that happened on today's date. |

Pick **one, several, or all** of these. If you select more than one, the widget
**rotates through them** on your chosen interval (e.g. today's featured article,
then a random one next time, then an "on this day" fact, and so on).

All content comes from the **Wikipedia REST API: free, public, open, no API key,
nothing to pay**. Text is available under CC BY-SA.

---

## Installation (HACS)

1. In Home Assistant go to **HACS → ⋮ (top right) → Custom repositories**.
2. Add the URL of this repository, category **Integration**, and click **Add**.
3. Find **Wikipeek** in HACS, click **Download**, and **restart Home Assistant**.
4. Go to **Settings → Devices & Services → Add Integration → Wikipeek**.

### Manual installation
Copy the `custom_components/wikipeek` folder into your Home Assistant
`config/custom_components/` directory and restart.

---

## Configuration

When you add the integration you'll be asked for:

| Field | Meaning |
|---|---|
| **Name** | Friendly name (also used for the entity id). |
| **What to show** | Choose one or more: Featured / Random / Specific article / On this day. Several selected = it rotates through them. |
| **Article title** | Only used when "Specific article" is selected (e.g. `Home Assistant`). |
| **Language** | Wikipedia language code: `en`, `de`, `fr`, … |
| **How often to change (s)** | How often it refreshes / advances to the next selected item (default 3600 s = 1 hour). |

You can change any of these later via the integration's **Configure** button.

---

## Entity

You get one sensor (named after the integration), e.g. `sensor.wikipeek`:

- **State** = the article title (or the event, for "On this day").
- **`entity_picture`** = the article thumbnail (so standard HA cards show it).

Attributes:

| Attribute | Description |
|---|---|
| `summary` | The article summary / extract |
| `description` | Short one-line description |
| `url` | Link to the full article (used for tap-to-open) |
| `image` | Thumbnail image URL |
| `mode` | The item currently shown (rotates when several are selected) |
| `modes` | All enabled items |
| `language` | Wikipedia language code |
| `year` | The year (only in "On this day" mode) |

---

## The card

Wikipeek ships a **card** that shows the image, title and summary, and **opens the
article in a new tab when tapped**. It's served automatically at
`/wikipeek/wikipeek-card.js`.

If the card shows *"Custom element doesn't exist"*, add the resource manually:
**Settings → Dashboards → ⋮ → Resources → Add resource**, URL
`/wikipeek/wikipeek-card.js`, type **JavaScript Module**, then hard-refresh
(Ctrl/Cmd-Shift-R).

### Using the card

```yaml
type: custom:wikipeek-card
entity: sensor.wikipeek
```

**Card options:**

| Option | Default | Description |
|---|---|---|
| `entity` | *(auto-detect)* | The Wikipeek sensor to show. |
| `title` | *(none)* | Optional card header above the article. |
| `show_image` | `true` | Show the article thumbnail. |
| `summary_lines` | `6` | Max lines of summary before it's clipped. |
| `open_on_tap` | `true` | Open the full article in a new tab when the card is tapped. |

### Prefer a built-in card?

Because the thumbnail is exposed as `entity_picture`, a standard
**Entities** or **Glance** card shows the image and title too, but the custom
card gives you the summary and tap-to-open.

---

## Notes

- **Etiquette:** please keep the update interval reasonable. Wikipedia's API is
  free but shared; the default of 1 hour is plenty for featured / on-this-day.
- **Attribution:** article text is from Wikipedia and licensed CC BY-SA 4.0. The
  card links back to the source article.
- Wikipeek is an independent project and is not affiliated with or endorsed by
  the Wikimedia Foundation.

## Credits

- Content from [Wikipedia](https://www.wikipedia.org), the free encyclopedia.

Licensed under the MIT License.
