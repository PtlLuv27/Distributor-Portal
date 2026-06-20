/**
 * Password strength meter — attaches to #password input.
 * Shows a colour-coded progress bar and text label.
 */
(function () {
  function getStrength(pw) {
    let score = 0;
    if (pw.length >= 8)  score++;
    if (pw.length >= 12) score++;
    if (/[A-Z]/.test(pw)) score++;
    if (/[a-z]/.test(pw)) score++;
    if (/\d/.test(pw))    score++;
    if (/[^A-Za-z0-9]/.test(pw)) score++;
    return score;
  }

  function updateMeter(pw) {
    const bar   = document.getElementById('strengthBar');
    const label = document.getElementById('strengthLabel');
    const meter = document.getElementById('strengthMeter');
    if (!bar || !label || !meter) return;

    if (!pw) { meter.style.display = 'none'; return; }
    meter.style.display = 'block';

    const score = getStrength(pw);
    const levels = [
      { pct: 20,  cls: 'strength-weak',   text: 'Too weak',   color: '#e02424' },
      { pct: 40,  cls: 'strength-weak',   text: 'Weak',       color: '#e02424' },
      { pct: 60,  cls: 'strength-fair',   text: 'Fair',       color: '#e3a008' },
      { pct: 80,  cls: 'strength-good',   text: 'Good',       color: '#0e9f6e' },
      { pct: 90,  cls: 'strength-good',   text: 'Strong',     color: '#0e9f6e' },
      { pct: 100, cls: 'strength-strong', text: 'Very strong',color: '#046c4e' },
    ];
    const lvl = levels[Math.min(score, levels.length - 1)];

    bar.style.width      = lvl.pct + '%';
    bar.style.background = lvl.color;
    bar.className        = 'progress-bar ' + lvl.cls;
    label.textContent    = lvl.text;
    label.style.color    = lvl.color;
  }

  // Export for use on reset page too
  window.checkStrength = updateMeter;

  document.addEventListener('DOMContentLoaded', () => {
    const pw = document.getElementById('password');
    if (pw) pw.addEventListener('input', () => updateMeter(pw.value));
  });
})();
