document.addEventListener("DOMContentLoaded", () => {
  const button = document.querySelector(".menu-button");
  const nav = document.querySelector(".main-nav");
  if (button && nav) {
    button.addEventListener("click", () => {
      const open = nav.classList.toggle("open");
      button.setAttribute("aria-expanded", String(open));
      button.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    });
  }
  const room = document.querySelector(".room-preview");
  if (room) {
    const source = room.querySelector(".tile-source");
    if (source) room.style.setProperty("--tile-texture", `url("${source.src}")`);
    room.querySelectorAll(".surface-choice").forEach((choice) => {
      choice.addEventListener("click", () => {
        const surface = choice.dataset.surface;
        room.classList.toggle("surface-wall", surface === "wall");
        room.classList.toggle("surface-floor", surface === "floor");
        room.querySelectorAll(".surface-choice").forEach((item) => {
          const active = item === choice;
          item.classList.toggle("is-active", active);
          item.setAttribute("aria-pressed", String(active));
        });
      });
    });
  }
  if ("serviceWorker" in navigator) {
    window.addEventListener("load", () => navigator.serviceWorker.register("/service-worker.js").catch(() => {}));
  }
});
