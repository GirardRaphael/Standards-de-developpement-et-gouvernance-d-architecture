const byId = (id) => document.getElementById(id);
const folder = byId("folder");
const index = byId("case-index");
const dialog = byId("decoder");
const keyForm = byId("key-form");
const riddleForm = byId("riddle-form");
const paper = byId("dossier-paper");
const feedback = byId("feedback");
const tiers = new Map([["press-pass", "Viewer"], ["studio-pass", "Reviewer"], ["vault-pass", "Host admin"]]);
const records = [
  ["demo-001", "Midnight master tape", "Two takes of an invented single carry the same track number.", "Studio B � shelf 04", "MST-41 � alternate chorus"],
  ["demo-002", "Rooftop video storyboard", "A music-video shoot moved indoors after a rain forecast.", "Production cabinet � tray 09", "VID-22 � revised shot order"],
  ["demo-003", "Label launch guest list", "Two versions of a release-night invitation were printed.", "Events desk � drawer 06", "EVT-08 � corrected room number"],
  ["demo-004", "Tour wardrobe inventory", "A silver jacket was logged under two costume numbers.", "Wardrobe room � rack 12", "WRD-13 � duplicate inventory tag"],
  ["demo-005", "Unreleased remix notes", "An engineer archived three mixes with different endings.", "Mix room � cabinet 02", "RMX-06 � extended outro"],
  ["demo-006", "Listening-party schedule", "The rehearsal schedule lists an extra soundcheck.", "Archive annex � box 23", "LST-19 � private rehearsal slot"],
];
let selected;
let tier;

function toggleFolder(open) {
  folder.setAttribute("aria-expanded", String(open));
  byId("folder-stage").classList.toggle("opened", open);
  index.hidden = !open;
  if (open) index.querySelector("h1").focus();
  else folder.focus();
}

folder.addEventListener("click", () => toggleFolder(folder.getAttribute("aria-expanded") !== "true"));
byId("close-folder").addEventListener("click", () => toggleFolder(false));

for (const record of records) {
  const [id, title] = record;
  const item = document.createElement("li");
  const button = document.createElement("button");
  const label = document.createElement("small");
  const heading = document.createElement("strong");
  label.textContent = id.toUpperCase();
  heading.textContent = title;
  button.type = "button";
  button.append(label, heading);
  button.addEventListener("click", () => {
    selected = record;
    tier = undefined;
    keyForm.reset();
    riddleForm.reset();
    keyForm.hidden = false;
    riddleForm.hidden = true;
    paper.hidden = true;
    paper.querySelectorAll("dd").forEach((field) => { field.textContent = ""; });
    feedback.textContent = "";
    byId("decoder-title").textContent = title;
    dialog.showModal();
    byId("training-key").focus();
  });
  item.append(button);
  byId("record-index").append(item);
}

function combinationFor(id) {
  const first = Number(id.slice(-1)) * 4 + 1;
  return [first, first + 2, first + 4].map((number) => String(number).padStart(2, "0"));
}

keyForm.addEventListener("submit", (event) => {
  event.preventDefault();
  tier = tiers.get(byId("training-key").value.trim());
  byId("training-key").value = "";
  if (!tier) {
    feedback.textContent = "Unknown role key. Check the training keys.";
    return;
  }
  keyForm.hidden = true;
  riddleForm.hidden = false;
  const [first] = combinationFor(selected[0]);
  byId("riddle").textContent = `Clearance: ${tier}. The safe starts at ${first}. Each turn advances two marks. Enter the three two-digit stops with hyphens.`;
  feedback.textContent = "";
  byId("combination").focus();
});

function field(id, value, visible) {
  const element = byId(id);
  element.textContent = visible ? value : "Redacted";
  element.classList.toggle("blackout", !visible);
}

riddleForm.addEventListener("submit", (event) => {
  event.preventDefault();
  if (!selected || !tier) return;
  const [id, title, summary, location, reference] = selected;
  if (byId("combination").value.trim() !== combinationFor(id).join("-")) {
    feedback.textContent = "The safe is still locked. Check the three stops.";
    return;
  }
  byId("paper-id").textContent = id.toUpperCase();
  byId("paper-title").textContent = title;
  byId("paper-summary").textContent = summary;
  byId("paper-clearance").textContent = `Clearance: ${tier}`;
  field("paper-location", location, tier !== "Viewer");
  field("paper-reference", reference, tier === "Host admin");
  riddleForm.hidden = true;
  paper.hidden = false;
  feedback.textContent = "Case opened.";
  paper.scrollIntoView({ block: "nearest" });
});
