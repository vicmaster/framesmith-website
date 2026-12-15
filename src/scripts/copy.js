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

  /** @param {keyof typeof states} state */
  function show(state) {
    clearTimeout(timer);
    command.dataset.state = state;
    label.textContent = states[state].label;
    status.textContent = states[state].announcement;

    if (state === 'copied') timer = window.setTimeout(() => show('ready'), BACK_TO_READY);
  }

  button.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(code.innerText);
      show('copied');
    } catch {
      getSelection()?.selectAllChildren(code);
      show('refused');
    }
  });

  // The visitor pressed the keys we asked for.
  document.addEventListener('copy', () => {
    if (command.dataset.state === 'refused') show('copied');
  });
}

document.querySelectorAll('[data-command]').forEach((command) => setUp(/** @type {HTMLElement} */ (command)));
