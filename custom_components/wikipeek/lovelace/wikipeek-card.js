/**
 * Wikipeek - custom Lovelace card
 * Shows a Wikipedia article (thumbnail, title, summary) and opens it on tap.
 * Dependency-free custom element; works when added as a dashboard resource.
 */

const CARD_VERSION = "1.1.0";

const ESC_MAP = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
function esc(value) {
  if (value === null || value === undefined) return "";
  return String(value).replace(/[&<>"']/g, (c) => ESC_MAP[c]);
}
function httpsUrl(value) {
  return typeof value === "string" && value.startsWith("https://") ? value : null;
}

const MODE_LABELS = {
  featured: "Featured article",
  random: "Random",
  article: "Article",
  on_this_day: "On this day",
};

class WikipeekCard extends HTMLElement {
  setConfig(config) {
    this._config = {
      entity: config.entity || null,
      title: config.title || "",
      show_image: config.show_image !== false,
      summary_lines:
        Number.isFinite(Number(config.summary_lines)) &&
        Number(config.summary_lines) >= 0
          ? Number(config.summary_lines)
          : 4,
      open_on_tap: config.open_on_tap !== false,
    };
    if (!this._built) {
      this.attachShadow({ mode: "open" });
      this._built = true;
    }
  }

  set hass(hass) {
    this._hass = hass;
    this._render();
  }

  getCardSize() {
    return 3;
  }

  static getStubConfig(hass) {
    const found = WikipeekCard._detect(hass);
    return { entity: found[0] || "sensor.wikipeek" };
  }

  static getConfigElement() {
    return document.createElement("wikipeek-card-editor");
  }

  static _detect(hass) {
    const states = hass ? hass.states : {};
    return Object.keys(states).filter((id) => {
      if (!id.startsWith("sensor.")) return false;
      const a = states[id].attributes || {};
      return typeof a.attribution === "string" && a.attribution.includes("Wikipedia");
    });
  }

  _entityId() {
    if (this._config.entity) return this._config.entity;
    return WikipeekCard._detect(this._hass)[0] || "sensor.wikipeek";
  }

  _render() {
    if (!this._hass || !this._config) return;
    const stateObj = this._hass.states[this._entityId()];

    if (!stateObj) {
      this.shadowRoot.innerHTML = `<style>${this._styles()}</style>
        <ha-card><div class="empty">Wikipeek entity not found. Set <code>entity:</code> in the card config.</div></ha-card>`;
      return;
    }

    const a = stateObj.attributes || {};
    const title = esc(stateObj.state);
    const desc = esc(a.description || "");
    const summary = esc(a.summary || "");
    const url = httpsUrl(a.url);
    const image = this._config.show_image ? httpsUrl(a.image) : null;
    const modeLabel = esc(MODE_LABELS[a.mode] || "Wikipedia");
    const clickable = this._config.open_on_tap && url;

    const thumb = image
      ? `<img class="thumb" src="${esc(image)}" alt="" loading="lazy">`
      : "";
    const headTitle = this._config.title
      ? `<span class="htitle">${esc(this._config.title)}</span>`
      : `<span class="htitle">Wikipeek</span>`;

    this.shadowRoot.innerHTML = `
      <style>${this._styles()}</style>
      <ha-card class="${clickable ? "clickable" : ""}">
        <div class="head">
          ${headTitle}
          <span class="chip">${modeLabel}</span>
        </div>
        <div class="main">
          ${thumb}
          <div class="text">
            <div class="title">${title}</div>
            ${desc ? `<div class="desc">${desc}</div>` : ""}
          </div>
        </div>
        ${summary ? `<div class="summary">${summary}</div>` : ""}
        ${url ? `<div class="footer">Read on Wikipedia &nbsp;&rarr;</div>` : ""}
      </ha-card>`;

    if (clickable) {
      this.shadowRoot
        .querySelector("ha-card")
        .addEventListener("click", () => window.open(url, "_blank", "noopener"));
    }
  }

  _styles() {
    return `
      ha-card { overflow: hidden; padding-bottom: 12px; }
      ha-card.clickable { cursor: pointer; }
      ha-card.clickable:hover { background: var(--secondary-background-color); }
      .head {
        display: flex; align-items: center; justify-content: space-between;
        padding: 14px 16px 4px;
      }
      .htitle {
        font-size: 1.05rem; font-weight: 500;
        color: var(--ha-card-header-color, var(--primary-text-color));
      }
      .chip {
        font-size: 0.7rem; font-weight: 600; letter-spacing: 0.03em;
        padding: 3px 10px; border-radius: 12px;
        background: var(--secondary-background-color); color: var(--primary-color);
        white-space: nowrap;
      }
      .main { display: flex; gap: 14px; align-items: flex-start; padding: 8px 16px 0; }
      .thumb {
        flex: none; width: 92px; height: 92px; object-fit: cover;
        border-radius: 10px; background: var(--secondary-background-color);
      }
      .text { min-width: 0; }
      .title {
        font-size: 1.25rem; font-weight: 700; line-height: 1.2;
        color: var(--primary-text-color);
      }
      .desc {
        margin-top: 3px; font-size: 0.85rem; font-style: italic;
        color: var(--secondary-text-color);
      }
      .summary {
        margin: 12px 16px 0; font-size: 0.9rem; line-height: 1.5;
        color: var(--primary-text-color);
        ${
          this._config.summary_lines > 0
            ? `display: -webkit-box; -webkit-box-orient: vertical;
               -webkit-line-clamp: ${this._config.summary_lines}; overflow: hidden;`
            : ""
        }
      }
      .footer {
        margin: 12px 16px 0; font-size: 0.85rem; font-weight: 600;
        color: var(--primary-color);
      }
      .empty { padding: 24px 16px; text-align: center; color: var(--secondary-text-color); }
      code { font-family: ui-monospace, Menlo, monospace; font-size: 0.85em; }
    `;
  }
}

customElements.define("wikipeek-card", WikipeekCard);

// --- Visual editor (entity dropdown + options) ---
const WP_SCHEMA = [
  { name: "entity", required: true, selector: { entity: { filter: { integration: "wikipeek" } } } },
  { name: "title", selector: { text: {} } },
  {
    type: "grid",
    schema: [
      { name: "show_image", selector: { boolean: {} } },
      { name: "open_on_tap", selector: { boolean: {} } },
    ],
  },
  { name: "summary_lines", selector: { number: { min: 0, max: 20, mode: "box" } } },
];
const WP_LABELS = {
  entity: "Wikipeek sensor",
  title: "Header (optional)",
  show_image: "Show image",
  open_on_tap: "Open on tap",
  summary_lines: "Summary lines (0 = show all)",
};

class WikipeekCardEditor extends HTMLElement {
  setConfig(config) {
    this._config = config || {};
    this._update();
  }
  set hass(hass) {
    this._hass = hass;
    this._update();
  }
  _update() {
    if (!this._hass || !this._config) return;
    if (!this._form) {
      this._form = document.createElement("ha-form");
      this._form.computeLabel = (s) => WP_LABELS[s.name] || s.name;
      this._form.addEventListener("value-changed", (ev) => {
        this.dispatchEvent(
          new CustomEvent("config-changed", {
            detail: { config: ev.detail.value },
            bubbles: true,
            composed: true,
          })
        );
      });
      this.appendChild(this._form);
    }
    this._form.hass = this._hass;
    this._form.schema = WP_SCHEMA;
    this._form.data = { show_image: true, open_on_tap: true, summary_lines: 4, ...this._config };
  }
}
customElements.define("wikipeek-card-editor", WikipeekCardEditor);

window.customCards = window.customCards || [];
window.customCards.push({
  type: "wikipeek-card",
  name: "Wikipeek Card",
  description: "Shows a Wikipedia article summary with thumbnail; opens the article on tap.",
  preview: false,
});

// eslint-disable-next-line no-console
console.info(
  `%c WIKIPEEK-CARD %c v${CARD_VERSION} `,
  "color:#fff;background:#4b5bd6;font-weight:700;",
  "color:#4b5bd6;background:#fff;"
);
