// Modern Interactive Features
document.addEventListener("DOMContentLoaded", () => {
  // --- Conversion and Preview Flow ---
  const convertForm = document.getElementById("convert-form");
  const outputPreview = document.getElementById("output-preview");
  const outputMeta = document.getElementById("output-meta");
  const downloadBar = document.getElementById("download-bar");
  const downloadBtn = document.getElementById("download-converted-btn");
  const convertBtn = document.getElementById("convert-btn");
  const convertBtnLabel = document.getElementById("convert-btn-label");
  let previewUrl = null;

  if (convertForm && outputPreview && outputMeta && downloadBar && downloadBtn && convertBtn && convertBtnLabel) {
    convertForm.addEventListener("submit", function(e) {
      e.preventDefault();
      outputMeta.textContent = "Converting...";
      outputPreview.style.display = "none";
      downloadBar.style.display = "none";
      convertBtnLabel.textContent = "Converting...";
      convertBtn.disabled = true;

      const formData = new FormData(convertForm);
      fetch(convertForm.action, {
        method: "POST",
        body: formData,
        headers: { "X-CSRFToken": formData.get("csrfmiddlewaretoken") }
      })
      .then(res => res.text())
      .then(data => {
        let info = JSON.parse(data.replace(/'/g, '"'));
        previewUrl = info.preview_url;
        outputPreview.src = previewUrl;
        outputPreview.style.display = "block";
        outputMeta.textContent = `Format: ${info.ext.toUpperCase()} • Size: ${info.size}`;
        downloadBar.style.display = "block";
        convertBtnLabel.textContent = "Download";
        convertBtn.disabled = false;
        // Change button to download mode
        convertBtn.onclick = function(ev) {
          ev.preventDefault();
          window.location.href = "/converter/download/";
          convertBtnLabel.textContent = "Download";
        };
      })
      .catch(() => {
        outputMeta.textContent = "Conversion failed. Please try again.";
        convertBtnLabel.textContent = "Convert";
        convertBtn.disabled = false;
      });
    });
    // Reset button restores original state
    const resetBtn = document.getElementById("reset-btn");
    if (resetBtn) {
      resetBtn.addEventListener("click", function() {
        outputPreview.style.display = "none";
        outputMeta.textContent = "Configure options and convert to preview";
        downloadBar.style.display = "none";
        convertBtnLabel.textContent = "Convert";
        convertBtn.disabled = true;
        convertBtn.onclick = null;
      });
    }
  }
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

  // Enhanced blog article interactions
  const formatData = {
    jpeg: {
      size: "245 KB",
      quality: "Good",
      transparency: "No",
      image: "/placeholder.svg?height=300&width=400",
    },
    png: {
      size: "380 KB",
      quality: "Excellent",
      transparency: "Yes",
      image: "/placeholder.svg?height=300&width=400",
    },
    webp: {
      size: "160 KB",
      quality: "Excellent",
      transparency: "Yes",
      image: "/placeholder.svg?height=300&width=400",
    },
    avif: {
      size: "110 KB",
      quality: "Superior",
      transparency: "Yes",
      image: "/placeholder.svg?height=300&width=400",
    },
  }

  // Format tab switching
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      // Remove active class from all tabs
      document.querySelectorAll(".tab-btn").forEach((tab) => tab.classList.remove("active"))

      // Add active class to clicked tab
      btn.classList.add("active")

      // Update format preview
      const format = btn.dataset.format
      const data = formatData[format]

      if (data) {
        document.getElementById("format-demo-image").src = data.image
        document.getElementById("format-size").textContent = data.size
        document.getElementById("format-quality").textContent = data.quality
        document.getElementById("format-transparency").textContent = data.transparency
      }
    })
  })

  // Interactive compression demo
  const demoQuality = document.getElementById("demo-quality")
  const qualityValue = document.getElementById("quality-value")
  const demoSize = document.getElementById("demo-size")

  if (demoQuality && qualityValue && demoSize) {
    demoQuality.addEventListener("input", (e) => {
      const quality = e.target.value
      qualityValue.textContent = quality

      // Simulate file size changes based on quality
      const baseSize = 350
      const calculatedSize = Math.round(baseSize * (quality / 100) * 0.8 + baseSize * 0.2)
      demoSize.textContent = `${calculatedSize} KB`
    })
  }

  // Format card hover effects
  document.querySelectorAll(".format-card").forEach((card) => {
    card.addEventListener("mouseenter", () => {
      card.style.transform = "translateY(-8px) scale(1.02)"
    })

    card.addEventListener("mouseleave", () => {
      card.style.transform = "translateY(0) scale(1)"
    })
  })

  // Quality example interactions
  document.querySelectorAll(".quality-item").forEach((item) => {
    item.addEventListener("click", () => {
      // Remove active state from all items
      document.querySelectorAll(".quality-item").forEach((qi) => qi.classList.remove("active"))

      // Add active state to clicked item
      item.classList.add("active")

      // Could update main demo image here
      const quality = item.dataset.quality
      console.log(`Selected quality: ${quality}%`)
    })
  })

  // Smooth reveal animations for content sections
  const observerOptions = {
    threshold: 0.1,
    rootMargin: "0px 0px -50px 0px",
  }

  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.style.opacity = "1"
        entry.target.style.transform = "translateY(0)"
      }
    })
  }, observerOptions)

  // Observe all content sections
  document.querySelectorAll(".content-section").forEach((section) => {
    section.style.opacity = "0"
    section.style.transform = "translateY(20px)"
    section.style.transition = "opacity 0.6s ease, transform 0.6s ease"
    observer.observe(section)
  })

  // Enhanced chart animations
  document.querySelectorAll(".chart-bar .bar").forEach((bar) => {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            // Trigger width animation
            const targetWidth = bar.style.width
            bar.style.width = "0%"
            setTimeout(() => {
              bar.style.width = targetWidth
            }, 100)
          }
        })
      },
      { threshold: 0.5 },
    )

    observer.observe(bar)
  })

  // Performance bar animations
  document.querySelectorAll(".performance-visual").forEach((visual) => {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            const qualityBar = visual.querySelector(".quality-bar")
            const sizeBar = visual.querySelector(".size-bar")

            // Store original heights
            const qualityHeight = qualityBar.style.height
            const sizeHeight = sizeBar.style.height

            // Reset and animate
            qualityBar.style.height = "0%"
            sizeBar.style.height = "0%"

            setTimeout(() => {
              qualityBar.style.height = qualityHeight
              sizeBar.style.height = sizeHeight
            }, 200)
          }
        })
      },
      { threshold: 0.5 },
    )

    observer.observe(visual)
  })

  // --- Modern Tip Widget Logic ---
  window.tips = window.tipsFromDjango || [
    { content: "Did you know? You can convert images to WebP for smaller file sizes!", category: "Image" }
  ];
  let currentTipIndex = 0;

  function renderTipIndicators() {
    const indicatorsContainer = document.querySelector('.tip-of-the-day-card .flex.gap-1');
    if (!indicatorsContainer) return;
    indicatorsContainer.innerHTML = '';
    window.tips.forEach((_, idx) => {
      const dot = document.createElement('span');
      dot.className = 'tip-indicator' + (idx === currentTipIndex ? ' tip-indicator-active' : '');
      indicatorsContainer.appendChild(dot);
    });
  }

  function updateTip() {
    const tipContent = document.getElementById('tipContent');
    const tipCategory = document.querySelector('.tip-category');
    if (!tipContent || !tipCategory) return;
    // Fade out
    tipContent.style.transition = 'opacity 0.4s cubic-bezier(.4,2,.3,1)';
    tipContent.style.opacity = '0';
    setTimeout(() => {
      tipContent.textContent = window.tips[currentTipIndex].content;
      tipCategory.textContent = window.tips[currentTipIndex].category || "Image";
      renderTipIndicators();
      // Fade in
      tipContent.classList.remove('tip-slide-in');
      tipContent.style.opacity = '1';
      setTimeout(() => tipContent.classList.add('tip-slide-in'), 50);
    }, 350);
  }

  window.nextTip = function() {
    currentTipIndex = (currentTipIndex + 1) % window.tips.length;
    updateTip();
  };
  window.previousTip = function() {
    currentTipIndex = (currentTipIndex - 1 + window.tips.length) % window.tips.length;
    updateTip();
  };
  window.shareTip = function() {
    const tip = window.tips[currentTipIndex].content;
    if (navigator.share) {
      navigator.share({ title: "Image Tip", text: tip, url: window.location.href });
    } else {
      navigator.clipboard.writeText(tip);
      showNotification("Tip copied to clipboard!");
    }
  };
  window.saveTip = function() {
    const tip = window.tips[currentTipIndex];
    let saved = JSON.parse(localStorage.getItem("savedTips") || "[]");
    if (!saved.some(t => t.content === tip.content)) {
      saved.push(tip);
      localStorage.setItem("savedTips", JSON.stringify(saved));
      showNotification("Tip saved!");
    } else {
      showNotification("Tip already saved!");
    }
  };
  window.showMoreTips = function() {
    window.open("/blog/", "_blank");
  };

  function showNotification(msg) {
    const n = document.createElement("div");
    n.className = "fixed top-4 right-4 bg-blue-600 text-white px-4 py-2 rounded-lg shadow-lg z-50";
    n.textContent = msg;
    document.body.appendChild(n);
    setTimeout(() => { n.style.opacity = "0"; setTimeout(() => n.remove(), 300); }, 2000);
  }

  // Auto-advance tips every 10 seconds
  setInterval(window.nextTip, 10000);

  // Initial render
  updateTip();
  renderTipIndicators();
})
