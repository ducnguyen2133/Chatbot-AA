/* module for importing other js files */
function include(file) {
  const script = document.createElement('script');
  script.src = file;
  script.type = 'text/javascript';
  script.defer = true;

  document.getElementsByTagName('head').item(0).appendChild(script);
}


// Bot pop-up intro
document.addEventListener("DOMContentLoaded", () => {
  const elemsTap = document.querySelector(".tap-target");
  // eslint-disable-next-line no-undef
  const instancesTap = M.TapTarget.init(elemsTap, {});
  instancesTap.open();
  setTimeout(() => {
    instancesTap.close();
  }, 4000);
});

/* import components */
include('./static/js/components/index.js');

window.addEventListener('load', () => {
  // initialization
  $(document).ready(() => {
    // Bot pop-up intro
    $("div").removeClass("tap-target-origin");

    // drop down menu for close, restart conversation & clear the chats.
    $(".dropdown-trigger").dropdown();

    // initiate the modal for displaying the charts,
    // if you dont have charts, then you comment the below line
    $(".modal").modal();

    // enable this if u have configured the bot to start the conversation.
    // showBotTyping();
    // $("#userInput").prop('disabled', true);

    // if you want the bot to start the conversation
    // customActionTrigger();
  });
  // Toggle the chatbot screen
  $("#profile_div").click(() => {
    $(".profile_div").toggle();
    $(".widget").toggle();
  });

  // clear function to clear the chat contents of the widget.
  $("#clear").click(() => {
    $(".chats").fadeOut("normal", () => {
      $(".chats").html("");
      $(".chats").fadeIn();
    });
  });

  // close function to close the widget.
  $("#close").click(() => {
    $(".profile_div").toggle();
    $(".widget").toggle();
    scrollToBottomOfResults();
  });
});

// Utility Functions
const debounce = (func, wait) => {
  let timeout;
  return function executedFunction(...args) {
    const later = () => {
      clearTimeout(timeout);
      func(...args);
    };
    clearTimeout(timeout);
    timeout = setTimeout(later, wait);
  };
};

const autoResizeTextarea = (element) => {
  element.style.height = 'auto';
  element.style.height = (element.scrollHeight) + 'px';
};

const scrollToBottom = () => {
  const chats = document.querySelector(".chats");
  chats.scrollTop = chats.scrollHeight;
};

// Chat Functions
const appendMessage = (message, type) => {
  const chats = document.querySelector(".chats");
  const messageDiv = document.createElement("div");
  const messageContent = document.createElement("div");
  
  messageDiv.className = "message-container";
  if (type === "user") {
    messageDiv.classList.add("user-message");
  }
  
  messageContent.className = type === "user" ? "userMsg" : "botMsg";

  // 👉 Thay vì textContent, ta dùng innerHTML và xử lý \n
  messageContent.innerHTML = message.replace(/\n/g, "<br>");
  
  messageDiv.appendChild(messageContent);
  
  chats.appendChild(messageDiv);
  scrollToBottom();
};

const showTypingIndicator = () => {
  const chats = document.querySelector(".chats");
  const typingDiv = document.createElement("div");
  typingDiv.className = "message-container";
  typingDiv.innerHTML = `
    <div class="typing-indicator">
      <span></span>
      <span></span>
      <span></span>
    </div>
  `;
  chats.appendChild(typingDiv);
  scrollToBottom();
  return typingDiv;
};

// Chat Widget Controls
const toggleChat = () => {
  const widget = document.querySelector(".widget");
  const toggleButton = document.querySelector(".chat-toggle");
  
  if (widget.classList.contains("show")) {
    widget.classList.remove("show");
    widget.classList.add("hide");
    toggleButton.classList.remove("active");
    
    // Wait for animation to finish before hiding
    setTimeout(() => {
      widget.style.display = "none";
    }, 300);
  } else {
    widget.style.display = "block";
    widget.classList.remove("hide");
    widget.classList.add("show");
    toggleButton.classList.add("active");
    scrollToBottom();
  }
};

const minimizeChat = () => {
  toggleChat();
};

const closeChat = () => {
  const widget = document.querySelector(".widget");
  const toggleButton = document.querySelector(".chat-toggle");
  
  widget.classList.remove("show");
  widget.classList.add("hide");
  toggleButton.classList.remove("active");
  
  setTimeout(() => {
    widget.style.display = "none";
    // Clear chat history
    const chats = document.querySelector(".chats");
    chats.innerHTML = `
      <div class="message-container">
        <div class="botMsg">
          Xin chào! Tôi là trợ lý ảo tư vấn tuyển sinh của Trường Đại học Công nghệ Thông tin và Truyền thông Thái Nguyên. 
          Tôi có thể giúp gì cho bạn?
        </div>
      </div>
    `;
  }, 300);
};

