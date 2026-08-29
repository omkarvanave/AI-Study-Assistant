// ==========================
// Notes Animation
// ==========================

document.addEventListener("DOMContentLoaded", () => {

    let cards = document.querySelectorAll(".note-card");

    cards.forEach((card, index) => {

        card.style.opacity = "0";
        card.style.transform = "translateY(30px)";

        setTimeout(() => {

            card.style.transition = ".5s";
            card.style.opacity = "1";
            card.style.transform = "translateY(0)";

        }, index * 150);

    });

});


// ==========================
// Download Notes
// ==========================

function downloadNotes() {

    const notesElement = document.getElementById("aiNotes");

    if (!notesElement) {
        return;
    }

    const notes = notesElement.innerText;

    const blob = new Blob([notes], {
        type: "text/plain"
    });

    const url = URL.createObjectURL(blob);

    const a = document.createElement("a");

    a.href = url;
    a.download = "AI_Notes.txt";

    document.body.appendChild(a);
    a.click();
    a.remove();

    URL.revokeObjectURL(url);
}


// ==========================
// QUIZ
// ==========================

function checkQuiz() {

    let score = 0;
    let wrongAnswers = [];

    const correctAnswers = {

        1: "Hyper Text Markup Language",
        2: "Styling Web Pages",
        3: "Web Interactivity",
        4: "<p>",
        5: "#",
        6: "console.log()",
        7: "<img>",
        8: "color",
        9: ".js",
        10: "Netscape"

    };


    for (let i = 1; i <= 10; i++) {

        let answer = document.querySelector(
            `input[name="q${i}"]:checked`
        );

        if (answer && answer.value === "correct") {

            score++;

        } else {

            wrongAnswers.push(`
                <p style="color:red">
                    Question ${i}<br>
                    Correct Answer : ${correctAnswers[i]}
                </p>
            `);

        }

    }


    let percentage = (score / 10) * 100;

    let result = document.getElementById("quizResult");

    if (!result) {
        return;
    }


    result.innerHTML = `

        <h2>Score : ${score}/10</h2>

        <h3>${percentage}%</h3>

        ${wrongAnswers.join("")}

    `;


    result.scrollIntoView({
        behavior: "smooth"
    });


    // ==========================
    // SAVE QUIZ
    // ==========================

    fetch("/save_quiz", {

        method: "POST",

        headers: {
            "Content-Type":
            "application/x-www-form-urlencoded"
        },

        body:
        `score=${score}&total=10&percentage=${percentage}`

    })

    .then(response => {

        if (!response.ok) {
            throw new Error("Quiz save failed");
        }

        return response.json();

    })

    .then(data => {

        console.log("Quiz saved:", data);

    })

    .catch(error => {

        console.error("Quiz Error:", error);

    });

}


// ==========================
// AI CHAT
// ==========================

let aiRequestRunning = false;


async function askAI() {

    const input = document.getElementById("userMessage");
    const chat = document.getElementById("chatMessages");

    if (!input || !chat) {
        return;
    }


    // Prevent duplicate requests
    if (aiRequestRunning) {
        return;
    }


    const question = input.value.trim();


    if (question === "") {

        alert("Please enter your question.");

        return;
    }


    // ==========================
    // USER MESSAGE
    // ==========================

    chat.innerHTML += `

        <div class="user-message">

            <b>👤 You</b><br>

            ${escapeHTML(question)}

        </div>

    `;


    // ==========================
    // LOADING
    // ==========================

    const loading = document.createElement("div");

    loading.className = "bot-message";
    loading.id = "ai-loading";

    loading.innerHTML = `
        <b>🤖 AI</b><br>
        AI is typing...
    `;

    chat.appendChild(loading);

    chat.scrollTop = chat.scrollHeight;


    // Clear input immediately
    input.value = "";


    // Disable duplicate request
    aiRequestRunning = true;


    try {

        const response = await fetch("/ask", {

            method: "POST",

            headers: {
                "Content-Type":
                "application/x-www-form-urlencoded"
            },

            body:
            `question=${encodeURIComponent(question)}`

        });


        // Check server response
        if (!response.ok) {

            throw new Error(
                "Server Error: " + response.status
            );

        }


        const data = await response.json();


        // Remove loading
        if (loading) {
            loading.remove();
        }


        // ==========================
        // AI RESPONSE
        // ==========================

        const aiMessage = document.createElement("div");

        aiMessage.className = "bot-message";

        aiMessage.innerHTML = `

            <b>🤖 AI</b><br>

            ${formatAIResponse(data.answer)}

        `;

        chat.appendChild(aiMessage);

        chat.scrollTop = chat.scrollHeight;


    } catch (error) {

        console.error("AI Error:", error);


        if (loading) {
            loading.remove();
        }


        const errorMessage = document.createElement("div");

        errorMessage.className = "bot-message";

        errorMessage.innerHTML = `

            <b>🤖 AI</b><br>

            ⚠️ Unable to get AI response.
            Please try again.

        `;

        chat.appendChild(errorMessage);

        chat.scrollTop = chat.scrollHeight;


    } finally {

        // Allow next question
        aiRequestRunning = false;

    }

}


