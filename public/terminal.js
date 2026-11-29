const terminal = document.querySelector("#terminal");
const output = document.querySelector("#terminal-output");
const command = document.querySelector("#command");
const keyInput = document.querySelector("#training-key");
const tiers = new Map([["press-pass", "Viewer"], ["studio-pass", "Reviewer"], ["vault-pass", "Host admin"]]);
const records = [
  ["demo-001", "Midnight master tape", "Two takes of an invented single carry the same track number.", "Studio B � shelf 04", "MST-41 � alternate chorus"],
  ["demo-002", "Rooftop video storyboard", "A music-video shoot moved indoors after a rain forecast.", "Production cabinet � tray 09", "VID-22 � revised shot order"],
  ["demo-003", "Label launch guest list", "Two versions of a release-night invitation were printed.", "Events desk � drawer 06", "EVT-08 � corrected room number"],
  ["demo-004", "Tour wardrobe inventory", "A silver jacket was logged under two costume numbers.", "Wardrobe room � rack 12", "WRD-13 � duplicate inventory tag"],
  ["demo-005", "Unreleased remix notes", "An engineer archived three mixes with different endings.", "Mix room � cabinet 02", "RMX-06 � extended outro"],
  ["demo-006", "Listening-party schedule", "The rehearsal schedule lists an extra soundcheck.", "Archive annex � box 23", "LST-19 � private rehearsal slot"],
];
let tier;
const opened = new Set();

const list = document.querySelector("#record-index");
for (const [id, title] of records) {
  const row = document.createElement("li");
  row.textContent = `${id.toUpperCase()} � ${title}`;
  list.append(row);
}

document.querySelector("#open-terminal").addEventListener("click", () => {
  terminal.showModal();
  (tier ? command : keyInput).focus();
});

document.querySelector("#key-form").addEventListener("submit", (event) => {
  event.preventDefault();
  tier = tiers.get(keyInput.value.trim());
  keyInput.value = "";
  opened.clear();
  document.querySelector("#clearance").textContent = tier ? `Clearance: ${tier}` : "No clearance";
  output.textContent = tier
    ? `Training key accepted. Clearance: ${tier}. Type files to see the index.`
    : "Unknown training key. Use one of the sample keys above.";
  if (tier) command.focus();
});

function run(line) {
  const [action, id, extra] = line.toLowerCase().split(" ");
  if (action === "help" && !id) return "files � clearance � unlock <id> � read <id> � clear";
  if (!tier) return "Enter a training key before opening records.";
  if (action === "clearance" && !id) return `Clearance: ${tier}`;
  if (action === "files" && !id) {
    return records.map(([key, title]) => `${key.toUpperCase()} � ${title} � ${opened.has(key) ? "OPEN" : "LOCKED"}`).join("\n");
  }
  if (extra || !["unlock", "read"].includes(action)) return "Unknown command. Type help.";
  const record = records.find(([key]) => key === id);
  if (!record) return "Unknown record ID. Type files.";
  if (action === "unlock") {
    opened.add(id);
    return `Record unlocked for ${tier}. Type read ${id}.`;
  }
  if (!opened.has(id)) return `Record locked. Type unlock ${id} first.`;
  const [, title, summary, location, reference] = record;
  return [
    `${id.toUpperCase()} � ${title}`,
    summary,
    `Archive location: ${tier === "Viewer" ? "[REDACTED]" : location}`,
    `Internal reference: ${tier === "Host admin" ? reference : "[REDACTED]"}`,
  ].join("\n");
}

document.querySelector("#command-form").addEventListener("submit", (event) => {
  event.preventDefault();
  const line = command.value.trim().replace(/\s+/g, " ");
  if (!line) return;
  output.textContent = line.toLowerCase() === "clear"
    ? ""
    : `${output.textContent.slice(-12000)}\n> ${line}\n${run(line)}\n`.trimStart();
  output.scrollTop = output.scrollHeight;
  command.value = "";
  command.focus();
});
