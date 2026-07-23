/**
 * Wikipeek - custom Lovelace card
 * Shows a Wikipedia article (image, title, summary) and opens it on tap.
 * Dependency-free custom element; works when added as a dashboard resource.
 */

const CARD_VERSION = "1.0.0";

const ESC_MAP = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
function esc(value) {
  if (value === null || value === undefined) return "";
  return String(value).replace(/[&<>"']/g, (c) => ESC_MAP[c]);
}
function httpsUrl(value) {
  return typeof value === "string" && value.startsWith("https://") ? value : null;
}

class WikipeekCard extends HTMLElement {
  setConfig(config) {
    this._config = {
      entity: config.entity || null,
      title: config.title || "",
      show_image: config.show_image !== false,
      summary_lines: Number(config.summary_lines) > 0 ? Number(config.summary_lines) : 6,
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
    return 4;
  }

  static getStubConfig() {
    return { entity: "sensor.wikipeek" };
  }

  _entityId() {
    if (this._config.entity) return this._config.entity;
    // Auto-detect: first sensor whose attribution mentions Wikipedia.
    const states = this._hass ? this._hass.states : {};
    for (const id of Object.keys(states)) {
      if (!id.startsWith("sensor.")) continue;
      const a = states[id].attributes || {};
      if (typeof a.attribution === "string" && a.attribution.includes("Wikipedia")) {
        return id;
      }
    }
    return "sensor.wikipeek";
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
    const title = esc(this._config.title || stateObj.state);
    const desc = esc(a.description || "");
    const summary = esc(a.summary || "");
    const url = httpsUrl(a.url);
    const image = this._config.show_image ? httpsUrl(a.image) : null;
    const clickable = this._config.open_on_tap && url;

    const cover = image
      ? `<div class="cover"><img src="${esc(image)}" alt="" loading="lazy"></div>`
      : "";
    const header = this._config.title
      ? `<div class="card-header">${title}</div>`
      : "";
    const footer = url
      ? `<div class="footer">Read on Wikipedia &nbsp;&rarr;</div>`
      : "";

    this.shadowRoot.innerHTML = `
      <style>${this._styles()}</style>
      <ha-card class="${clickable ? "clickable" : ""}">
        ${header}
        ${cover}
        <div class="body">
          <div class="title">${this._config.title ? esc(stateObj.state) : title}</div>
          ${desc ? `<div class="desc">${desc}</div>` : ""}
          ${summary ? `<div class="summary">${summary}</div>` : ""}
          ${footer}
        </div>
      </ha-card>`;

    if (clickable) {
      const card = this.shadowRoot.querySelector("ha-card");
      card.addEventListener("click", () => window.open(url, "_blank", "noopener"));
    }
  }

  _styles() {
    return `
      ha-card { overflow: hidden; }
      ha-card.clickable { cursor: pointer; }
      ha-card.clickable:hover { background: var(--secondary-background-color); }
      .card-header {
        padding: 16px 16px 0; font-size: 1.1rem; font-weight: 500;
        color: var(--ha-card-header-color, var(--primary-text-color));
      }
      .cover { width: 100%; max-height: 190px; overflow: hidden; }
      .cover img { width: 100%; height: 190px; object-fit: cover; display: block; }
      .body { padding: 16px; }
      .title {
        font-size: 1.3rem; font-weight: 700; line-height: 1.25;
        color: var(--primary-text-color);
      }
      .desc {
        margin-top: 2px; font-size: 0.85rem; font-style: italic;
        color: var(--secondary-text-color);
      }
      .summary {
        margin-top: 10px; font-size: 0.92rem; line-height: 1.5;
        color: var(--primary-text-color);
        display: -webkit-box; -webkit-box-orient: vertical;
        -webkit-line-clamp: ${this._config.summary_lines}; overflow: hidden;
      }
      .footer {
        margin-top: 12px; font-size: 0.85rem; font-weight: 600;
        color: var(--primary-color);
      }
      .empty { padding: 24px 16px; text-align: center; color: var(--secondary-text-color); }
      code { font-family: ui-monospace, Menlo, monospace; font-size: 0.85em; }
    `;
  }
}

customElements.define("wikipeek-card", WikipeekCard);

window.customCards = window.customCards || [];
window.customCards.push({
  type: "wikipeek-card",
  name: "Wikipeek Card",
  description: "Shows a Wikipedia article summary with image; opens the article on tap.",
  preview: false,
});

// eslint-disable-next-line no-console
console.info(
  `%c WIKIPEEK-CARD %c v${CARD_VERSION} `,
  "color:#fff;background:#4b5bd6;font-weight:700;",
  "color:#4b5bd6;background:#fff;"
);
