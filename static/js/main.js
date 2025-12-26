// Simulating Real-time Data Updates
function updateStats() {
    const userCount = document.getElementById('user-count');
    // Randomly fluctuate user count for visual effect
    let current = parseInt(userCount.innerText);
    let change = Math.floor(Math.random() * 3) - 1; 
    userCount.innerText = current + change;
}

function generateVoucher() {
    const code = Math.random().toString(36).substring(2, 10).toUpperCase();
    alert("New Voucher Generated: " + code + "\nValid for 24 Hours.");
}

// Run simulation every 3 seconds
setInterval(updateStats, 3000);


function selectPlan(planName) {
    alert(`Redirecting to payment gateway for the ${planName} plan...`);
    // Here you would typically integrate Stripe, PayPal, or M-Pesa
}


const menu = document.querySelector('#mobile-menu');
const menuLinks = document.querySelector('#nav-list');

menu.addEventListener('click', function() {
    menu.classList.toggle('active');
    menuLinks.classList.toggle('active');
});

// Optional: Close menu when a link is clicked
document.querySelectorAll('.nav-links a').forEach(n => n.addEventListener('click', () => {
    menu.classList.remove('active');
    menuLinks.classList.remove('active');
}));