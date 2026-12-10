// Dark-mode toggle (the initial theme is set inline in <head>).
document.getElementById("theme-toggle")?.addEventListener("click", () => {
  const dark = document.documentElement.classList.toggle("dark");
  localStorage.theme = dark ? "dark" : "light";
});

// Citation dialogs use the native <dialog> element, which handles Esc,
// focus and the backdrop for us.
document.addEventListener("click", async (e) => {
  const opener = e.target.closest("[data-dialog]");
  if (opener) {
    document.getElementById(opener.dataset.dialog)?.showModal();
    return;
  }

  const copy = e.target.closest("[data-copy]");
  if (copy && !copy.disabled) {
    const text = copy.closest("dialog").querySelector("code").textContent;
    const label = copy.textContent;
    copy.disabled = true;
    try {
      await navigator.clipboard.writeText(text);
      copy.textContent = "Copied!";
    } catch {
      copy.textContent = "Couldn't copy";
    }
    setTimeout(() => { copy.textContent = label; copy.disabled = false; }, 1200);
    return;
  }

  // A click on the dialog element itself (not its body) is a backdrop click.
  if (e.target instanceof HTMLDialogElement) e.target.close();
});