// Event Handlers
const handleUserInput = async () => {
  const userInput = document.getElementById("userInput");
  const message = userInput.value.trim();
  
  if (message) {
    // Clear input and reset height
    userInput.value = "";
    autoResizeTextarea(userInput);
    
    // Add user message
    appendMessage(message, "user");
    
    // Show typing indicator
    const typingIndicator = showTypingIndicator();
    
    try {
      // Send to Rasa and get response
      const response = await fetch("http://localhost:5005/webhooks/rest/webhook", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ message, sender: "user" }),
      });
      
      const data = await response.json();
      
      // Remove typing indicator
      typingIndicator.remove();
      
      // Add bot response(s)
      data.forEach(msg => {
        if (msg.text) {
          appendMessage(msg.text, "bot");
        }
      });
    } catch (error) {
      console.error("Error:", error);
      typingIndicator.remove();
      appendMessage("Xin lỗi, có lỗi xảy ra. Vui lòng thử lại sau.", "bot");
    }
  }
};

// Initialize
document.addEventListener("DOMContentLoaded", () => {
  const userInput = document.getElementById("userInput");
  const sendButton = document.getElementById("sendButton");
  const toggleButton = document.querySelector(".chat-toggle");
  const minimizeButton = document.querySelector(".minimize-button");
  const closeButton = document.querySelector(".close-button");
  
  // Auto-resize textarea
  userInput.addEventListener("input", () => {
    autoResizeTextarea(userInput);
  });
  
  // Send message on enter (without shift)
  userInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleUserInput();
    }
  });
  
  // Button click handlers
  sendButton.addEventListener("click", handleUserInput);
  toggleButton.addEventListener("click", toggleChat);
  minimizeButton.addEventListener("click", minimizeChat);
  closeButton.addEventListener("click", closeChat);
  
  // Initial scroll to bottom
  scrollToBottom();
});

// Add input event listener to show/hide send button
const userInput = document.getElementById('userInput');
const sendButton = document.getElementById('sendButton');

userInput.addEventListener('input', function() {
  if (this.value.trim() !== '') {
    sendButton.classList.add('visible');
  } else {
    sendButton.classList.remove('visible');
  }
});

$(document).ready(function() {
  // Existing code...

  // Handle maximize button click
  $('.maximize-button').click(function() {
    const widget = $('.widget');
    if (widget.hasClass('double-maximized')) {
      widget.removeClass('double-maximized maximized');
      $(this).html(`
        <svg width="14" height="14" viewBox="0 0 14 14" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M2 2H12V12" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M2 12L12 2" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
      `);
    } else if (widget.hasClass('maximized')) {
      widget.removeClass('maximized').addClass('double-maximized');
      $(this).html(`
        <svg width="14" height="14" viewBox="0 0 14 14" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M12 12H2V2" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M12 2L2 12" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        <div class="double-maximize-indicator"></div>
      `);
    } else {
      widget.removeClass('minimized').addClass('maximized');
      $(this).html(`
        <svg width="14" height="14" viewBox="0 0 14 14" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M12 12H2V2" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M12 2L2 12" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
      `);
    }
    
    // Adjust chat container height
    adjustChatContainerHeight();
  });

  // Handle minimize button click
  $('.minimize-button').click(function() {
    const widget = $('.widget');
    if (widget.hasClass('minimized')) {
      widget.removeClass('minimized maximized double-maximized');
      adjustChatContainerHeight();
    } else {
      widget.removeClass('maximized double-maximized').addClass('minimized');
    }
    
    // Reset maximize button icon
    $('.maximize-button').html(`
      <svg width="14" height="14" viewBox="0 0 14 14" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M2 2H12V12" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M2 12L12 2" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
      </svg>
    `);
  });

  // Function to adjust chat container height based on widget state
  function adjustChatContainerHeight() {
    const widget = $('.widget');
    const chats = $('.chats');
    
    if (widget.hasClass('double-maximized')) {
      chats.css('height', 'calc(100vh - 110px)');
    } else if (widget.hasClass('maximized')) {
      chats.css('height', 'calc(90vh - 110px)');
    } else {
      chats.css('height', 'calc(100% - 130px)');
    }
  }

  // Handle window resize
  $(window).resize(function() {
    adjustChatContainerHeight();
  });

  // ... existing code ...
});
