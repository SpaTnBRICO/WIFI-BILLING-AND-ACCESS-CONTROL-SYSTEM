function handleLogin(event) {
    event.preventDefault();
    
    const email = document.getElementById('email').value;
    const pass = document.getElementById('password').value;
    const card = document.getElementById('loginCard');

    // Simple mock validation
    if (email === "admin" && pass === "password") {
        // Success: Redirect to index page
        alert("Login Successful! Redirecting to Dashboard...");
        window.location.href = "/dashboard/";
    } else {
        // Failure: Shake animation
        card.classList.add('shake');
        setTimeout(() => card.classList.remove('shake'), 500);
        alert("Invalid credentials. Try admin / password");
    }
}