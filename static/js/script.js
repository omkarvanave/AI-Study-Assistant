// =========================
// AI Study Assistant
// script.js
// =========================

// ==========================
// Notes Animation
// ==========================

document.addEventListener("DOMContentLoaded",()=>{

let cards=document.querySelectorAll(".note-card");

cards.forEach((card,index)=>{

card.style.opacity="0";

card.style.transform="translateY(30px)";

setTimeout(()=>{

card.style.transition=".5s";

card.style.opacity="1";

card.style.transform="translateY(0)";

},index*150);

});

});
function downloadNotes() {
    const notes = document.getElementById("aiNotes").innerText;

    const blob = new Blob([notes], { type: "text/plain" });
    const url = window.URL.createObjectURL(blob);

    const a = document.createElement("a");
    a.href = url;
    a.download = "AI_Notes.txt";
    a.click();

    window.URL.revokeObjectURL(url);
}
// ===========================
// QUIZ
// ===========================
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

        let answer = document.querySelector(`input[name="q${i}"]:checked`);

        if (answer && answer.value == "correct") {
            score++;
        } else {
            wrongAnswers.push(`
            <p style="color:red">
            Question ${i}<br>
            Correct Answer : ${correctAnswers[i]}
            </p>`);
        }
    }

    let percentage = (score / 10) * 100;

    let result = document.getElementById("quizResult");

    result.innerHTML = `
        <h2>Score : ${score}/10</h2>
        <h3>${percentage}%</h3>
        ${wrongAnswers.join("")}
    `;

    result.scrollIntoView({
        behavior: "smooth"
    });

    // DATABASE SAVE
    fetch("/save_quiz", {
        method: "POST",
        headers: {
            "Content-Type": "application/x-www-form-urlencoded"
        },
        body: `score=${score}&total=10&percentage=${percentage}`
    })
    .then(res => res.json())
    .then(data => console.log(data))
    .catch(err => console.log(err));
}
// =========================
// AI Chat (Frontend Demo)
// =========================

async function askAI() {

    let input = document.getElementById("userMessage");

    let question = input.value.trim();

    if(question==""){

        alert("Please enter your question.");

        return;

    }

    let chat=document.getElementById("chatMessages");

    // User Message

    chat.innerHTML += `

    <div class="user-message">

    <b>👤 You</b><br>

    ${question}

    </div>

    `;

    // Loading

    chat.innerHTML += `

    <div class="bot-message" id="loading">

    🤖 AI is typing...

    </div>

    `;

    chat.scrollTop=chat.scrollHeight;

    input.value="";

    const response=await fetch("/ask",{

        method:"POST",

        headers:{
            "Content-Type":"application/x-www-form-urlencoded"
        },

        body:`question=${encodeURIComponent(question)}`

    });

    const data=await response.json();

    document.getElementById("loading").remove();

    chat.innerHTML += `

    <div class="bot-message">

    <b>🤖 AI</b><br>

    ${data.answer}

    </div>

    `;

    chat.scrollTop=chat.scrollHeight;

}

function downloadChat() {

    let chat = document.getElementById("chatHistory").innerText;

    let blob = new Blob([chat], { type: "text/plain" });

    let url = window.URL.createObjectURL(blob);

    let a = document.createElement("a");
    a.href = url;
    a.download = "Chat_History.txt";
    a.click();

    window.URL.revokeObjectURL(url);
}

// =========================
// Study Planner
// =========================

function addTask(){

    let input=document.getElementById("taskInput");

    let task=input.value.trim();

    if(task===""){
        alert("Please enter a task.");
        return;
    }

    let li=document.createElement("li");

    li.innerHTML=`
        ${task}
        <button onclick="this.parentElement.remove()">
            ❌
        </button>
    `;

    document.getElementById("taskList").appendChild(li);

    input.value="";

}


function flipCard(card){

    let answer = card.querySelector(".answer");

    if(answer.style.display === "block"){

        answer.style.display = "none";
        card.classList.remove("active");

    }else{

        answer.style.display = "block";
        card.classList.add("active");

    }

}

async function askAI(){

    let question = document.getElementById("userMessage").value;

    const response = await fetch("/ask",{

        method:"POST",

        headers:{
            "Content-Type":"application/x-www-form-urlencoded"
        },

        body:`question=${encodeURIComponent(question)}`

    });

    const data = await response.json();

    document.getElementById("chatMessages").innerHTML += `

    <div class="user-message">
    <b>You:</b> ${question}
    </div>

    <div class="bot-message">
    <b>AI:</b> ${data.answer}
    </div>

    `;
}
document.getElementById("userMessage").addEventListener("keypress",function(e){

    if(e.key==="Enter"){

        e.preventDefault();

        askAI();

    }

});
const links = document.querySelectorAll(".nav-links a");

links.forEach(link => {

    if(link.href === window.location.href){

        link.classList.add("active");

    }

});
function toggleDarkMode(){

document.body.classList.toggle("dark-mode");

if(document.body.classList.contains("dark-mode")){

localStorage.setItem("theme","dark");

document.getElementById("darkBtn").innerHTML="☀️ Light Mode";

}

else{

localStorage.setItem("theme","light");

document.getElementById("darkBtn").innerHTML="🌙 Dark Mode";

}

}

window.onload=function(){

let theme=localStorage.getItem("theme");

if(theme==="dark"){

document.body.classList.add("dark-mode");

document.getElementById("darkBtn").innerHTML="☀️ Light Mode";

}

}
const menuToggle=document.getElementById("menu-toggle");

const navLinks=document.getElementById("nav-links");

menuToggle.addEventListener("click",()=>{

navLinks.classList.toggle("active");

});