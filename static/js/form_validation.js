/**
 * Client-side registration form validation.
 * Runs on submit — all feedback inline, no alerts/popups.
 */
document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('registrationForm');
  if (!form) return;

  const setError = (id, msg) => {
    const el = document.getElementById(id);
    if (!el) return;
    el.classList.add('is-invalid');
    el.classList.remove('is-valid');
    // Find or create feedback div
    let fb = el.parentElement.querySelector('.invalid-feedback');
    if (!fb) {
      fb = document.createElement('div');
      fb.className = 'invalid-feedback';
      el.after(fb);
    }
    fb.textContent = msg;
  };

  const clearError = (id) => {
    const el = document.getElementById(id);
    if (!el) return;
    el.classList.remove('is-invalid');
    el.classList.add('is-valid');
  };

  const val = (id) => {
    const el = document.getElementById(id);
    return el ? el.value.trim() : '';
  };

  form.addEventListener('submit', (e) => {
    let valid = true;
    const fail = (id, msg) => { setError(id, msg); valid = false; };

    // Full name
    if (val('full_name').length < 3)
      fail('full_name', 'Please enter your full name (min 3 characters).');
    else clearError('full_name');

    // Business name
    if (val('business_name').length < 3)
      fail('business_name', 'Please enter your business name (min 3 characters).');
    else clearError('business_name');

    // Email
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(val('email')))
      fail('email', 'Enter a valid email address.');
    else clearError('email');

    // Phone
    if (!/^[6-9]\d{9}$/.test(val('phone')))
      fail('phone', 'Enter a valid 10-digit Indian mobile number.');
    else clearError('phone');

    // Password
    const pw = val('password');
    if (pw.length < 8 || !/[A-Z]/.test(pw) || !/\d/.test(pw))
      fail('password', 'Min 8 chars, 1 uppercase letter, 1 number required.');
    else clearError('password');

    // Confirm password
    if (val('confirm_password') !== pw)
      fail('confirm_password', 'Passwords do not match.');
    else clearError('confirm_password');

    // Address
    if (val('address_line1').length < 5)
      fail('address_line1', 'Please enter a full address (min 5 characters).');
    else clearError('address_line1');

    // City
    if (val('city').length < 2)
      fail('city', 'Please enter your city.');
    else clearError('city');

    // PIN Code
    if (!/^\d{6}$/.test(val('pin_code')))
      fail('pin_code', 'Enter a valid 6-digit PIN code.');
    else clearError('pin_code');

    // GST (optional — only validate if filled)
    const gst = val('gst_number');
    if (gst) {
      if (!/^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$/.test(gst))
        fail('gst_number', 'Invalid GST format (e.g. 22AAAAA0000A1Z5).');
      else clearError('gst_number');
    }

    // Profile photo (optional — only validate if selected)
    const photoInput = document.getElementById('profile_photo');
    if (photoInput && photoInput.files.length > 0) {
      const file = photoInput.files[0];
      if (!['image/jpeg', 'image/png'].includes(file.type))
        fail('profile_photo', 'Only JPG and PNG files are allowed.');
      else if (file.size > 2 * 1024 * 1024)
        fail('profile_photo', 'File must be under 2 MB.');
      else clearError('profile_photo');
    }

    if (!valid) {
      e.preventDefault();
      // Scroll to first error
      const firstError = form.querySelector('.is-invalid');
      if (firstError) firstError.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
  });

  // Live photo preview
  const photoInput = document.getElementById('profile_photo');
  if (photoInput) {
    photoInput.addEventListener('change', function () {
      const file = this.files[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = (ev) => {
        const wrap = document.getElementById('photoPreviewWrap');
        if (wrap) wrap.innerHTML = `<img src="${ev.target.result}" style="width:100%;height:100%;object-fit:cover;border-radius:50%;" alt="Preview">`;
      };
      reader.readAsDataURL(file);
    });
  }
});
