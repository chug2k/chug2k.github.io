// Each link still opens the PDF directly when JavaScript is off or the reader is bypassed.
(() => {
  let activeLink, reader;

  function closeReader() {
    reader.remove();
    activeLink.setAttribute("aria-expanded", "false");
    activeLink.removeAttribute("aria-controls");
    activeLink.focus({ preventScroll: true });
    activeLink = reader = null;
  }

  for (const link of document.querySelectorAll(".research-study [data-read-pdf]")) {
    link.setAttribute("aria-expanded", "false");
    link.addEventListener("click", event => {
      if (event.button || event.metaKey || event.ctrlKey || event.altKey || event.shiftKey) return;
      event.preventDefault();
      if (activeLink === link) return closeReader();
      if (reader) closeReader();

      activeLink = link;
      reader = document.createElement("iframe");
      reader.id = reader.className = "pdf-reader";
      reader.title = link.dataset.readPdf;
      reader.dataset.pdf = link.href;
      reader.src = "/assets/pdfjs/reader.html";
      reader.addEventListener("close", closeReader, { once: true });
      link.setAttribute("aria-expanded", "true");
      link.setAttribute("aria-controls", reader.id);
      const files = link.closest(".research-files");
      files.after(reader);
      files.scrollIntoView({ block: "start" });
      reader.scrollIntoView({ block: "nearest" });
      reader.focus({ preventScroll: true });
    });
  }
})();
