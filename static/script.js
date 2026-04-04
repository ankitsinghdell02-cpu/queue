document.addEventListener('DOMContentLoaded', () => {
    // Detect page type and call appropriate functions
    const pageType = document.body.dataset.pageType; // Assuming page type is stored in a data attribute
    switch(pageType) {
        case 'landing':
            initLandingPage();
            break;
        case 'join':
            initJoinPage();
            break;
        case 'admin':
            initAdminPage();
            break;
        default:
            console.warn('Unknown page type');
    }

    // Theme toggle functionality
    const themeToggleBtn = document.getElementById('theme-toggle');
    if (themeToggleBtn) {
        themeToggleBtn.addEventListener('click', toggleTheme);
        loadTheme();
    }

    // Hamburger menu functionality
    const menuBtn = document.getElementById('hamburger-menu');
    const menu = document.getElementById('menu');
    if (menuBtn) {
        menuBtn.addEventListener('click', () => {
            menu.classList.toggle('active');
        });
    }
});

function toggleTheme() {
    document.body.classList.toggle('dark-theme');
    localStorage.setItem('theme', document.body.classList.contains('dark-theme') ? 'dark' : 'light');
}

function loadTheme() {
    const savedTheme = localStorage.getItem('theme') || 'light';
    if (savedTheme === 'dark') {
        document.body.classList.add('dark-theme');
    }
}

function initLandingPage() {
    generateQRCode();
}

function generateQRCode() {
    const qrContainer = document.getElementById('qr-code');
    // Use a QR code generation library to create QR code
    // Example: QRCode.toCanvas(qrContainer, 'https://example.com'); // Adjust with actual URL
}

function initJoinPage() {
    updateQueueRealTime();
}

function updateQueueRealTime() {
    const queueContainer = document.getElementById('queue-status');
    setInterval(() => {
        // Fetch queue status from the server and update the DOM
        fetch('/api/queue-status') // Adjust the URL as necessary
            .then(response => response.json())
            .then(data => {
                queueContainer.innerHTML = data.queueStatus; // Modify DOM based on the response
            });
    }, 5000); // 5 seconds polling
}

function initAdminPage() {
    // Setup admin functionalities
    document.getElementById('call-next-btn').addEventListener('click', callNext);
    document.getElementById('remove-btn').addEventListener('click', removeUser);
}

function callNext() {
    // Implement function to call next user in the queue
}

function removeUser() {
    // Implement function to remove user from the queue
}

// Countdown timer example (adjust as needed)
function startCountdown(duration) {
    let time = duration, minutes, seconds;
    const display = document.getElementById('countdown-timer');
    const interval = setInterval(() => {
        minutes = parseInt(time / 60, 10);
        seconds = parseInt(time % 60, 10);
        display.textContent = `0${minutes}`.slice(-2) + ":" + `0${seconds}`.slice(-2);
        
        if (--time < 0) {
            clearInterval(interval);
            display.textContent = "Time's up!";
        }
    }, 1000);
}