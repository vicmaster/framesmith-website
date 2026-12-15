import { track } from './track.js';

const BACK_TO_READY = 2000;

const keys = /Mac|iPhone|iPad/.test(navigator.userAgent) ? '⌘C' : 'Ctrl+C';

const states = {
  ready: { label: 'Copy', announcement: '' },
  copied: { label: 'Copied', announcement: 'Copied' },
  refused: { label: `Press ${keys}`, announcement: `Your browser blocked the copy. The command is selected: press ${keys}.` },
};

/** @param {HTMLElement} command */
function setUp(command) {
  const code = /** @type {HTMLElement} */ (command.querySelector('code'));
  const button = /** @type {HTMLButtonElement} */ (command.querySelector('button'));
  const label = /** @type {HTMLElement} */ (command.querySelector('[data-label]'));
  const status = /** @type {HTMLElement} */ (command.querySelector('[role="status"]'));

  /** @type {number | undefined} */
  let timer;
  let counted = false;

  /** @param {keyof typeof states} state */
  function show(state) {
    clearTimeout(timer);
    command.dataset.state = state;
    label.textContent = states[state].label;
    status.textContent = states[state].announcement;

    if (state === 'copied') timer = window.setTimeout(() => show('ready'), BACK_TO_READY);
  }

  function done() {
    show('copied');

    // Once per page load, so a double click is one copy.
    if (!counted) track('copy-install', { location: command.dataset.command ?? '' });
    counted = true;
  }

  button.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(code.innerText);
      done();
    } catch {
      getSelection()?.selectAllChildren(code);
      show('refused');
    }
  });

  // The visitor pressed the keys we asked for.
  document.addEventListener('copy', () => {
    if (command.dataset.state === 'refused') done();
  });
}

document.querySelectorAll('[data-command]').forEach((command) => setUp(/** @type {HTMLElement} */ (command)));
