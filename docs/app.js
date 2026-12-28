const modal = document.querySelector("#demo-modal");
const status = document.querySelector("#demo-status");
const output = document.querySelector("#demo-output code");
const testButton = document.querySelector("#send-demo");
const tokenInput = document.querySelector("#token-input");
const tokenPattern = /^[A-Za-z0-9_-]{1,128}$/;
let token = "";
let socket = null;

function getHttpOrigin() {
  return `${window.location.protocol}//${window.location.host}`;
}

function getWebSocketProtocol() {
  return window.location.protocol === "https:" ? "wss:" : "ws:";
}

function newToken() {
  const bytes = window.crypto.getRandomValues(new Uint8Array(32));
  let binary = "";
  for (const byte of bytes) binary += String.fromCharCode(byte);
  return window.btoa(binary).replaceAll("+", "-").replaceAll("/", "_").replace(/=+$/, "");
}

function refreshUrls() {
  const origin = getHttpOrigin();
  const websocketOrigin = `${getWebSocketProtocol()}//${window.location.host}`;
  document.querySelector("#webhook-url").textContent =
    `${origin}/webhook/${encodeURIComponent(token)}`;
  document.querySelector("#websocket-url").textContent =
    `${websocketOrigin}/ws/${encodeURIComponent(token)}`;
}

function showServiceUrls() {
  const origin = getHttpOrigin();
  const websocketOrigin = `${getWebSocketProtocol()}//${window.location.host}`;
  document.querySelector("#webhook-endpoint").textContent =
    `POST ${origin}/webhook/{token}`;
  document.querySelector("#websocket-endpoint").textContent =
    `GET ${websocketOrigin}/ws/{token}`;
  document.querySelector("#health-endpoint").textContent = `GET ${origin}/health`;
  document.querySelectorAll("#app-example-url").forEach(element => {
    element.textContent = `${websocketOrigin}/ws/YOUR_PRIVATE_TOKEN`;
  });
}

function setToken(value) {
  if (!tokenPattern.test(value)) {
    status.textContent = "Use 1–128 letters, numbers, hyphens, or underscores.";
    return;
  }
  if (socket) socket.close();
  socket = null;
  token = value;
  tokenInput.value = value;
  refreshUrls();
  status.textContent = "Private URLs ready. Copy them or send a sample event.";
  output.textContent = "Sample events will appear here.";
  testButton.disabled = false;
}

function generateToken() {
  setToken(newToken());
}

showServiceUrls();
document.querySelector("#open-demo").addEventListener("click", () => {
  generateToken();
  modal.showModal();
});
document.querySelector("#close-demo").addEventListener("click", () => modal.close());
modal.addEventListener("close", () => {
  if (socket) socket.close();
  socket = null;
});
document.querySelector("#new-token").addEventListener("click", generateToken);
document.querySelector("#use-token").addEventListener("click", () => {
  setToken(tokenInput.value);
});

document.querySelectorAll("[data-copy]").forEach((button) => {
  button.addEventListener("click", async () => {
    const value = document.querySelector(`#${button.dataset.copy}`).textContent;
    try {
      await window.navigator.clipboard.writeText(value);
      status.textContent = "URL copied to clipboard.";
    } catch (error) {
      status.textContent = `Could not copy URL: ${error.message}`;
    }
  });
});

testButton.addEventListener("click", () => {
  if (!token || socket) return;
  testButton.disabled = true;
  output.textContent = "Connecting to your private stream…";
  status.textContent = "Opening WebSocket connection.";
  socket = new window.WebSocket(document.querySelector("#websocket-url").textContent);
  socket.addEventListener("open", async () => {
    status.textContent = "Connected. Sending a sample webhook.";
    const sample = {
      message_id: `demo-${Date.now()}`,
      timestamp: new Date().toISOString(),
      type: "Donation",
      is_public: true,
      from_name: "Demo supporter",
      message: "Your Ko-fi events are connected!",
      amount: "5.00",
      currency: "USD",
    };
    try {
      const response = await window.fetch(
        document.querySelector("#webhook-url").textContent,
        {
          method: "POST",
          headers: { "Content-Type": "application/x-www-form-urlencoded" },
          body: new URLSearchParams({ data: JSON.stringify(sample) }),
        },
      );
      if (!response.ok) {
        throw new Error(`Bridge returned HTTP ${response.status}: ${await response.text()}`);
      }
    } catch (error) {
      status.textContent = `Demo failed: ${error.message}`;
      socket.close();
    }
  });
  socket.addEventListener("message", ({ data }) => {
    try {
      output.textContent = JSON.stringify(JSON.parse(data), null, 2);
      status.textContent = "Success — the sample arrived over your WebSocket.";
    } catch (error) {
      output.textContent = data;
      status.textContent = `Received a message that was not JSON: ${error.message}`;
    }
    socket.close();
  });
  socket.addEventListener("error", () => {
    status.textContent = "Could not connect. Check that the bridge is online and try again.";
    testButton.disabled = false;
  });
  socket.addEventListener("close", () => {
    socket = null;
    testButton.disabled = false;
  });
});
