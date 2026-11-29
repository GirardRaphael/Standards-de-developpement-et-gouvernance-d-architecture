const terminal = document.querySelector("#terminal");
const output = document.querySelector("#terminal-output");
const command = document.querySelector("#command");
const recordId = "demo-001";
const answer = "amber";
let unlocked = false;

document.querySelector("#open-terminal").addEventListener("click", () => {
  terminal.showModal();
  command.focus();
});

function run(line) {
  switch (line.toLowerCase()) {
    case "help":
      return "files                       List challenge records\nclue demo-001               Read the training clue\nunlock demo-001 <answer>    Submit your answer\nread demo-001               Read the practice record\nclear                       Clear output";
    case "files":
      return `DEMO-001 � Archive transfer � ${unlocked ? "UNLOCKED" : "LOCKED"}`;
    case `clue ${recordId}`:
      return "Training clue: What color is the bottle liquid? Hint: a golden-orange color.";
    case `unlock ${recordId} ${answer}`:
      unlocked = true;
      return "Practice record unlocked. Type read demo-001.";
    case `read ${recordId}`:
      return unlocked
        ? "DEMO-001 � Archive transfer\nPractice location: Training vault 014\nPractice reference: EXERCISE-001"
        : "Record locked. Type clue demo-001.";
    default:
      return line.toLowerCase().startsWith("unlock ")
        ? "Answer or record ID did not match. Type clue demo-001."
        : "Unknown command. Type help.";
  }
}

document.querySelector("#command-form").addEventListener("submit", (event) => {
  event.preventDefault();
  const line = command.value.trim().replace(/\s+/g, " ");
  if (!line) return;
  if (line.toLowerCase() === "clear") {
    output.textContent = "";
  } else {
    output.textContent = `${output.textContent.slice(-12000)}\n> ${line}\n${run(line)}\n`.trimStart();
    output.scrollTop = output.scrollHeight;
  }
  command.value = "";
  command.focus();
});
