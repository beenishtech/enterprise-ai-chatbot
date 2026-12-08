const chat = document.getElementById("chat");
const form = document.getElementById("chatForm");
const input = document.getElementById("messageInput");
const sendBtn = document.getElementById("sendBtn");
const resetBtn = document.getElementById("resetBtn");
const suggestions = document.getElementById("suggestions");

const WELCOME =
  "Hello! 👋 I'm your virtual support assistant. How can I help you today?";

let sessionId = localStorage.getItem("chat_session_id") || null;
let history = []; // kept client-side too, so memory survives serverless cold starts

function timeNow() {
  return new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

function addMessage(text, role) {
  const wrap = document.createElement("div");
  wrap.className = `msg ${role === "error" ? "bot error" : role}`;

  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = text; // textContent prevents HTML injection

  const time = document.createElement("div");
  time.className = "time";
  time.textContent = timeNow();

  wrap.append(bubble, time);
  chat.appendChild(wrap);
  chat.scrollTop = chat.scrollHeight;
}

function showTyping() {
  const wrap = document.createElement("div");
  wrap.className = "msg bot typing";
  wrap.id = "typing";
  wrap.innerHTML = '<div class="bubble"><span></span><span></span><span></span></div>';
  chat.appendChild(wrap);
  chat.scrollTop = chat.scrollHeight;
}

function hideTyping() {
  const t = document.getElementById("typing");
  if (t) t.remove();
}

function setLoading(isLoading) {
  sendBtn.disabled = isLoading;
  input.disabled = isLoading;
  if (!isLoading) input.focus();
}

async function sendMessage(text) {
  const message = text.trim();
  if (!message) {
    addMessage("Please type a message before sending.", "error");
    return;
  }

  suggestions.style.display = "none";
  addMessage(message, "user");
  input.value = "";
  setLoading(true);
  showTyping();

  try {
    const res = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, session_id: sessionId, history }),
    });
    const data = await res.json().catch(() => ({}));
    hideTyping();

    if (!res.ok) {
      addMessage(data.error || "Something went wrong. Please try again.", "error");
    } else {
      sessionId = data.session_id;
      localStorage.setItem("chat_session_id", sessionId);
      history.push({ role: "user", content: message });
      history.push({ role: "assistant", content: data.reply });
      history = history.slice(-20);
      addMessage(data.reply, "bot");
    }
  } catch (err) {
    hideTyping();
    addMessage("Network error. Please check your connection and try again.", "error");
  } finally {
    setLoading(false);
  }
}

form.addEventListener("submit", (e) => {
  e.preventDefault();
  sendMessage(input.value);
});

suggestions.addEventListener("click", (e) => {
  if (e.target.classList.contains("chip")) sendMessage(e.target.textContent);
});

resetBtn.addEventListener("click", async () => {
  if (sessionId) {
    fetch("/reset", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: sessionId }),
    }).catch(() => {});
  }
  sessionId = null;
  history = [];
  localStorage.removeItem("chat_session_id");
  chat.innerHTML = "";
  suggestions.style.display = "flex";
  addMessage(WELCOME, "bot");
});

addMessage(WELCOME, "bot");
