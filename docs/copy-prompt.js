const promptText = document.querySelector("#agent-prompt-text");
const button = document.querySelector(".copy-prompt");
const status = document.querySelector(".copy-status");

if (navigator.clipboard?.writeText) {
  button.hidden = false;
  button.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(promptText.value);
      status.textContent = "Prompt copied.";
    } catch {
      promptText.focus();
      promptText.select();
      status.textContent = "Prompt selected. Copy it using your keyboard or browser menu.";
    }
  });
}
