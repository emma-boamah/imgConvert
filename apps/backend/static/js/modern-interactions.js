// Modern Interactive Features
document.addEventListener("DOMContentLoaded", () => {
  // Lightbox functionality
  const lightbox = document.getElementById("lightbox")
  const lightboxImage = document.getElementById("lightbox-image")
  const lightboxFormat = document.getElementById("lightbox-format")
  const lightboxSize = document.getElementById("lightbox-size")

  const galleryImages = [
    {
      src: "/placeholder.svg?height=600&width=800",
      format: "JPEG",
      size: "245 KB",
      alt: "JPEG Example",
    },
    {
      src: "/placeholder.svg?height=600&width=800",
      format: "PNG",
      size: "180 KB",
      alt: "PNG Example",
    },
    {
      src: "/placeholder.svg?height=600&width=800",
      format: "WEBP",
      size: "95 KB",
      alt: "WEBP Example",
    },
    {
      src: "/placeholder.svg?height=600&width=800",
      format: "AVIF",
      size: "65 KB",
      alt: "AVIF Example",
    },
  ]

  window.openLightbox = (index) => {
    const image = galleryImages[index]
    lightboxImage.src = image.src
    lightboxImage.alt = image.alt
    lightboxFormat.textContent = image.format
    lightboxFormat.className = `format-badge ${image.format.toLowerCase()}`
    lightboxSize.textContent = image.size
    lightbox.classList.add("active")
    document.body.style.overflow = "hidden"
  }

  window.closeLightbox = () => {
    lightbox.classList.remove("active")
    document.body.style.overflow = ""
  }

  // Enhanced dropzone
  const dropzone = document.getElementById("dropzone")
  const fileInput = document.getElementById("file-input")

  if (dropzone && fileInput) {
    dropzone.addEventListener("click", () => fileInput.click())

    dropzone.addEventListener("dragover", (e) => {
      e.preventDefault()
      dropzone.classList.add("dragover")
    })

    dropzone.addEventListener("dragleave", () => {
      dropzone.classList.remove("dragover")
    })

    dropzone.addEventListener("drop", (e) => {
      e.preventDefault()
      dropzone.classList.remove("dragover")
      const files = e.dataTransfer.files
      if (files.length > 0) {
        fileInput.files = files
        handleFileSelect(files[0])
      }
    })

    fileInput.addEventListener("change", (e) => {
      if (e.target.files.length > 0) {
        handleFileSelect(e.target.files[0])
      }
    })
  }

  // Quality range sync
  const qualityInput = document.getElementById("quality")
  const qualityRange = document.getElementById("quality-range")

  if (qualityInput && qualityRange) {
    qualityInput.addEventListener("input", (e) => {
      qualityRange.value = e.target.value
    })

    qualityRange.addEventListener("input", (e) => {
      qualityInput.value = e.target.value
    })
  }

  // Dimension aspect ratio lock
  const widthInput = document.getElementById("width")
  const heightInput = document.getElementById("height")
  const lockAspect = document.getElementById("lock_aspect")
  let aspectRatio = null

  if (widthInput && heightInput && lockAspect) {
    function updateAspectRatio() {
      if (widthInput.value && heightInput.value) {
        aspectRatio = widthInput.value / heightInput.value
      }
    }

    widthInput.addEventListener("input", (e) => {
      if (lockAspect.checked && aspectRatio && e.target.value) {
        heightInput.value = Math.round(e.target.value / aspectRatio)
      }
    })

    heightInput.addEventListener("input", (e) => {
      if (lockAspect.checked && aspectRatio && e.target.value) {
        widthInput.value = Math.round(e.target.value * aspectRatio)
      }
    })

    // Update aspect ratio when both fields have values
    widthInput.addEventListener("blur", updateAspectRatio)
    heightInput.addEventListener("blur", updateAspectRatio)
  }

  // Smooth scrolling for anchor links
  document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
    anchor.addEventListener("click", function (e) {
      e.preventDefault()
      const target = document.querySelector(this.getAttribute("href"))
      if (target) {
        target.scrollIntoView({
          behavior: "smooth",
          block: "start",
        })
      }
    })
  })

  // File handling function
  function handleFileSelect(file) {
    const inputPreview = document.getElementById("input-preview")
    const inputMeta = document.getElementById("input-meta")
    const convertBtn = document.getElementById("convert-btn")

    if (inputPreview && inputMeta && convertBtn) {
      const reader = new FileReader()
      reader.onload = (e) => {
        inputPreview.src = e.target.result
        inputPreview.style.display = "block"

        // Add this to trigger preview after image loads
        inputPreview.onload = updateOutputPreview;

        // Update metadata
        const sizeKB = (file.size / 1024).toFixed(1)
        const sizeMB = (file.size / (1024 * 1024)).toFixed(2)
        const sizeText = file.size > 1024 * 1024 ? `${sizeMB} MB` : `${sizeKB} KB`

        inputMeta.textContent = `${file.name} • ${sizeText} • ${file.type}`

        // Enable convert button
        convertBtn.disabled = false

        // Update dimensions if image
        if (file.type.startsWith("image/")) {
          const img = new Image()
          img.onload = function () {
            if (widthInput && heightInput) {
              widthInput.placeholder = this.width
              heightInput.placeholder = this.height
              aspectRatio = this.width / this.height
            }
          }
          img.src = e.target.result
        }
      }
      reader.readAsDataURL(file)
    }
  }

  // Output preview functionality
    let lastPreviewURL = null;
    let conversionTimeout = null;

    function updateOutputPreview() {
        const inputImg = document.getElementById('input-preview');
        const outputImg = document.getElementById('output-preview');
        const outputMeta = document.getElementById('output-meta');
        const format = document.getElementById('format').value;
        const previewContainer = outputImg.closest('.preview-container');

        // Clear any existing timeout
        if (conversionTimeout) {
            clearTimeout(conversionTimeout);
            conversionTimeout = null;
        }

        // Show loading state
        previewContainer.classList.add('preview-loading');
        if (outputMeta) {
            outputMeta.textContent = 'Generating preview...';
            outputMeta.style.opacity = '1';
        }

        // Clear previous preview if exists
        if (lastPreviewURL) {
            URL.revokeObjectURL(lastPreviewURL);
            lastPreviewURL = null;
        }

        // Get settings
        const quality = parseInt(document.getElementById('quality').value);
        const width = document.getElementById('width').value;
        const height = document.getElementById('height').value;
        const lockAspect = document.getElementById('lock_aspect').checked;

        // Create canvas for conversion
        const canvas = document.createElement('canvas');
        const ctx = canvas.getContext('2d');

        // Calculate dimensions
        let targetWidth = inputImg.naturalWidth;
        let targetHeight = inputImg.naturalHeight;

        if (width || height) {
            if (lockAspect) {
            const aspect = inputImg.naturalWidth / inputImg.naturalHeight;

            if (width && !height) {
                targetWidth = parseInt(width);
                targetHeight = Math.round(targetWidth / aspect);
            } else if (height && !width) {
                targetHeight = parseInt(height);
                targetWidth = Math.round(targetHeight * aspect);
            } else {
                targetWidth = parseInt(width);
                targetHeight = parseInt(height);
            }
            } else {
                targetWidth = width ? parseInt(width) : targetWidth;
                targetHeight = height ? parseInt(height) : targetHeight;
            }
        }

        canvas.width = targetWidth;
        canvas.height = targetHeight;

        // Draw image with new dimensions
        ctx.drawImage(inputImg, 0, 0, targetWidth, targetHeight);

        // Convert to selected format
        let mimeType;
        switch(format) {
            case 'jpeg': mimeType = 'image/jpeg'; break;
            case 'png': mimeType = 'image/png'; break;
            case 'webp': mimeType = 'image/webp'; break;
            default: mimeType = 'image/png';
        }

        // Generate preview
        canvas.toBlob(blob => {
            // Remove loading state
            previewContainer.classList.remove('preview-loading');
            
            if (!blob) {
                outputMeta.textContent = 'Preview generation failed';
                outputMeta.style.opacity = '1';
                return;
            }

            const url = URL.createObjectURL(blob);
            lastPreviewURL = url;
            outputImg.src = url;

            // Update metadata
            const sizeKB = (blob.size / 1024).toFixed(1);
            outputMeta.textContent = `${targetWidth}×${targetHeight} • ${sizeKB} KB • ${format.toUpperCase()}`;

            // Show success state briefly
            previewContainer.classList.add('preview-success');
                setTimeout(() => {
                    previewContainer.classList.remove('preview-success');
                }, 1000);
            }, mimeType, quality/100);
        }

        // Add event listeners to call updateOutputPreview when settings change
        document.addEventListener('DOMContentLoaded', () => {
        const settingsControls = [
            'format', 'quality', 'quality-range', 'width', 'height', 'lock_aspect'
        ];
        
        settingsControls.forEach(id => {
            const element = document.getElementById(id);
            if (element) {
            element.addEventListener('input', updateOutputPreview);
            }
        });
        
        // Update preview when file is loaded
        document.getElementById('input-preview').addEventListener('load', updateOutputPreview);
    });

  // FAQ accordion enhancement
  document.querySelectorAll(".faq-item").forEach((item) => {
    const summary = item.querySelector(".faq-question")
    summary.addEventListener("click", () => {
      // Close other open items
      document.querySelectorAll(".faq-item[open]").forEach((openItem) => {
        if (openItem !== item) {
          openItem.removeAttribute("open")
        }
      })
    })
  })
})
