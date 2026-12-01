(() => {
  'use strict';

  const MAX_FILE_BYTES = 2 * 1024 * 1024; // 2 MB
  const ALLOWED_SCRIPT_EXT = ['py', 'sh', 'js', 'c', 'cpp'];
  const ALLOWED_DOC_EXT = ['pdf', 'md', 'txt'];

  function validateFileInput(input, allowedExts, feedbackEl) {
    if (!input || !input.files || input.files.length === 0) return true;
    const file = input.files[0];
    const ext = file.name.split('.').pop().toLowerCase();

    if (!allowedExts.includes(ext)) {
      input.setCustomValidity(`Extensión no permitida (.${ext}). Usa: ${allowedExts.join(', ')}`);
      if (feedbackEl) feedbackEl.textContent = input.validationMessage;
      return false;
    }
    if (file.size > MAX_FILE_BYTES) {
      input.setCustomValidity('El archivo supera el límite máximo permitido de 2 MB.');
      if (feedbackEl) feedbackEl.textContent = input.validationMessage;
      return false;
    }
    input.setCustomValidity('');
    return true;
  }

  document.addEventListener('DOMContentLoaded', () => {
    const scriptInput = document.getElementById('script_file');
    const docInput = document.getElementById('doc_file');

    if (scriptInput) {
      scriptInput.addEventListener('change', () =>
        validateFileInput(scriptInput, ALLOWED_SCRIPT_EXT, document.getElementById('script_feedback'))
      );
    }
    if (docInput) {
      docInput.addEventListener('change', () =>
        validateFileInput(docInput, ALLOWED_DOC_EXT, document.getElementById('doc_feedback'))
      );
    }

    document.querySelectorAll('.needs-validation').forEach((form) => {
      form.addEventListener('submit', (event) => {
        const sOk = validateFileInput(scriptInput, ALLOWED_SCRIPT_EXT, document.getElementById('script_feedback'));
        const dOk = validateFileInput(docInput, ALLOWED_DOC_EXT, document.getElementById('doc_feedback'));
        if (!form.checkValidity() || !sOk || !dOk) {
          event.preventDefault();
          event.stopPropagation();
        }
        form.classList.add('was-validated');
      });
    });
  });
})();
