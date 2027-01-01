/* Local page previews; the published PDFs remain the authoritative documents. */
(() => {
  const selector = document.getElementById("cv-edition");
  if (!selector) return;
  const previous = document.getElementById("cv-previous");
  const next = document.getElementById("cv-next");
  const counter = document.getElementById("cv-page-counter");
  const image = document.getElementById("cv-page-image");
  const enlarged = document.getElementById("cv-page-enlarge");
  const download = document.getElementById("cv-pdf-download");
  const editions = {
    synthese: ["CV_Mael_Rolland_Synthese.pdf", 2],
    cnu05: ["CV_Mael_Rolland_CNU05.pdf", 8],
    cnu19: ["CV_Mael_Rolland_CNU19.pdf", 8]
  };
  let number = 1;
  const french = document.documentElement.lang === "fr";

  function update() {
    const [filename, total] = editions[selector.value];
    const label = selector.options[selector.selectedIndex].textContent;
    const url = "assets/img/cv-preview/" + selector.value + "-" + number + ".webp";
    counter.textContent = "Page " + number + " / " + total;
    image.alt = label + " — page " + number + " / " + total;
    image.src = url;
    enlarged.href = url;
    enlarged.setAttribute("aria-label", (french ? "Agrandir : " : "Enlarge: ") + image.alt);
    download.href = "assets/pdf/" + filename;
    previous.disabled = number <= 1;
    next.disabled = number >= total;
  }

  selector.addEventListener("change", () => { number = 1; update(); });
  previous.addEventListener("click", () => { if (number > 1) { number--; update(); } });
  next.addEventListener("click", () => { if (number < editions[selector.value][1]) { number++; update(); } });
  update();
})();
