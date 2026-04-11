const state = {
  mode: "understand",
  issue: "",
  selectedNodeId: null,
  nodes: [],
  replies: [],
};

const refs = {
  modeSelect: document.getElementById("modeSelect"),
  exportBtn: document.getElementById("exportBtn"),
  seedDemo: document.getElementById("seedDemo"),
  issueInput: document.getElementById("issueInput"),
  brainDumpInput: document.getElementById("brainDumpInput"),
  aiDraftBtn: document.getElementById("aiDraftBtn"),
  clearBtn: document.getElementById("clearBtn"),
  replyNodeId: document.getElementById("replyNodeId"),
  replyText: document.getElementById("replyText"),
  addReplyBtn: document.getElementById("addReplyBtn"),
  chatLog: document.getElementById("chatLog"),
  nodeGrid: document.getElementById("nodeGrid"),
  nodeCardTemplate: document.getElementById("nodeCardTemplate"),
  mapMeta: document.getElementById("mapMeta"),
  inspector: document.getElementById("inspector"),
  coachList: document.getElementById("coachList"),
};

const uid = () => Math.random().toString(36).slice(2, 8);

function parseBrainDump(text) {
  const lines = text
    .split("\n")
    .map((line) => line.trim())
    .filter(Boolean);

  const nodes = [];
  lines.forEach((line) => {
    const lower = line.toLowerCase();
    let type = "claim";
    let status = "active";
    if (lower.includes("should") || lower.endsWith("?")) type = "position";
    if (lower.startsWith("because") || lower.includes("evidence") || lower.includes("data")) type = "reason";
    if (lower.startsWith("but") || lower.includes("however") || lower.includes("risk")) type = "objection";
    if (lower.includes("means") || lower.includes("define") || lower.includes("by ")) type = "definition";
    if (lower.includes("feel") || lower.includes("hurt") || lower.includes("afraid")) type = "emotion";
    if (lower.includes("not sure") || lower.includes("unclear") || lower.includes("unknown")) {
      type = "open-question";
      status = "needs evidence";
    }

    nodes.push({
      id: uid(),
      type,
      status,
      text: line,
      author: "participant",
      createdAt: new Date().toISOString(),
      linksTo: [],
    });
  });

  return nodes;
}

function generateDraftMap() {
  const issue = refs.issueInput.value.trim();
  const dump = refs.brainDumpInput.value.trim();
  if (!issue || !dump) {
    window.alert("Please provide a main issue and a brain dump.");
    return;
  }

  const parsedNodes = parseBrainDump(dump);
  const issueNode = {
    id: uid(),
    type: "issue",
    status: "possible crux",
    text: issue,
    author: "system",
    createdAt: new Date().toISOString(),
    linksTo: parsedNodes.map((n) => n.id),
  };

  state.issue = issue;
  state.nodes = [issueNode, ...parsedNodes];
  state.replies = [];
  state.selectedNodeId = issueNode.id;
  render();
}

function addReply() {
  const nodeId = refs.replyNodeId.value.trim();
  const text = refs.replyText.value.trim();
  const target = state.nodes.find((n) => n.id === nodeId);

  if (!nodeId || !text || !target) {
    window.alert("Provide a valid node id and reply text.");
    return;
  }

  const prefix = state.mode === "resolve" ? "Concern" : "Reply";
  state.replies.push({ nodeId, text: `${prefix}: ${text}` });
  if (target.status === "active") target.status = "disputed";

  refs.replyText.value = "";
  render();
}

function getCoachingSuggestions() {
  const unresolved = state.nodes.filter((n) => ["disputed", "needs evidence", "unresolved"].includes(n.status));
  const emotionCount = state.nodes.filter((n) => n.type === "emotion").length;
  const objectionCount = state.nodes.filter((n) => n.type === "objection").length;

  const suggestions = [];
  if (objectionCount && !unresolved.length) {
    suggestions.push("You have objections, but none are marked unresolved. Consider marking the strongest open concern.");
  }
  if (emotionCount && state.mode !== "resolve") {
    suggestions.push("Emotional concerns detected. Consider switching to Resolve mode for acknowledgment prompts.");
  }
  if (unresolved.length > 2) {
    suggestions.push("Multiple unresolved branches exist. Ask each side what evidence would change their mind.");
  }
  if (!suggestions.length) {
    suggestions.push("Map looks balanced. Next step: identify one likely crux and test that branch first.");
  }

  return suggestions;
}

