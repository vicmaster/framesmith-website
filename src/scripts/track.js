/**
 * Counts a click. Does nothing when the analytics script is blocked or missing, and never throws.
 *
 * @param {string} event
 * @param {Record<string, string>} [data]
 */
export function track(event, data) {
  try {
    /** @type {any} */ (window).umami?.track(event, data);
  } catch {
    // Counting must never get in the way of the click.
  }
}

/** Links with a `data-event` count themselves by that name. */
export function trackLinks() {
  document.addEventListener('click', ({ target }) => {
    const link = target instanceof Element && target.closest('[data-event]');

    if (link) track(/** @type {HTMLElement} */ (link).dataset.event ?? '');
  });
}
