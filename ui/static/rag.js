const ragHistory = [];

async function fetchRagJSON(url, options = {}) {
  const response = await fetch(url, options);
  if (!response.ok) {
    let message = `HTTP ${response.status}`;
    try {
      const data = await response.json();
      message = data.detail || message;
    } catch {
      message = await response.text() || message;
    }
    throw new Error(message);
  }
  return response.json();
}

function appendRagMessage(role, content, docs = [], searchQuery = "") {
  const messages = document.getElementById("ragMessages");
  const row = document.createElement("div");
  row.className = `chat-message ${role}`;
  const bubble = document.createElement("div");
  bubble.className = "chat-bubble";
  bubble.textContent = content;
  row.appendChild(bubble);
  messages.appendChild(row);

  if (role === "assistant" && docs.length) {
    const sources = document.createElement("details");
    sources.className = "assistant-details";
    const summary = document.createElement("summary");
    summary.textContent = `参照文書（${docs.length}件）`;
    sources.appendChild(summary);
    if (searchQuery) {
      const query = document.createElement("div");
      query.className = "small";
      query.textContent = `検索クエリ: ${searchQuery}`;
      sources.appendChild(query);
    }
    for (const [index, doc] of docs.entries()) {
      const item = document.createElement("div");
      item.className = "doc-item";
      item.style.marginTop = "8px";
      const title = document.createElement("strong");
      title.textContent = `[${index + 1}] ${doc.title || "タイトルなし"}`;
      const content = document.createElement("div");
      content.style.whiteSpace = "pre-wrap";
      content.style.marginTop = "6px";
      content.textContent = doc.content || "";
      item.append(title, content);
      sources.appendChild(item);
    }
    messages.appendChild(sources);
  }
  messages.scrollTop = messages.scrollHeight;
}

async function sendRagMessage(event) {
  event.preventDefault();
  const input = document.getElementById("ragChatInput");
  const button = document.getElementById("sendRagChatBtn");
  const status = document.getElementById("ragStatus");
  const message = input.value.trim();
  if (!message || button.disabled) return;

  const historyBefore = ragHistory.slice(-10);
  appendRagMessage("user", message);
  input.value = "";
  button.disabled = true;
  status.textContent = "検索・回答を生成中...";

  try {
    const data = await fetchRagJSON("/api/rag/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, history: historyBefore }),
    });
    const reply = data.reply || "回答を生成できませんでした。";
    ragHistory.push({ role: "user", content: message });
    ragHistory.push({ role: "assistant", content: reply });
    appendRagMessage("assistant", reply, data.docs || [], data.search_query || "");
    status.textContent = "回答しました";
  } catch (error) {
    appendRagMessage("assistant", `検索・回答に失敗しました: ${error.message}`);
    status.textContent = `エラー: ${error.message}`;
  } finally {
    button.disabled = false;
    input.focus();
  }
}

document.getElementById("ragChatForm").addEventListener("submit", sendRagMessage);
document.getElementById("ragChatInput").addEventListener("keydown", event => {
  if (event.key === "Enter" && event.ctrlKey) {
    document.getElementById("ragChatForm").requestSubmit();
  }
});
document.getElementById("clearRagChatBtn").addEventListener("click", () => {
  ragHistory.length = 0;
  const messages = document.getElementById("ragMessages");
  messages.replaceChildren();
  appendRagMessage(
    "assistant",
    "ナレッジに質問してください。会話の流れを踏まえて検索し、回答と参照文書を表示します。",
  );
  document.getElementById("ragStatus").textContent = "Azure AI Search を使ってナレッジに質問";
  document.getElementById("ragChatInput").focus();
});
