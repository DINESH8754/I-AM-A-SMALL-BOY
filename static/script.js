const BOT_LABEL = "I AM A SMALL BOY";

const chatBox = document.getElementById("chat-box");
const input = document.getElementById("user-input");
const sendBtn = document.getElementById("send-btn");
const micBtn = document.getElementById("mic-btn");
const speakToggle = document.getElementById("speak-toggle");

let botVoiceEnabled = true;

// one time intro
appendMessage(`Hello! I am ${BOT_LABEL} chatbot. How can I help you?`, "bot");

sendBtn.addEventListener("click", sendMessage);

input.addEventListener("keypress", function (e) {
  if (e.key === "Enter") {
    sendMessage();
  }
});

// ✅ fixed speaker toggle
speakToggle.addEventListener("click", function () {
  botVoiceEnabled = !botVoiceEnabled;
  speakToggle.textContent = botVoiceEnabled ? "🔊 ON" : "🔇 OFF";

  // voice off pannumbodhu current speech stop
  if (!botVoiceEnabled && "speechSynthesis" in window) {
    window.speechSynthesis.cancel();
  }
});

function appendMessage(text, type) {
  const div = document.createElement("div");
  div.className = `message ${type}`;
  div.textContent = text;
  chatBox.appendChild(div);
  chatBox.scrollTop = chatBox.scrollHeight;
}

function speakText(text) {
  if (!botVoiceEnabled) return;
  if (!("speechSynthesis" in window)) return;

  // previous speech stop
  window.speechSynthesis.cancel();

  const utter = new SpeechSynthesisUtterance(text);
  utter.lang = "en-IN";
  utter.rate = 1;
  utter.pitch = 1;

  window.speechSynthesis.speak(utter);
}

async function sendMessage() {
  const message = input.value.trim();
  if (!message) return;

  appendMessage("You: " + message, "user");
  input.value = "";

  try {
    const response = await fetch("/chat", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ message: message })
    });

    const data = await response.json();
    const reply = data.response || "No response";

    appendMessage(reply, "bot");
    speakText(reply);

  } catch (error) {
    appendMessage("Server error. Please try again.", "bot");
  }
}

// ✅ mic input
const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

if (!SpeechRecognition) {
  micBtn.disabled = true;
  micBtn.title = "Speech Recognition not supported. Use Google Chrome.";
} else {
  const recognition = new SpeechRecognition();
  recognition.lang = "en-IN";
  recognition.interimResults = false;
  recognition.continuous = false;

  micBtn.addEventListener("click", function () {
    recognition.start();
    micBtn.textContent = "🎙️...";
  });

  recognition.onresult = function (event) {
    const spokenText = event.results[0][0].transcript;
    input.value = spokenText;
    micBtn.textContent = "🎙️";
    sendMessage();
  };

  recognition.onerror = function () {
    micBtn.textContent = "🎙️";
    appendMessage("Mic error. Please allow microphone permission.", "bot");
  };

  recognition.onend = function () {
    micBtn.textContent = "🎙️";
  };
}