function selectNode(nodeId) {
  state.selectedNodeId = nodeId;
  render();
}

function exportSummary() {
  const open = state.nodes.filter((n) => n.status === "disputed" || n.status === "needs evidence");
  const summary = {
    product: "Clarify",
    issue: state.issue,
    mode: state.mode,
    nodeCount: state.nodes.length,
    unresolved: open.map((n) => ({ id: n.id, type: n.type, text: n.text })),
    generatedAt: new Date().toISOString(),
  };

  const blob = new Blob([JSON.stringify(summary, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "clarify-summary.json";
  a.click();
  URL.revokeObjectURL(url);
}

function renderInspector() {
  const node = state.nodes.find((n) => n.id === state.selectedNodeId);
  if (!node) {
    refs.inspector.classList.add("empty");
    refs.inspector.textContent = "Select a node to inspect summaries, unresolved objections, and suggested next moves.";
    return;
  }

  refs.inspector.classList.remove("empty");
  const linkedReplies = state.replies.filter((r) => r.nodeId === node.id);
  refs.inspector.innerHTML = `
    <strong>${node.type.toUpperCase()} • ${node.id}</strong>
    <p>${node.text}</p>
    <p><strong>Status:</strong> ${node.status}</p>
    <p><strong>AI summary:</strong> ${node.type === "emotion" ? "Emotional concern likely driving part of the disagreement." : "This point appears structurally relevant to the current disagreement map."}</p>
    <p><strong>Suggested next move:</strong> ${node.status === "needs evidence" ? "Attach one source or convert to an explicit open question." : "Ask the other side to steelman this point before rebutting."}</p>
    <p><strong>Replies:</strong> ${linkedReplies.length ? linkedReplies.map((r) => r.text).join(" • ") : "None yet."}</p>
  `;
}

function render() {
  refs.mapMeta.textContent = `${state.nodes.length} nodes`;

  refs.nodeGrid.innerHTML = "";
  state.nodes.forEach((node) => {
    const card = refs.nodeCardTemplate.content.firstElementChild.cloneNode(true);
    card.classList.add(node.type);
    if (node.id === state.selectedNodeId) card.classList.add("selected");

    card.querySelector(".node-kind").textContent = node.type;
    card.querySelector(".node-kind").classList.add(node.type);
    card.querySelector(".node-status").textContent = node.status;
    card.querySelector(".node-title").textContent = node.text;
    card.querySelector(".node-meta").textContent = `${node.id} • ${node.author}`;

    card.addEventListener("click", () => selectNode(node.id));
    refs.nodeGrid.appendChild(card);
  });

  refs.chatLog.innerHTML = "";
  state.replies.forEach((reply) => {
    const li = document.createElement("li");
    li.textContent = `${reply.nodeId}: ${reply.text}`;
    refs.chatLog.appendChild(li);
  });

  refs.coachList.innerHTML = "";
  getCoachingSuggestions().forEach((tip) => {
    const li = document.createElement("li");
    li.textContent = tip;
    refs.coachList.appendChild(li);
  });

  renderInspector();
}

function loadDemo() {
  refs.issueInput.value = "Should our startup pivot to B2B?";
  refs.brainDumpInput.value = [
    "We should pivot because sales cycles are clearer in B2B.",
    "But we risk abandoning current users who trust us.",
    "I feel nervous that our runway is too short for another failed experiment.",
    "Evidence: three pilot customers asked for admin controls.",
    "Not sure whether support costs will rise or fall.",
    "By 'pivot' we mean B2B-first, not shutting down consumer immediately.",
  ].join("\n");
}

refs.modeSelect.addEventListener("change", (event) => {
  state.mode = event.target.value;
  render();
});
refs.aiDraftBtn.addEventListener("click", generateDraftMap);
refs.addReplyBtn.addEventListener("click", addReply);
refs.seedDemo.addEventListener("click", loadDemo);
refs.exportBtn.addEventListener("click", exportSummary);
refs.clearBtn.addEventListener("click", () => {
  state.issue = "";
  state.nodes = [];
  state.replies = [];
  state.selectedNodeId = null;
  refs.issueInput.value = "";
  refs.brainDumpInput.value = "";
  refs.replyNodeId.value = "";
  refs.replyText.value = "";
  render();
});

render();
