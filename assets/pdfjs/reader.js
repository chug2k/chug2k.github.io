// The embedded reader owns its scrolling, styles and worker. Only the study page supplies a URL.
const frame = window.frameElement;
const byId = id => document.getElementById(id);
const pages = byId("pages");
const message = byId("status");
const number = byId("number");

function closeReader() {
  frame.dispatchEvent(new Event("close"));
}

function failed() {
  pages.hidden = true;
  message.hidden = false;
  message.textContent = "Couldn’t display this PDF. ";
  const link = byId("open").cloneNode();
  link.removeAttribute("id");
  link.textContent = "Open it in a new tab";
  message.append(link);
}

async function readDocument(url) {
  const { getDocument, GlobalWorkerOptions, EventBus, PDFViewer, PDFLinkService,
          LinkTarget, AnnotationEditorType, AnnotationMode } = await import("./viewer.mjs");
  GlobalWorkerOptions.workerSrc = "/assets/pdfjs/pdf.worker.min.mjs";
  const pdf = await getDocument({
    url, useWasm: false, standardFontDataUrl: new URL("standard_fonts/", location.href).href,
  }).promise;
  const eventBus = new EventBus();
  const linkService = new PDFLinkService({ eventBus, externalLinkTarget: LinkTarget.BLANK });
  const viewer = new PDFViewer({
    container: pages, eventBus, linkService, removePageBorders: true,
    annotationEditorMode: AnnotationEditorType.DISABLE, annotationMode: AnnotationMode.ENABLE,
  });
  linkService.setViewer(viewer);
  linkService.setDocument(pdf);
  byId("total").textContent = pdf.numPages;

  function updatePage() {
    number.value = viewer.currentPageNumber;
    byId("previous").disabled = viewer.currentPageNumber === 1;
    byId("next").disabled = viewer.currentPageNumber === pdf.numPages;
  }
  function fit() { viewer.currentScaleValue = "page-width"; }
  eventBus.on("pagesinit", () => {
    pages.hidden = false;
    message.hidden = true;
    fit();
    updatePage();
    for (const id of ["number", "smaller", "fit", "larger"]) byId(id).disabled = false;
    if (frame.ownerDocument.activeElement === frame) pages.focus({ preventScroll: true });
  });
  eventBus.on("pagechanging", updatePage);
  eventBus.on("pagerendered", event => { if (event.error) failed(); });
  byId("previous").onclick = () => viewer.previousPage();
  byId("next").onclick = () => viewer.nextPage();
  byId("smaller").onclick = () => viewer.decreaseScale();
  byId("fit").onclick = fit;
  byId("larger").onclick = () => viewer.increaseScale();
  number.addEventListener("focus", () => number.select());
  number.addEventListener("keydown", event => { if (event.key === "Enter") number.blur(); });
  number.addEventListener("change", () => {
    const page = Number(number.value);
    if (Number.isInteger(page) && page >= 1 && page <= pdf.numPages) viewer.currentPageNumber = page;
    updatePage();
  });
  new ResizeObserver(() => {
    if (pages.clientWidth && viewer.currentScaleValue === "page-width") fit();
  }).observe(pages);
  viewer.setDocument(pdf);
}

if (frame?.dataset.pdf) {
  document.title = frame.title;
  byId("close").onclick = closeReader;
  document.addEventListener("keydown", event => { if (event.key === "Escape") closeReader(); });
  byId("open").href = frame.dataset.pdf;
  readDocument(frame.dataset.pdf).catch(failed);
} else {
  location.replace("/research/");
}
