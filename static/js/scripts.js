document.addEventListener("DOMContentLoaded", function () {
  const fileInput = document.getElementById("fileInput");
  const previewImg = document.getElementById("previewImg");
  const previewPlaceholder = document.getElementById("previewPlaceholder");
  const uploadForm = document.getElementById("uploadForm");
  const predictBtn = document.getElementById("predictBtn");
  const loadingSpinner = document.getElementById("loadingSpinner");

  // File input preview with smooth animation
  if (fileInput) {
    fileInput.addEventListener("change", function (e) {
      const f = this.files[0];
      if (!f) return;
      
      // Validate file size (max 10MB)
      if (f.size > 10 * 1024 * 1024) {
        alert("File size must be less than 10MB");
        return;
      }
      
      const reader = new FileReader();
      reader.onload = function (event) {
        previewImg.src = event.target.result;
        previewImg.style.display = "block";
        if (previewPlaceholder) previewPlaceholder.style.display = "none";
      };
      reader.readAsDataURL(f);
    });
  }

  // Form submission with loading state
  if (uploadForm) {
    uploadForm.addEventListener("submit", function (e) {
      if (predictBtn && loadingSpinner) {
        predictBtn.disabled = true;
        loadingSpinner.classList.remove("d-none");
        predictBtn.textContent = "🔄 Analyzing...";
      }
    });
  }

  // Speak result functionality
  const speakBtn = document.getElementById("speakBtn");
  if (speakBtn) {
    speakBtn.addEventListener("click", function () {
      // Cancel any ongoing speech
      speechSynthesis.cancel();
      
      let txt = window.text || document.querySelector(".display-age")?.textContent || "Prediction result ready";
      let u = new SpeechSynthesisUtterance(txt);
      u.rate = 0.9;
      u.pitch = 1;
      u.volume = 1;
      
      speakBtn.disabled = true;
      speakBtn.innerHTML = '🔊 Speaking...';
      
      u.onend = function () {
        speakBtn.disabled = false;
        speakBtn.innerHTML = '🔊 Speak Result';
      };
      
      speechSynthesis.speak(u);
    });
  }

  // Smooth scroll behavior
  document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
      e.preventDefault();
      const target = document.querySelector(this.getAttribute('href'));
      if (target) {
        target.scrollIntoView({
          behavior: 'smooth',
          block: 'start'
        });
      }
    });
  });

  // Add fade-in animation on page load
  window.addEventListener('load', function() {
    document.querySelectorAll('.glass-card').forEach((card, index) => {
      card.style.opacity = '0';
      card.style.transform = 'translateY(20px)';
      setTimeout(() => {
        card.style.opacity = '1';
        card.style.transform = 'translateY(0)';
      }, index * 100);
    });
  });

  // Initialize recommendation cards animation
  const recCards = document.querySelectorAll('.rec-card');
  if (recCards.length > 0) {
    recCards.forEach((card, index) => {
      card.style.opacity = '0';
      card.style.transform = 'translateY(20px)';
      setTimeout(() => {
        card.style.opacity = '1';
        card.style.transform = 'translateY(0)';
      }, 300 + index * 100);
    });
  }

  // Tooltip-like info on hover
  const resultItems = document.querySelectorAll('[data-tooltip]');
  resultItems.forEach(item => {
    item.addEventListener('mouseenter', function() {
      const tooltip = document.createElement('div');
      tooltip.className = 'tooltip-popup';
      tooltip.textContent = this.dataset.tooltip;
      document.body.appendChild(tooltip);
      
      const rect = this.getBoundingClientRect();
      tooltip.style.left = rect.left + 'px';
      tooltip.style.top = (rect.top - 35) + 'px';
    });
  });
});
