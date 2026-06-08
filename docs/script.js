window.addEventListener("DOMContentLoaded", () => {
  if (window.lucide) {
    window.lucide.createIcons();
  }

  document.querySelectorAll(".copy-button").forEach((button) => {
    button.addEventListener("click", async () => {
      const code = button.parentElement?.querySelector("code")?.textContent ?? "";
      try {
        await navigator.clipboard.writeText(code.trim());
        button.classList.add("copied");
        button.setAttribute("title", "Copied");
        window.setTimeout(() => {
          button.classList.remove("copied");
          button.setAttribute("title", "Copy");
        }, 1400);
      } catch {
        button.setAttribute("title", "Copy failed");
      }
    });
  });
});

