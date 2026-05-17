// static/js/script.js
// console.log("Custom script loaded.");

// --- Quiz Timer ---
document.addEventListener('DOMContentLoaded', function() {
    // Find timer display element and the quiz form using their IDs
    const timerDisplay = document.getElementById('quiz-timer');
    const quizForm = document.getElementById('quiz-form');

    // Only run the timer logic if both elements exist on the page
    if (timerDisplay && quizForm) {
        let timeLeft = 90; // Total time for the quiz in seconds (adjust as needed)
        const timerInterval = 1000; // Interval in milliseconds (1 second)
        let timerId = null; // Variable to hold the interval ID

        function updateTimer() {
            // Calculate minutes and seconds
            const minutes = Math.floor(timeLeft / 60);
            let seconds = timeLeft % 60;

            // Format seconds to always have two digits (e.g., 05)
            seconds = seconds < 10 ? '0' + seconds : seconds;

            // Update the timer display
            timerDisplay.textContent = `${minutes}:${seconds}`;

            // Check if time has run out
            if (timeLeft <= 0) {
                clearInterval(timerId); // Stop the timer
                timerDisplay.textContent = "Time's Up!";
                timerDisplay.classList.remove('text-danger'); // Remove any warning class
                timerDisplay.classList.add('text-warning'); // Add warning class (matches CSS)

                // Optional: Disable submit button? Or just auto-submit.
                // document.querySelector('#quiz-form button[type="submit"]').disabled = true;

                // Display an alert and auto-submit the form
                alert("Time's up! Submitting your answers automatically.");
                quizForm.submit();
            } else {
                // Optional: Add a class when time is low (e.g., last 15 seconds)
                if (timeLeft <= 15) {
                     timerDisplay.classList.add('text-danger');
                }
                // Decrement the time left for the next interval
                timeLeft--;
            }
        }

        // Call updateTimer once immediately to show the starting time
        updateTimer();

        // Start the interval timer, storing its ID
        timerId = setInterval(updateTimer, timerInterval);

        // Add an event listener to the form submission
        quizForm.addEventListener('submit', function() {
            // When the form is submitted (manually), stop the timer
            clearInterval(timerId);
            // console.log('Form submitted, timer stopped.'); // For debugging
        });
    }
}); // End of DOMContentLoaded listener