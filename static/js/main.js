// MindGuard - Main JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'))
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl)
    });

    // Auto-dismiss alerts
    setTimeout(function() {
        var alerts = document.querySelectorAll('.alert');
        alerts.forEach(function(alert) {
            var bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        });
    }, 5000);

    // Form validation
    var forms = document.querySelectorAll('.needs-validation');
    forms.forEach(function(form) {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        });
    });

    // Mood selector
    var moodButtons = document.querySelectorAll('.mood-btn');
    moodButtons.forEach(function(btn) {
        btn.addEventListener('click', function() {
            moodButtons.forEach(function(b) { b.classList.remove('active'); });
            this.classList.add('active');
            var moodInput = document.getElementById('mood');
            if (moodInput) {
                moodInput.value = this.dataset.value;
            }
        });
    });

    // Stress selector
    var stressButtons = document.querySelectorAll('.stress-btn');
    stressButtons.forEach(function(btn) {
        btn.addEventListener('click', function() {
            stressButtons.forEach(function(b) { b.classList.remove('active'); });
            this.classList.add('active');
            var stressInput = document.getElementById('stress_level');
            if (stressInput) {
                stressInput.value = this.dataset.value;
            }
        });
    });

    // Chat functionality
    var chatForm = document.getElementById('chat-form');
    var chatInput = document.getElementById('chat-input');
    var chatContainer = document.getElementById('chat-container');

    if (chatForm) {
        chatForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            var message = chatInput.value.trim();
            if (!message) return;

            // Add user message
            addChatMessage('user', message);
            chatInput.value = '';

            try {
                var response = await fetch('/api/chat', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ message: message })
                });

                var data = await response.json();
                if (data.response) {
                    addChatMessage('bot', data.response);
                } else {
                    addChatMessage('bot', 'Sorry, I had trouble processing your request. Please try again.');
                }
            } catch (error) {
                console.error('Chat error:', error);
                addChatMessage('bot', 'Network error. Please check your connection.');
            }

            // Scroll to bottom
            if (chatContainer) {
                chatContainer.scrollTop = chatContainer.scrollHeight;
            }
        });
    }

    function addChatMessage(type, content) {
        if (!chatContainer) return;
        
        var messageDiv = document.createElement('div');
        messageDiv.className = `message ${type} animate-fade-in-up`;
        
        var contentDiv = document.createElement('div');
        contentDiv.innerHTML = content.replace(/\n/g, '<br>');
        
        var timeDiv = document.createElement('div');
        timeDiv.className = 'message-time';
        timeDiv.textContent = new Date().toLocaleTimeString();
        
        messageDiv.appendChild(contentDiv);
        messageDiv.appendChild(timeDiv);
        chatContainer.appendChild(messageDiv);
        
        chatContainer.scrollTop = chatContainer.scrollHeight;
    }

    // Burnout score gauge
    var scoreElement = document.getElementById('burnout-score');
    if (scoreElement) {
        var score = parseInt(scoreElement.dataset.score);
        var gauge = document.getElementById('burnout-gauge');
        if (gauge) {
            gauge.style.width = score + '%';
            gauge.textContent = score + '%';
            
            if (score < 25) {
                gauge.classList.add('bg-success');
            } else if (score < 50) {
                gauge.classList.add('bg-warning');
            } else if (score < 75) {
                gauge.classList.add('bg-warning');
                gauge.style.backgroundColor = '#FF9800';
            } else {
                gauge.classList.add('bg-danger');
            }
        }
    }

    // Smooth scroll for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            var target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });

    // Dark mode toggle
    var darkModeToggle = document.getElementById('dark-mode-toggle');
    if (darkModeToggle) {
        darkModeToggle.addEventListener('click', function() {
            document.documentElement.classList.toggle('dark-mode');
            localStorage.setItem('dark-mode', document.documentElement.classList.contains('dark-mode'));
        });

        // Check saved preference
        if (localStorage.getItem('dark-mode') === 'true') {
            document.documentElement.classList.add('dark-mode');
        }
    }

    // Print report
    var printBtn = document.getElementById('print-report');
    if (printBtn) {
        printBtn.addEventListener('click', function() {
            window.print();
        });
    }

    // Export report as PDF
    var exportBtn = document.getElementById('export-pdf');
    if (exportBtn) {
        exportBtn.addEventListener('click', function() {
            // Simple print-to-PDF using browser's print
            window.print();
        });
    }

    console.log('🧠 MindGuard loaded successfully!');
});