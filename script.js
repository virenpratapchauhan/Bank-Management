const authShell = document.getElementById('authShell');
const toLoginBtn = document.getElementById('toLoginBtn');
const toSignupBtn = document.getElementById('toSignupBtn');
const signupForm = document.getElementById('signupForm');
const loginForm = document.getElementById('loginForm');
const statusToast = document.getElementById('statusToast');
const toastMessage = document.getElementById('toastMessage');

let toastTimer;

function showToast(message) {
    toastMessage.textContent = message;
    statusToast.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => {
        statusToast.classList.remove('show');
    }, 3000);
}

toLoginBtn.addEventListener('click', () => {
    authShell.classList.add('is-login');
});

toSignupBtn.addEventListener('click', () => {
    authShell.classList.remove('is-login');
});

async function submitAuthForm(form, submitBtn, defaultLabel) {
    const formData = new URLSearchParams(new FormData(form));
    submitBtn.disabled = true;
    submitBtn.textContent = 'Please wait...';

    try {
        const response = await fetch(form.action, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
                'X-Requested-With': 'fetch',
                'Accept': 'application/json'
            },
            body: formData.toString()
        });

        const data = await response.json();
        showToast(data.message || (data.ok ? 'Success!' : 'Authentication failed.'));

        if (data.ok && data.redirect) {
            setTimeout(() => {
                window.location.href = data.redirect;
            }, 450);
            return;
        }
    } catch (err) {
        showToast('Network error while connecting to server.');
    }

    submitBtn.disabled = false;
    submitBtn.textContent = defaultLabel;
}

signupForm.addEventListener('submit', (e) => {
    e.preventDefault();
    const btn = signupForm.querySelector('button[type="submit"]');
    submitAuthForm(signupForm, btn, 'Sign Up');
});

loginForm.addEventListener('submit', (e) => {
    e.preventDefault();
    const btn = loginForm.querySelector('button[type="submit"]');
    submitAuthForm(loginForm, btn, 'Log In');
});