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
  const qualityField = document.getElementById("quality-field");
  const qualityHelp = document.getElementById("quality-help");
  const form = document.getElementById("convert-form");
  const notice = document.getElementById("notice");

  let naturalW = 0;
  let naturalH = 0;
  let ratio = 1;
  const MAX_UPLOAD_BYTES = 20 * 1024 * 1024; // 20 MB

  function setActive(a) { dropzone.classList.toggle("active", a); }

  async function convertHeicToJpeg(blob) {
    // Use heic2any library for conversion
    const conversionResult = await heic2any({
        blob: blob,
        toType: "image/jpeg",
        quality: 0.8
    });
    return conversionResult;
}

  function showNotice(message, type = "error") {
    if (!notice) return;
    notice.textContent = message;
    notice.classList.remove("hidden", "notice--error", "notice--info");
    notice.classList.add(type === "error" ? "notice--error" : "notice--info");
  }

  function clearNotice() {
    if (!notice) return;
    notice.textContent = "";
    notice.classList.add("hidden");
    notice.classList.remove("notice--error", "notice--info");
  }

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
      clearNotice();
      // Allow HEIF/HEIC files in type check
      if (!f.type.startsWith("image/") && !f.name.match(/\.(heic|heif)$/i)) {
          showNotice("Please choose an image file.", "error");
          fileInput.value = "";
          return;
      }
      if (f.size > MAX_UPLOAD_BYTES) {
          const mb = Math.round(f.size / 1024 / 1024);
          showNotice(`File too large (${mb} MB). Max allowed is 20 MB.`, "error");
          fileInput.value = "";
          return;
      }
      
      // Handle HEIF/HEIC files differently
      if (f.type === 'image/heic' || f.type === 'image/heif' || f.name.match(/\.(heic|heif)$/i)) {
          // Convert HEIF to JPEG for preview
          convertHeicToJpeg(f)
              .then(jpegBlob => {
                  const url = URL.createObjectURL(jpegBlob);
                  setPreview(url, f);
              })
              .catch(e => {
                  console.error("HEIC conversion error:", e);
                  showNotice("Failed to preview HEIC image. Converting for download will still work.", "info");
                  // Fallback to placeholder
                  inputPreview.src = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Crect width='100' height='100' fill='%23f1f5f9'/%3E%3Ctext x='50%25' y='50%25' dominant-baseline='middle' text-anchor='middle' font-family='monospace' font-size='12' fill='%2364748b'%3EHEIC%3C/text%3E%3C/svg%3E";
                  inputMeta.textContent = `HEIC/HEIF file detected`;
                  convertBtn.disabled = false;
              });
      } else {
          const url = URL.createObjectURL(f);
          setPreview(url, f);
      }
  }

  function setPreview(url, f) {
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
        updateControlsForFormat();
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
  formatSel.addEventListener("change", () => { updateOutputMeta(); updateControlsForFormat(); });
  lockAspect.addEventListener("change", updateOutputMeta);

  function updateOutputMeta() {
    const w = parseInt(widthInput.value || naturalW || "0", 10);
    const h = parseInt(heightInput.value || naturalH || "0", 10);
    outputMeta.textContent = `Target: ${w}×${h} • ${formatSel.value.toUpperCase()}`;
  }

  function updateControlsForFormat() {
    const fmt = (formatSel.value || "").toLowerCase();
    // Adding gif to formats that don't use quality
    const qualityApplies = ["jpeg", "webp", "avif", "heif"].includes(fmt);
    quality.disabled = !qualityApplies;
    qualityRange.disabled = !qualityApplies;
    if (qualityField) qualityField.classList.toggle("is-disabled", !qualityApplies);
    if (qualityHelp) {
      qualityHelp.textContent = qualityApplies
        ? "Applies to JPG/WEBP/AVIF/HEIF. PNG/SVG/PDF/GIF ignore quality."
        : "Quality not applicable for PNG/SVG/PDF/GIF.";
    }
  }

  // Converting state on submit
  if (form) {
    form.addEventListener("submit", () => {
      clearNotice();
      const original = convertBtn.textContent;
      convertBtn.textContent = "Converting...";
      convertBtn.disabled = true;
      // Re-enable after a short delay so the user can quickly try again if needed
      setTimeout(() => {
        convertBtn.textContent = original;
        convertBtn.disabled = false;
      }, 4000);
    });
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
    clearNotice();
    updateControlsForFormat();
  });

  // Initialize format-dependent controls
  updateControlsForFormat();
})();