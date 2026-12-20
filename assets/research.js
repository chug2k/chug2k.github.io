// Each link still opens the PDF directly when JavaScript is off or the reader is bypassed.
(() => {
  let activeLink, reader;

  function closeReader(restoreFocus = true) {
    reader.remove();
    activeLink.setAttribute("aria-expanded", "false");
    activeLink.removeAttribute("aria-controls");
    if (restoreFocus) activeLink.focus();
    activeLink = reader = null;
  }

  function showReader(link, focus = false) {
    const files = link.closest(".research-files");
    if (activeLink !== link) {
      if (reader) closeReader(false);
      activeLink = link;
      reader = document.createElement("iframe");
      reader.id = reader.className = "pdf-reader";
      reader.title = link.dataset.readPdf;
      reader.dataset.pdf = link.href;
      reader.src = "/assets/pdfjs/reader.html?v=2";
      reader.addEventListener("close", () => closeReader(), { once: true });
      link.setAttribute("aria-expanded", "true");
      link.setAttribute("aria-controls", reader.id);
      files.after(reader);
    }
    if (focus) {
      files.scrollIntoView({ block: "start" });
      reader.scrollIntoView({ block: "nearest" });
      const pages = reader.contentDocument?.getElementById("pages");
      (pages && !pages.hidden ? pages : reader).focus({ preventScroll: true });
    }
  }

  for (const link of document.querySelectorAll(".research-study [data-read-pdf]")) {
    link.setAttribute("aria-expanded", "false");
    link.addEventListener("click", event => {
      if (event.button || event.metaKey || event.ctrlKey || event.altKey || event.shiftKey) return;
      event.preventDefault();
      showReader(link, true);
    });
  }

  // Keep the study title in view on arrival. A version bookmark opens that edition instead.
  const target = document.getElementById(location.hash.slice(1));
  const edition = target?.closest(".version-history li") || document.querySelector(".post-heading");
  const paper = edition?.querySelector(".research-files > :first-child [data-read-pdf]");
  if (paper) showReader(paper);
})();
