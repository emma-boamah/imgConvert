(function () {
  const dropzone = document.getElementById("dropzone");
  const fileInput = document.getElementById("file-input");
  const inputPreview = document.getElementById("input-preview");
  const outputPreview = document.getElementById("output-preview");
  const inputMeta = document.getElementById("input-meta");
  const outputMeta = document.getElementById("output-meta");
  const quality = document.getElementById("quality");
  const qualityRange = document.getElementById("quality-range");
  const widthInput = document.getElementById("width");
  const heightInput = document.getElementById("height");
  const lockAspect = document.getElementById("lock_aspect");
  const convertBtn = document.getElementById("convert-btn");
  const resetBtn = document.getElementById("reset-btn");
  const formatSel = document.getElementById("format");

  let naturalW = 0;
  let naturalH = 0;
  let ratio = 1;

  function setActive(a) { dropzone.classList.toggle("active", a); }

  dropzone.addEventListener("click", () => fileInput.click());
  dropzone.addEventListener("keydown", (e) => {
    if (e.key === "Enter" || e.key === " ") { e.preventDefault(); fileInput.click(); }
  });
  dropzone.addEventListener("dragover", (e) => { e.preventDefault(); setActive(true); });
  dropzone.addEventListener("dragleave", (e) => { e.preventDefault(); setActive(false); });
  dropzone.addEventListener("drop", (e) => {
    e.preventDefault(); setActive(false);
    const f = e.dataTransfer.files && e.dataTransfer.files[0];
    if (f) { fileInput.files = e.dataTransfer.files; handleFile(f); }
  });

  fileInput.addEventListener("change", (e) => {
    const f = e.target.files && e.target.files[0];
    if (f) handleFile(f);
  });

  function handleFile(f) {
    if (!f.type.startsWith("image/")) {
      alert("Please choose an image file.");
      fileInput.value = "";
      return;
    }
    const url = URL.createObjectURL(f);
    inputPreview.src = url;
    inputPreview.onload = () => {
      naturalW = inputPreview.naturalWidth || 0;
      naturalH = inputPreview.naturalHeight || 0;
      ratio = naturalW && naturalH ? naturalH / naturalW : 1;
      inputMeta.textContent = `Detected: ${naturalW}×${naturalH} • ${f.type}`;
      widthInput.value = naturalW || "";
      heightInput.value = naturalH || "";
      convertBtn.disabled = false;
      // Show the same as a rough "output preview" until converted
      outputPreview.src = url;
      outputMeta.textContent = `Target: ${widthInput.value || naturalW}×${heightInput.value || naturalH} • ${formatSel.value.toUpperCase()}`;
    };
  }

  // Quality sync range <-> number
  qualityRange.addEventListener("input", () => { quality.value = qualityRange.value; });
  quality.addEventListener("input", () => { qualityRange.value = quality.value; });

  // Keep aspect ratio if checked
  widthInput.addEventListener("input", () => {
    const w = parseInt(widthInput.value || "0", 10);
    if (lockAspect.checked && w > 0 && ratio > 0) {
      heightInput.value = Math.round(w * ratio);
    }
    updateOutputMeta();
  });
  heightInput.addEventListener("input", () => {
    const h = parseInt(heightInput.value || "0", 10);
    if (lockAspect.checked && h > 0 && ratio > 0) {
      widthInput.value = Math.round(h / ratio);
    }
    updateOutputMeta();
  });
  formatSel.addEventListener("change", updateOutputMeta);
  lockAspect.addEventListener("change", updateOutputMeta);

  function updateOutputMeta() {
    const w = parseInt(widthInput.value || naturalW || "0", 10);
    const h = parseInt(heightInput.value || naturalH || "0", 10);
    outputMeta.textContent = `Target: ${w}×${h} • ${formatSel.value.toUpperCase()}`;
  }

  resetBtn.addEventListener("click", () => {
    fileInput.value = "";
    inputPreview.removeAttribute("src");
    outputPreview.removeAttribute("src");
    inputMeta.textContent = "";
    outputMeta.textContent = "Select options then Convert to download.";
    widthInput.value = "";
    heightInput.value = "";
    convertBtn.disabled = true;
  });
})();