// Modern Interactive Features
document.addEventListener("DOMContentLoaded", () => {
  console.log("[ImgConvert] modern-interactions.js loaded and running");

  // Enhanced error reporting function
  function checkRequiredElements() {
    const requiredElements = {
      'convert-form': document.getElementById("convert-form"),
      'converted-preview': document.getElementById("converted-preview"),
      'output-meta': document.getElementById("output-meta"),
      'download-bar': document.getElementById("download-bar"),
      // 'download-converted-btn': document.getElementById("download-converted-btn"),
      'convert-btn': document.getElementById("convert-btn"),
      'convert-btn-label': document.getElementById("convert-btn-label"),
      'file-input': document.getElementById("file-input")
    };
    
    const missingElements = [];
    for (const [id, element] of Object.entries(requiredElements)) {
      if (!element) {
        missingElements.push(id);
        console.error(`[ImgConvert] Missing required element: #${id}`);
      }
    }
    
    return missingElements;
  }

  // Get original and converted preview panels
  const inputPreviewPanel = document.getElementById('input-preview'); // Changed from 'original-preview'
  const outputPreviews = document.getElementById('converted-preview');
  
  // Array to store object URLs for cleanup
  let inputPreviewUrls = [];
  
  // Multi-file preview logic
  function handleFilesSelect(files) {
    // Clear previous object URLs to prevent memory leaks
    inputPreviewUrls.forEach(url => URL.revokeObjectURL(url));
    inputPreviewUrls = [];
    
    // Show uploaded images in the original preview panel
    if (!inputPreviewPanel) return;
    inputPreviewPanel.innerHTML = "";
    // Clear converted images panel to prevent duplication
    if (outputPreviews) outputPreviews.innerHTML = "";
    
    let metaText = [];
    
    Array.from(files).forEach((file, idx) => {
      // Only show metadata before conversion
      const sizeKB = (file.size / 1024).toFixed(1);
      const sizeMB = (file.size / (1024 * 1024)).toFixed(2);
      const sizeText = file.size > 1024 * 1024 ? `${sizeMB} MB` : `${sizeKB} KB`;
      metaText.push(`${file.name} • ${sizeText} • ${file.type}`);
      
      // Create and display image preview
      if (file.type.startsWith('image/')) {
        const objectUrl = URL.createObjectURL(file);
        inputPreviewUrls.push(objectUrl);
        
        const img = document.createElement('img');
        img.src = objectUrl;
        img.alt = `Preview of ${file.name}`;
        img.className = "preview-image";
        img.style.display = "block";
        img.style.maxWidth = "100%";
        img.style.maxHeight = "200px";
        img.style.margin = "5px";
        
        inputPreviewPanel.appendChild(img);
      }
    });

    const inputMeta = document.getElementById('input-meta');
    if (inputMeta) {
      inputMeta.textContent = metaText.join(" | ");
    }

    // Enable convert button if 1-10 files
    const convertBtn = document.getElementById('convert-btn');
    if (convertBtn) {
      convertBtn.disabled = !(files.length > 0 && files.length <= 10);
    }
  }
  
  // --- Conversion and Preview Flow ---
  const convertForm = document.getElementById("convert-form");
  // Remove single outputPreview, use outputPreviews container for multiple
  // outputPreviews now refers to converted-preview
  const outputMeta = document.getElementById("output-meta");
  const downloadBar = document.getElementById("download-bar");
  // const downloadBtn = document.getElementById("download-converted-btn");
  const convertBtn = document.getElementById("convert-btn");
  const convertBtnLabel = document.getElementById("convert-btn-label");
  const fileInput = document.getElementById("file-input");
  let previewUrls = [];

  // Only show error if we're on the converter page (by checking for #converter section)
  const isConverterPage = document.getElementById("converter") !== null;

  // Check for required elements with better error reporting
  if (isConverterPage) {
    const missingElements = checkRequiredElements();
    
    if (missingElements.length > 0) {
      console.error("[ImgConvert] Missing required DOM elements for conversion flow:", missingElements);
      const errorDetails = missingElements.map(id => `<li>#${id}</li>`).join('');
      document.body.insertAdjacentHTML('beforeend', 
        `<div style="color:red;background:#fff3cd;padding:1em;border:1px solid #ffeeba;position:fixed;bottom:0;left:0;right:0;z-index:9999;text-align:center;">
          <strong>Error: Missing required elements for conversion:</strong>
          <ul style="text-align:left;display:inline-block;margin:0.5em 0;">${errorDetails}</ul>
          <p>Please check your template.</p>
        </div>`
      );
      return;
    }
  }

  // Handle form submission
  if (convertForm) {
    convertForm.addEventListener("submit", function(e) {
      e.preventDefault();
      
      // Update UI for conversion in progress
      if (outputMeta) outputMeta.textContent = "Converting...";
      if (outputPreviews) outputPreviews.innerHTML = "";
      if (downloadBar) downloadBar.style.display = "none";
      if (convertBtnLabel) convertBtnLabel.textContent = "Converting...";
      if (convertBtn) convertBtn.disabled = true;

      // Get files
      const files = fileInput.files;
      
      // Validate file count
      if (files.length === 0) {
        if (outputMeta) outputMeta.textContent = "Please select at least one image to convert.";
        if (convertBtnLabel) convertBtnLabel.textContent = "Convert & Download";
        if (convertBtn) convertBtn.disabled = false;
        return;
      }
      
      if (files.length > 10) {
        if (outputMeta) outputMeta.textContent = "You can convert up to 10 images at a time.";
        if (convertBtnLabel) convertBtnLabel.textContent = "Convert & Download";
        if (convertBtn) convertBtn.disabled = false;
        return;
      }

      // Create form data
      const formData = new FormData(convertForm);
      
      // Add each file to the form data
      for (let i = 0; i < files.length; i++) {
        formData.append('images', files[i]);
      }

      // Send conversion request
      fetch(convertForm.action, {
        method: "POST",
        body: formData,
        headers: { 
          "X-CSRFToken": formData.get("csrfmiddlewaretoken"),
          "X-Requested-With": "XMLHttpRequest"
        }
      })
      .then(res => {
        if (!res.ok) {
          throw new Error(`Server returned ${res.status}: ${res.statusText}`);
        }
        return res.json();
      })
      .then(data => {
        if (!data || !data.previews || !Array.isArray(data.previews)) {
          throw new Error("Invalid server response format");
        }
        
        previewUrls = data.previews;
        
        // Display converted images
        if (outputPreviews) {
          outputPreviews.innerHTML = "";
          previewUrls.forEach((preview, idx) => {
            const wrapper = document.createElement('div');
            wrapper.className = "converted-preview-wrapper";
            wrapper.style.margin = "10px";
            wrapper.style.textAlign = "center";
            
            const img = document.createElement('img');
            img.src = preview.preview_url || preview.url;
            img.className = "preview-image";
            img.alt = `Preview of converted image ${idx+1}`;
            img.style.display = "block";
            img.style.maxWidth = "100%";
            img.style.maxHeight = "200px";
            img.style.marginBottom = "10px";
            
            const dlBtn = document.createElement('button');
            dlBtn.className = "btn-primary-modern";
            dlBtn.textContent = "Download";
            dlBtn.onclick = function(ev) {
              ev.preventDefault();
              
              // Create a temporary anchor element to trigger download
              const a = document.createElement('anchor');
              anchor.href = preview.preview_url || preview.url;
              anchor.download = converted-image-${idx+1}.${preview.ext || 'jpg'};
              document.body.appendChild(anchor);
              anchor.click();
              document.body.removeChild(anchor);
            };
            
            wrapper.appendChild(img);
            wrapper.appendChild(dlBtn);
            outputPreviews.appendChild(wrapper);
          });
        }
        
        // Update UI
        if (outputMeta) outputMeta.textContent = `Converted ${previewUrls.length} image(s)`;
        if (downloadBar) downloadBar.style.display = "block";
        if (convertBtnLabel) convertBtnLabel.textContent = "Convert & Download";
        if (convertBtn) convertBtn.disabled = false;
        
        console.log("[ImgConvert] Conversion successful:", data);
      })
      .catch((err) => {
        console.error("[ImgConvert] Conversion error:", err);
        if (outputMeta) outputMeta.textContent = "Conversion failed. Please try again.";
        if (convertBtnLabel) convertBtnLabel.textContent = "Convert & Download";
        if (convertBtn) convertBtn.disabled = false;
      });
    });
  }
  
  // Reset button restores original state
  const resetBtn = document.getElementById("reset-btn");
  if (resetBtn) {
    resetBtn.addEventListener("click", function() {
      // Clean up object URLs
      inputPreviewUrls.forEach(url => URL.revokeObjectURL(url));
      inputPreviewUrls = [];
      
      // Clear converted preview URLs
      if (inputPreviewPanel) inputPreviewPanel.innerHTML = "";
      if (outputPreviews) outputPreviews.innerHTML = "";

      // Reset meta text
      const inputMeta = document.getElementById('input-meta');
      if (inputMeta) inputMeta.textContent = "No file selected";
      if (outputMeta) outputMeta.textContent = "Configure options and convert to preview";

      // Hide download bar and reset buttons
      if (downloadBar) downloadBar.style.display = "none";
      if (convertBtnLabel) convertBtnLabel.textContent = "Convert & Download";
      if (convertBtn) convertBtn.disabled = true;
      
      // Reset file input
      if (fileInput) fileInput.value = "";

      // Reset form values
      if (document.getElementById("quality")) document.getElementById("quality").value = 80;
      if (document.getElementById("quality-range")) document.getElementById("quality-range").value = 80;
      if (document.getElementById("width")) document.getElementById("width").value = "";
      if (document.getElementById("height")) document.getElementById("height").value = "";
      if (document.getElementById("lock_aspect")) document.getElementById("lock_aspect").checked = true;
    });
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
  const dropzone = document.getElementById("dropzone");

  if (dropzone && fileInput) {
    // Make dropzone clickable to open file dialog
    dropzone.addEventListener("click", () => {
      fileInput.click();
    });

    dropzone.addEventListener("dragover", (e) => {
      e.preventDefault();
      dropzone.classList.add("dragover");
    });

    dropzone.addEventListener("dragleave", () => {
      dropzone.classList.remove("dragover");
    });

    dropzone.addEventListener("drop", (e) => {
      e.preventDefault();
      dropzone.classList.remove("dragover");
      const files = e.dataTransfer.files;
      if (files.length > 0) {
        fileInput.files = files;
        handleFilesSelect(files);
        // Prevent file input click from firing again
        fileInput.removeEventListener("click", () => fileInput.click());
      }
    });

    fileInput.addEventListener("change", (e) => {
      if (e.target.files.length > 0) {
        handleFilesSelect(e.target.files);
      }
    });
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

  // Handle download all as ZIP
document.getElementById('download-zip-btn')?.addEventListener('click', function() {
    fetch('/download-zip/', {
        method: 'GET',
    })
    .then(response => {
        if (response.ok) {
            return response.blob();
        }
        throw new Error('Network response was not ok.');
    })
    .then(blob => {
        // Create download link
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.style.display = 'none';
        a.href = url;
        a.download = 'converted-images.zip';
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
    })
    .catch(error => {
        console.error('Error downloading ZIP:', error);
        alert('Error downloading images. Please try again.');
    });
});

  // Handle clear all converted images
  document.getElementById('clear-converted-btn')?.addEventListener('click', function() {
      if (confirm('Are you sure you want to clear all converted images?')) {
          fetch('/clear-converted/', {
              method: 'POST',
              headers: {
                  'X-CSRFToken': getCookie('csrftoken'),
                  'Content-Type': 'application/json',
              },
          })
          .then(response => response.json())
          .then(data => {
              if (data.status === 'success') {
                  // Clear previews from UI
                  const convertedPreview = document.getElementById('converted-preview');
                  if (convertedPreview) {
                      convertedPreview.innerHTML = '';
                  }
                  
                  const outputMeta = document.getElementById('output-meta');
                  if (outputMeta) {
                      outputMeta.textContent = 'Configure options and convert to preview';
                  }
                  
                  // Hide download bar
                  const downloadBar = document.getElementById('download-bar');
                  if (downloadBar) {
                      downloadBar.style.display = 'none';
                  }
                  
                  showNotice('All converted images have been cleared.', 'success');
              }
          })
          .catch(error => {
              console.error('Error clearing images:', error);
              showNotice('Error clearing images. Please try again.', 'error');
          });
      }
  });

  // Helper function to get CSRF token
  function getCookie(name) {
      let cookieValue = null;
      if (document.cookie && document.cookie !== '') {
          const cookies = document.cookie.split(';');
          for (let i = 0; i < cookies.length; i++) {
              const cookie = cookies[i].trim();
              if (cookie.substring(0, name.length + 1) === (name + '=')) {
                  cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                  break;
              }
          }
      }
      return cookieValue;
  }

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