// ==========================
// SAFE HTML
// ==========================

function escapeHTML(text) {

    const div = document.createElement("div");

    div.textContent = text;

    return div.innerHTML;

}


// ==========================
// AI RESPONSE FORMAT
// ==========================

function formatAIResponse(text) {

    if (!text) {

        return "⚠️ No response received.";

    }

    return escapeHTML(text)
        .replace(/\n/g, "<br>");

}


// ==========================
// ENTER KEY FOR AI CHAT
// ==========================

document.addEventListener("DOMContentLoaded", () => {

    const userMessage =
        document.getElementById("userMessage");


    if (userMessage) {

        userMessage.addEventListener(
            "keydown",
            function (e) {

                if (e.key === "Enter") {

                    e.preventDefault();

                    askAI();

                }

            }
        );

    }

});


// ==========================
// Download Chat
// ==========================

function downloadChat() {

    const chatElement =
        document.getElementById("chatHistory");

    if (!chatElement) {
        return;
    }


    const chat = chatElement.innerText;


    const blob = new Blob([chat], {
        type: "text/plain"
    });


    const url = URL.createObjectURL(blob);


    const a = document.createElement("a");

    a.href = url;
    a.download = "Chat_History.txt";

    document.body.appendChild(a);

    a.click();

    a.remove();


    URL.revokeObjectURL(url);

}


// ==========================
// Study Planner
// ==========================

function addTask() {

    const input =
        document.getElementById("taskInput");

    const taskList =
        document.getElementById("taskList");


    if (!input || !taskList) {
        return;
    }


    const task = input.value.trim();


    if (task === "") {

        alert("Please enter a task.");

        return;
    }


    const li = document.createElement("li");


    li.innerHTML = `

        ${escapeHTML(task)}

        <button
            type="button"
            onclick="this.parentElement.remove()">

            ❌

        </button>

    `;


    taskList.appendChild(li);


    input.value = "";

}


// ==========================
// Flashcards
// ==========================

function flipCard(card) {

    if (!card) {
        return;
    }


    const answer =
        card.querySelector(".answer");


    if (!answer) {
        return;
    }


    if (answer.style.display === "block") {

        answer.style.display = "none";

        card.classList.remove("active");

    } else {

        answer.style.display = "block";

        card.classList.add("active");

    }

}


// ==========================
// Navigation Active Link
// ==========================

document.addEventListener("DOMContentLoaded", () => {

    const links =
        document.querySelectorAll(".nav-links a");


    links.forEach(link => {

        if (link.href === window.location.href) {

            link.classList.add("active");

        }

    });

});


// ==========================
// Dark Mode
// ==========================

function toggleDarkMode() {

    document.body.classList.toggle("dark-mode");


    const darkBtn =
        document.getElementById("darkBtn");


    if (
        document.body.classList.contains(
            "dark-mode"
        )
    ) {

        localStorage.setItem(
            "theme",
            "dark"
        );


        if (darkBtn) {

            darkBtn.innerHTML =
                "☀️ Light Mode";

        }


    } else {

        localStorage.setItem(
            "theme",
            "light"
        );


        if (darkBtn) {

            darkBtn.innerHTML =
                "🌙 Dark Mode";

        }

    }

}


// ==========================
// Load Saved Theme
// ==========================

window.addEventListener("load", () => {

    const theme =
        localStorage.getItem("theme");


    const darkBtn =
        document.getElementById("darkBtn");


    if (theme === "dark") {

        document.body.classList.add(
            "dark-mode"
        );


        if (darkBtn) {

            darkBtn.innerHTML =
                "☀️ Light Mode";

        }

    }

});


// ==========================
// MOBILE MENU
// ==========================

document.addEventListener("DOMContentLoaded", () => {

    const menuToggle =
        document.getElementById("menu-toggle");


    const navLinks =
        document.querySelector(".nav-links");


    if (menuToggle && navLinks) {

        menuToggle.addEventListener(
            "click",
            () => {

                navLinks.classList.toggle(
                    "active"
                );

            }
        );

    }

});