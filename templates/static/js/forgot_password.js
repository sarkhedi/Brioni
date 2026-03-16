/* forgot_password.js */
document.addEventListener('DOMContentLoaded', () => {
   const form = document.getElementById('forgotForm');
   const emailInput = document.getElementById('emailInput');
   const emailError = document.getElementById('emailError');
   const submitBtn = document.getElementById('submitBtn');
   const btnText = submitBtn.querySelector('.btn-text');
   const spinner = submitBtn.querySelector('.loading-spinner');

   const formContainer = document.getElementById('formContainer');
   const successContainer = document.getElementById('successContainer');

   const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

   function validateEmail(email) {
      return emailRegex.test(email);
   }

   function showError(message) {
      emailInput.style.borderColor = 'var(--error-color)';
      emailError.textContent = message;
      emailError.style.display = 'block';
      formContainer.classList.add('shake');
      setTimeout(() => formContainer.classList.remove('shake'), 500);
   }

   function hideError() {
      emailInput.style.borderColor = '#eee';
      emailError.style.display = 'none';
   }

   form.addEventListener('submit', async (e) => {
      e.preventDefault();

      const emailValue = emailInput.value.trim();

      if (!emailValue) {
         showError('Email is required');
         return;
      }

      if (!validateEmail(emailValue)) {
         showError('Please enter a valid email address');
         return;
      }

      hideError();

      // Show loading state
      submitBtn.disabled = true;
      btnText.style.display = 'none';
      spinner.style.display = 'block';

      // Prepare data for Django POST
      const formData = new FormData(form);

      try {
         const response = await fetch(form.action, {
            method: 'POST',
            body: formData,
            headers: {
               'X-Requested-With': 'XMLHttpRequest'
            }
         });

         // Even if the response is a redirect or structured (Django usually redirects),
         // for the best UX we show our success state.

         // Fade out form
         formContainer.style.opacity = '0';
         formContainer.style.transform = 'translateY(-20px)';

         setTimeout(() => {
            formContainer.style.display = 'none';
            successContainer.style.display = 'block';

            // Force reflow
            successContainer.offsetHeight;

            successContainer.style.opacity = '1';
            successContainer.style.transform = 'scale(1)';
         }, 400);

      } catch (error) {
         console.error('Error:', error);
         submitBtn.disabled = false;
         btnText.style.display = 'block';
         spinner.style.display = 'none';
         showError('Something went wrong. Please try again.');
      }
   });

   // Real-time validation
   emailInput.addEventListener('input', () => {
      if (emailError.style.display === 'block') {
         if (validateEmail(emailInput.value.trim())) {
            hideError();
         }
      }
   });
});
