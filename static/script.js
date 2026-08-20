// ============================================
// TERRAMIND AI - CHAT ENGINE
// ============================================

const chatBox = document.getElementById("chatBox");
const messageInput = document.getElementById("messageInput");
const sendBtn = document.getElementById("sendBtn");
const clearChatBtn = document.getElementById("clearChatBtn");
const typingIndicator = document.getElementById("typingIndicator");


// ============================================
// ADD MESSAGE TO CHAT
// ============================================

function addMessage(message, type) {

    const messageWrapper = document.createElement("div");

    messageWrapper.classList.add(
        "message",
        type === "user"
            ? "user-message"
            : "bot-message"
    );


    const avatar = document.createElement("div");

    avatar.classList.add("message-avatar");

    avatar.textContent =
        type === "user"
            ? "👤"
            : "🌍";


    const content = document.createElement("div");

    content.classList.add("message-content");


    const name = document.createElement("span");

    name.classList.add("message-name");

    name.textContent =
        type === "user"
            ? "You"
            : "TerraMind AI";


    const text = document.createElement("p");

    text.textContent = message;


    content.appendChild(name);

    content.appendChild(text);


    messageWrapper.appendChild(avatar);

    messageWrapper.appendChild(content);


    chatBox.appendChild(messageWrapper);


    scrollToBottom();
}


// ============================================
// SCROLL CHAT TO BOTTOM
// ============================================

function scrollToBottom() {

    chatBox.scrollTo({

        top: chatBox.scrollHeight,

        behavior: "smooth"

    });
}


// ============================================
// SHOW TYPING
// ============================================

function showTyping() {

    typingIndicator.classList.remove("hidden");

    scrollToBottom();
}


// ============================================
// HIDE TYPING
// ============================================

function hideTyping() {

    typingIndicator.classList.add("hidden");
}


// ============================================
// SEND MESSAGE
// ============================================

async function sendMessage() {

    const message =
        messageInput.value.trim();


    // Empty message protection

    if (!message) {

        return;

    }


    // Show user message

    addMessage(
        message,
        "user"
    );


    // Clear input

    messageInput.value = "";

    messageInput.style.height = "auto";


    // Disable send button

    sendBtn.disabled = true;

    sendBtn.style.opacity = "0.5";


    // Show typing animation

    showTyping();


    try {

        const response =
            await fetch("/chat", {

                method: "POST",

                headers: {
                    "Content-Type":
                        "application/json"
                },

                body: JSON.stringify({

                    message: message

                })

            });


        const data =
            await response.json();


        hideTyping();


        if (data.success) {

            addMessage(
                data.response,
                "bot"
            );

        } else {

            addMessage(
                "🌍 Sorry Explorer, something went wrong. Please try again.",
                "bot"
            );

            console.error(
                data.error
            );
        }


    } catch (error) {

        hideTyping();


        addMessage(
            "🌍 TerraMind couldn't connect to the AI right now. Please check whether the Flask server is running.",
            "bot"
        );


        console.error(
            "Connection error:",
            error
        );

    }


    // Enable send button

    sendBtn.disabled = false;

    sendBtn.style.opacity = "1";


    // Focus input

    messageInput.focus();
}


// ============================================
// SEND BUTTON
// ============================================

sendBtn.addEventListener(
    "click",
    sendMessage
);


// ============================================
// ENTER KEY
// ============================================

messageInput.addEventListener(
    "keydown",
    function(event) {

        if (
            event.key === "Enter" &&
            !event.shiftKey
        ) {

            event.preventDefault();

            sendMessage();

        }

    }
);


// ============================================
// AUTO RESIZE TEXTAREA
// ============================================

messageInput.addEventListener(
    "input",
    function() {

        this.style.height =
            "auto";

        this.style.height =
            Math.min(
                this.scrollHeight,
                100
            ) + "px";

    }
);


// ============================================
// TOPIC BUTTONS
// ============================================

const topicButtons =
    document.querySelectorAll(
        ".topic-btn"
    );


topicButtons.forEach(
    function(button) {

        button.addEventListener(
            "click",
            function() {

                const question =
                    button.dataset.question;


                messageInput.value =
                    question;


                messageInput.focus();


                // Small animation

                button.style.transform =
                    "scale(0.96)";


                setTimeout(
                    function() {

                        button.style.transform =
                            "";

                    },
                    150
                );

            }
        );

    }
);


// ============================================
// CLEAR CHAT
// ============================================

clearChatBtn.addEventListener(
    "click",
    function() {

        chatBox.innerHTML = "";


        addMessage(
            "🌍 Chat cleared! Ready for a new Earth adventure, Explorer?",
            "bot"
        );


        messageInput.focus();

    }
);


// ============================================
// INITIAL FOCUS
// ============================================

messageInput.focus();
