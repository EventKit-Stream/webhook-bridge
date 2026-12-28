const modal = document.querySelector("#demo-modal");
const status = document.querySelector("#demo-status");
const output = document.querySelector("#demo-output code");
const testButton = document.querySelector("#send-demo");
const tokenInput = document.querySelector("#token-input");
const tokenPattern = /^[A-Za-z0-9_-]{1,128}$/;
let token = "";
let socket = null;
const revealedUrls = new Set();

function getHttpOrigin() {
  return `${window.location.protocol}//${window.location.host}`;
}

async function loadVersionBadge() {
  const badge = document.querySelector("#version-badge");
  try {
    const response = await window.fetch(`${getHttpOrigin()}/version`);
    if (!response.ok) {
      throw new Error(`Version endpoint returned HTTP ${response.status}.`);
    }
    const payload = await response.json();
    if (typeof payload.version !== "string" || !payload.version) {
      throw new Error("Version endpoint returned an invalid response.");
    }
    badge.textContent = `v${payload.version}`;
  } catch (error) {
    console.error("Could not load the service version.", error);
    badge.textContent = "Version unavailable";
    badge.title = "Could not fetch the service version from /version.";
  }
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
  const webhookUrl = `${origin}/webhook/${encodeURIComponent(token)}`;
  const websocketUrl = `${websocketOrigin}/ws/${encodeURIComponent(token)}`;
  updateUrlDisplays(webhookUrl, websocketUrl);
}

function updateUrlDisplays(webhookUrl, websocketUrl) {
  const maskedToken = token.length > 8
    ? `${token.slice(0, 4)}${"*".repeat(Math.min(9, token.length - 8))}${token.slice(-4)}`
    : "*".repeat(Math.min(9, token.length));
  const urls = [
    [
      "webhook-url",
      webhookUrl,
      `${getHttpOrigin()}/webhook/${maskedToken}`,
    ],
    [
      "websocket-url",
      websocketUrl,
      `${getWebSocketProtocol()}//${window.location.host}/ws/${maskedToken}`,
    ],
    [
      "landing-webhook-url",
      webhookUrl,
      `${getHttpOrigin()}/webhook/${maskedToken}`,
    ],
    [
      "landing-websocket-url",
      websocketUrl,
      `${getWebSocketProtocol()}//${window.location.host}/ws/${maskedToken}`,
    ],
  ];

  for (const [id, fullUrl, maskedUrl] of urls) {
    const element = document.querySelector(`#${id}`);
    element.dataset.fullUrl = fullUrl;
    element.dataset.maskedUrl = maskedUrl;
    element.textContent = revealedUrls.has(element.id) ? fullUrl : maskedUrl;
  }

  document.querySelectorAll("[data-reveal-target]").forEach((button) => {
    const revealed = revealedUrls.has(button.dataset.revealTarget);
    const label = button.dataset.revealLabel;
    button.setAttribute("aria-pressed", String(revealed));
    button.setAttribute(
      "aria-label",
      `${revealed ? "Hide" : "Reveal"} ${label} URL token`,
    );
    button.querySelector("[data-eye-open]").hidden = revealed;
    button.querySelector("[data-eye-closed]").hidden = !revealed;
  });
}

function showServiceUrls() {
  const origin = getHttpOrigin();
  const websocketOrigin = `${getWebSocketProtocol()}//${window.location.host}`;
  document.querySelector("#webhook-endpoint").textContent =
    `POST ${origin}/webhook/{token}`;
  document.querySelector("#websocket-endpoint").textContent =
    `GET ${websocketOrigin}/ws/{token}`;
  document.querySelector("#health-endpoint").textContent = `GET ${origin}/health`;
  document.querySelectorAll(".app-example-url").forEach(element => {
    element.textContent = `${websocketOrigin}/ws/YOUR_PRIVATE_TOKEN`;
  });
}

function setToken(value) {
  if (!tokenPattern.test(value)) {
    status.textContent = "Use 1–128 letters, numbers, hyphens, or underscores.";
    return;
  }
  if (value !== token) {
    revealedUrls.clear();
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
loadVersionBadge();
generateToken();
document.querySelectorAll("[data-open-demo]").forEach((button) => {
  button.addEventListener("click", () => {
    setToken(token);
    modal.showModal();
  });
});
document.querySelectorAll("[data-reveal-target]").forEach((button) => {
  button.addEventListener("click", () => {
    const targetId = button.dataset.revealTarget;
    if (revealedUrls.has(targetId)) {
      revealedUrls.delete(targetId);
    } else {
      revealedUrls.add(targetId);
    }
    const target = document.querySelector(`#${targetId}`);
    target.textContent = revealedUrls.has(targetId)
      ? target.dataset.fullUrl
      : target.dataset.maskedUrl;
    const revealed = revealedUrls.has(targetId);
    button.setAttribute("aria-pressed", String(revealed));
    button.setAttribute(
      "aria-label",
      `${revealed ? "Hide" : "Reveal"} ${button.dataset.revealLabel} URL token`,
    );
    button.querySelector("[data-eye-open]").hidden = revealed;
    button.querySelector("[data-eye-closed]").hidden = !revealed;
  });
});
document.querySelector("#landing-new-token").addEventListener("click", () => {
  generateToken();
  document.querySelector("#landing-url-status").textContent = "A new private URL pair is ready.";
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
    const target = document.querySelector(`#${button.dataset.copy}`);
    const value = target.dataset.fullUrl || target.textContent;
    const copyStatus = button.dataset.copyStatus
      ? document.querySelector(`#${button.dataset.copyStatus}`)
      : status;
    try {
      await window.navigator.clipboard.writeText(value);
      copyStatus.textContent = button.dataset.copyLabel
        ? `${button.dataset.copyLabel} copied to clipboard.`
        : "URL copied to clipboard.";
    } catch (error) {
      copyStatus.textContent = `Could not copy URL: ${error.message}`;
    }
  });
});

testButton.addEventListener("click", () => {
  if (!token || socket) return;
  testButton.disabled = true;
  output.textContent = "Connecting to your private stream…";
  status.textContent = "Opening WebSocket connection.";
  socket = new window.WebSocket(document.querySelector("#websocket-url").dataset.fullUrl);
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
        document.querySelector("#webhook-url").dataset.fullUrl,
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
