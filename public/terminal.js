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

let folderMoving = false;

function animatePart(part, frames, duration, delay = 0) {
  const animation = part.animate(frames, {
    duration, delay, easing: "cubic-bezier(.2,.7,.25,1)", fill: "both",
  });
  return animation.finished;
}

async function toggleFolder(open) {
  if (folderMoving) return;
  folderMoving = true;
  folder.setAttribute("aria-expanded", String(open));
  const stage = byId("folder-stage");
  const motion = !matchMedia("(prefers-reduced-motion: reduce)").matches;
  const cover = folder.querySelector(".cover");
  const clip = folder.querySelector(".clip");
  const clipOff = "translate(110%, 130%) rotate(24deg)";
  const coverOff = "rotateY(-175deg)";
  const play = (element, frames, duration, delay) =>
    motion ? animatePart(element, frames, duration, delay) : Promise.resolve();

  if (open) {
    index.hidden = false;
    index.inert = true;
    index.classList.add("laying-out");
    stage.classList.add("unfolding");
  } else {
    index.inert = true;
    folder.focus();
  }
  const bounds = folder.getBoundingClientRect();
  const papers = Array.from(byId("record-index").children);
  const paperFrames = papers.map((sheet) => {
    const rect = sheet.getBoundingClientRect();
    const x = bounds.left + (bounds.width - rect.width) / 2 - rect.left;
    const y = bounds.top + (bounds.height - rect.height) / 2 - rect.top;
    return [
      { transform: `translate(${x}px,${y}px) rotate(-7deg) scale(.82)`, opacity: 0 },
      { transform: "translate(0,0) rotate(0) scale(1)", opacity: 1 },
    ];
  });
  if (open) {
    await play(clip, [{ transform: "none" }, { transform: clipOff }], 270);
    await play(cover, [{ transform: "none" }, { transform: coverOff }], 530);
    stage.classList.add("opened");
    index.classList.remove("laying-out");
    await Promise.all(papers.map((sheet, i) => play(sheet, paperFrames[i], 400, i * 56)));
    index.inert = false;
    index.querySelector("h1").focus();
  } else {
    await Promise.all(papers.map((sheet, i) =>
      play(sheet, paperFrames[i].reverse(), 330, (papers.length - 1 - i) * 42)));
    index.hidden = true;
    await play(cover, [{ transform: coverOff }, { transform: "none" }], 440);
    await play(clip, [{ transform: clipOff }, { transform: "none" }], 230);
    stage.classList.remove("opened", "unfolding");
  }
  [cover, clip, ...papers].forEach((element) =>
    element.getAnimations().forEach((animation) => animation.cancel()));
  folderMoving = false;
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
    byId("request-tools").hidden = true;
    byId("request-tools").open = false;
    byId("request-form").reset();
    byId("request-result").textContent = "";
    paper.querySelectorAll("dd").forEach((field) => { field.textContent = ""; });
    feedback.textContent = "";
    byId("decoder-title").textContent = title;
    dialog.showModal();
    byId("training-key").focus();
  });
  item.append(button);
  byId("record-index").append(item);
}

const riddles = {
  "demo-001": ["The producer recorded 4 takes per reel on 3 reels, then discarded 2 takes. First stop: takes kept. Second: double that number. Third: the sum of the first two.", "10-20-30"],
  "demo-002": ["The storyboard has 18 frames. One third are exterior shots. First stop: exterior shots. Second: interior shots. Third: multiply the two counts.", "06-12-72"],
  "demo-003": ["The guest list has 24 names across three equal tables. First stop: seats per table. Second: seats for two tables. Third: seats left if five guests cancel.", "08-16-19"],
  "demo-004": ["The jacket tag reads SILVER. Use A=1, B=2, and so on. First stop: the first letter. Second: the last letter. Third: number of letters in the tag.", "19-18-06"],
  "demo-005": ["One remix lasts 2 minutes 40 seconds and the other 3 minutes 15 seconds. First stop: seconds in the shorter mix's seconds field. Second: seconds in the longer mix's seconds field. Third: the difference in their total lengths, in seconds.", "40-15-35"],
  "demo-006": ["Soundcheck starts at 18:45. It lasts 35 minutes, followed by a 20-minute reset. In 24-hour time, use the hour when soundcheck ends, the minutes when it ends, then the minutes when the reset ends.", "19-20-40"],
};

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
  const [clue] = riddles[selected[0]];
  byId("riddle").textContent = `Clearance: ${tier}. ${clue} Write three two-digit numbers separated by hyphens.`;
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
  if (byId("combination").value.trim() !== riddles[id][1]) {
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
  byId("request-tools").hidden = false;
  feedback.textContent = "Case opened.";
  paper.scrollIntoView({ block: "nearest" });
});

let previousCommand;

byId("decoder").addEventListener("close", () => {
  byId("request-token").value = "";
  previousCommand = undefined;
});

byId("request-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const submit = byId("request-submit");
  if (!selected || submit.disabled) return;
  const token = byId("request-token").value.trim();
  const fields = {
    operation: byId("request-action").value,
    record: selected[0],
    request_id: byId("request-id").value.trim(),
    status: byId("request-status").value,
    text: byId("request-text").value.trim(),
  };
  const fingerprint = JSON.stringify(fields);
  const key = previousCommand?.fingerprint === fingerprint
    ? previousCommand.key
    : crypto.randomUUID();
  previousCommand = { fingerprint, key };
  const result = byId("request-result");
  submit.disabled = true;
  result.textContent = "Envoi en cours.";
  try {
    const response = await fetch("/api/requests", {
      method: "POST",
      headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
      body: JSON.stringify({ ...fields, key }),
    });
    if (!(response.headers.get("content-type") || "").includes("application/json")) {
      result.textContent = "Le serveur des demandes est indisponible sur ce d�ploiement.";
      return;
    }
    const data = await response.json();
    result.textContent = JSON.stringify(data, null, 2);
  } catch {
    result.textContent = "Connexion interrompue. Tu peux r�essayer la m�me commande.";
  } finally {
    submit.disabled = false;
  }
});
