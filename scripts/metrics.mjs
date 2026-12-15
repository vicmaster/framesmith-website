// Prints last week's row for docs/metrics.md: npm downloads, and whether the week was quiet.
// For another week, pass its Monday: npm run metrics 2026-11-30

const DAY = 24 * 60 * 60 * 1000;
const PACKAGE = 'framesmith';

const iso = (time) => new Date(time).toISOString().slice(0, 10);

async function read(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`${url} answered ${response.status}`);

  return response.json();
}

function lastMonday() {
  const today = Date.parse(iso(Date.now()));
  const sinceMonday = (new Date(today).getUTCDay() + 6) % 7;

  return today - (sinceMonday + 7) * DAY;
}

const monday = process.argv[2] ? Date.parse(process.argv[2]) : lastMonday();
if (new Date(monday).getUTCDay() !== 1) {
  console.error('A week starts on a Monday. Use a date like 2026-11-30.');
  process.exit(1);
}
const sunday = monday + 6 * DAY;
if (sunday + DAY > Date.now()) {
  console.error(`The week of ${iso(monday)} isn't over yet.`);
  process.exit(1);
}

const { downloads } = await read(`https://api.npmjs.org/downloads/range/${iso(monday)}:${iso(sunday)}/${PACKAGE}`);
const total = downloads.reduce((sum, day) => sum + day.downloads, 0);

// npm publishes a day's count a day or so later, and shows 0 until then.
const missing = downloads.filter((day) => day.downloads === 0).map(({ day }) => day);
if (missing.length) console.error(`npm shows no downloads for ${missing.join(', ')}. If that is recent, run this again tomorrow.\n`);

// A week is quiet when nothing was released in it or in the two days before.
const { time } = await read(`https://registry.npmjs.org/${PACKAGE}`);
const releases = Object.entries(time)
  .filter(([version]) => /^\d/.test(version))
  .filter(([, date]) => Date.parse(date) >= monday - 2 * DAY && Date.parse(date) < sunday + DAY)
  .map(([version]) => version);

const quiet = releases.length ? `No (${releases.join(', ')})` : 'Yes';

console.log(`| ${iso(monday)} | | | | | | | | ${total} | ${quiet} | |`);
