(() => {
  const state = {
    entries: [],
    levels: [],
    selectedRecordId: null,
    selectedDept: "all",
    verification: null,
  };

  const els = {
    treeSize: document.getElementById("tree-size"),
    rootHashShort: document.getElementById("root-hash-short"),
    recordList: document.getElementById("record-list"),
    selectedDept: document.getElementById("selected-dept"),
    selectedRecordId: document.getElementById("selected-record-id"),
    verdictCard: document.getElementById("verdict-card"),
    verdictBadge: document.getElementById("verdict-badge"),
    verdictSummary: document.getElementById("verdict-summary"),
    expectedRecordHash: document.getElementById("expected-record-hash"),
    actualRecordHash: document.getElementById("actual-record-hash"),
    expectedLeafHash: document.getElementById("expected-leaf-hash"),
    actualLeafHash: document.getElementById("actual-leaf-hash"),
    recordPayload: document.getElementById("record-payload"),
    merkleSvg: document.getElementById("merkle-svg"),
    btnTamper: document.getElementById("btn-tamper"),
    btnReset: document.getElementById("btn-reset"),
  };

  async function api(path, options = {}) {
    const res = await fetch(path, options);
    if (!res.ok) {
      const text = await res.text();
      throw new Error(`HTTP ${res.status}: ${text}`);
    }
    return res.json();
  }

  function renderRecordList() {
    els.recordList.innerHTML = "";
    const filtered = state.entries.filter(
      (e) => state.selectedDept === "all" || e.department === state.selectedDept
    );

    for (const entry of filtered) {
      const li = document.createElement("li");
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "record-item";
      if (entry.record_id === state.selectedRecordId) {
        btn.classList.add("active");
      }
      btn.innerHTML = `<span>${entry.record_id}</span><span class="seq-tag">#${entry.seq}</span>`;
      btn.addEventListener("click", () => selectRecord(entry.record_id));
      li.appendChild(btn);
      els.recordList.appendChild(li);
    }
  }

  function renderVerification(v) {
    state.verification = v;
    const isIntact = v.verdict === "INTACT";

    els.selectedDept.textContent = v.leaf.department;
    els.selectedRecordId.textContent = `${v.record_id} (seq #${v.seq})`;
    els.verdictBadge.textContent = v.verdict;
    els.verdictBadge.className = `verdict-badge ${isIntact ? "intact" : "changed"}`;
    els.verdictCard.className = `card verdict-card ${isIntact ? "is-intact" : "is-changed"}`;

    els.verdictSummary.textContent = isIntact
      ? "Cryptographic proof verified: Department DB record matches the signed Public Log Merkle root."
      : `TAMPER DETECTED: ${v.reasons.join(" | ")}`;

    els.expectedRecordHash.textContent = v.expected_record_hash;
    els.actualRecordHash.textContent = v.actual_record_hash;
    els.expectedLeafHash.textContent = v.expected_leaf_hash;
    els.actualLeafHash.textContent = v.actual_leaf_hash;

    els.actualRecordHash.parentElement.classList.toggle(
      "mismatch",
      v.expected_record_hash !== v.actual_record_hash
    );
    els.actualLeafHash.parentElement.classList.toggle(
      "mismatch",
      v.expected_leaf_hash !== v.actual_leaf_hash
    );

    els.recordPayload.textContent = JSON.stringify(v.record.payload, null, 2);
    renderMerkleTree();
  }

  function computePathAndSiblings(seq, levels) {
    const pathSet = new Set();
    const siblingSet = new Set();
    if (seq === null || seq === undefined || !levels.length) {
      return { pathSet, siblingSet };
    }
    let idx = seq;
    for (let lvl = 0; lvl < levels.length; lvl++) {
      pathSet.add(`${lvl}:${idx}`);
      const levelLen = levels[lvl].length;
      if (lvl < levels.length - 1) {
        if (idx % 2 === 0 && idx + 1 < levelLen) {
          siblingSet.add(`${lvl}:${idx + 1}`);
        } else if (idx % 2 === 1) {
          siblingSet.add(`${lvl}:${idx - 1}`);
        }
      }
      idx = Math.floor(idx / 2);
    }
    return { pathSet, siblingSet };
  }

  function renderMerkleTree() {
    const svg = els.merkleSvg;
    svg.innerHTML = "";
    const levels = state.levels;
    if (!levels.length) return;

    const leafCount = levels[0].length;
    const width = Math.max(760, leafCount * 28 + 60);
    const height = 360;
    svg.setAttribute("viewBox", `0 0 ${width} ${height}`);

    const seq = state.verification ? state.verification.seq : null;
    const isChanged = state.verification && state.verification.verdict === "CHANGED";
    const { pathSet, siblingSet } = computePathAndSiblings(seq, levels);

    const topPad = 36;
    const bottomPad = 42;
    const usableH = height - topPad - bottomPad;
    const numLevels = levels.length;

    const coords = [];
    for (let lvl = 0; lvl < numLevels; lvl++) {
      const y =
        numLevels === 1
          ? height / 2
          : height - bottomPad - (lvl / (numLevels - 1)) * usableH;
      const count = levels[lvl].length;
      const row = [];
      for (let i = 0; i < count; i++) {
        const x = ((i + 0.5) / count) * (width - 40) + 20;
        row.push({ x, y });
      }
      coords.push(row);
    }

    const ns = "http://www.w3.org/2000/svg";

    // Draw edges first
    for (let lvl = 0; lvl < numLevels - 1; lvl++) {
      for (let i = 0; i < levels[lvl].length; i++) {
        const parentIdx = Math.floor(i / 2);
        const p1 = coords[lvl][i];
        const p2 = coords[lvl + 1][parentIdx];
        const onPath = pathSet.has(`${lvl}:${i}`) && pathSet.has(`${lvl + 1}:${parentIdx}`);

        const line = document.createElementNS(ns, "line");
        line.setAttribute("x1", p1.x);
        line.setAttribute("y1", p1.y);
        line.setAttribute("x2", p2.x);
        line.setAttribute("y2", p2.y);
        line.setAttribute(
          "stroke",
          onPath ? (isChanged ? "#dc2626" : "#16a34a") : "#cbd5e1"
        );
        line.setAttribute("stroke-width", onPath ? "3" : "1.2");
        svg.appendChild(line);
      }
    }

    // Draw nodes
    for (let lvl = 0; lvl < numLevels; lvl++) {
      for (let i = 0; i < levels[lvl].length; i++) {
        const key = `${lvl}:${i}`;
        const { x, y } = coords[lvl][i];
        const onPath = pathSet.has(key);
        const isSibling = siblingSet.has(key);

        let fill = "#94a3b8";
        let radius = lvl === 0 ? 7 : 8;
        if (onPath) {
          fill = isChanged ? "#dc2626" : "#16a34a";
          radius = lvl === numLevels - 1 ? 12 : 9;
        } else if (isSibling) {
          fill = "#2563eb";
          radius = 8;
        }

        const circle = document.createElementNS(ns, "circle");
        circle.setAttribute("cx", x);
        circle.setAttribute("cy", y);
        circle.setAttribute("r", radius);
        circle.setAttribute("fill", fill);
        circle.setAttribute("stroke", "#ffffff");
        circle.setAttribute("stroke-width", "1.8");
        circle.classList.add("tree-node");

        const title = document.createElementNS(ns, "title");
        title.textContent =
          lvl === 0 && state.entries[i]
            ? `${state.entries[i].record_id} (#${i}) — ${levels[lvl][i].slice(0, 12)}...`
            : `Level ${lvl} Node ${i} — ${levels[lvl][i].slice(0, 12)}...`;
        circle.appendChild(title);

        if (lvl === 0 && state.entries[i]) {
          circle.addEventListener("click", () => selectRecord(state.entries[i].record_id));
        }
        svg.appendChild(circle);

        if (lvl === numLevels - 1) {
          const label = document.createElementNS(ns, "text");
          label.setAttribute("x", x);
          label.setAttribute("y", y - 16);
          label.setAttribute("text-anchor", "middle");
          label.setAttribute("font-size", "11");
          label.setAttribute("font-weight", "700");
          label.setAttribute("fill", onPath && isChanged ? "#dc2626" : "#14213d");
          label.textContent = onPath && isChanged ? "ROOT (MISMATCH)" : "SIGNED ROOT";
          svg.appendChild(label);
        }
      }
    }
  }

  async function selectRecord(recordId) {
    state.selectedRecordId = recordId;
    renderRecordList();
    const v = await api(`/verify/${encodeURIComponent(recordId)}`);
    renderVerification(v);
  }

  async function loadTree(keepSelection = true) {
    const tree = await api("/log/tree");
    state.entries = tree.entries;
    state.levels = tree.levels;
    els.treeSize.textContent = String(tree.tree_size);
    els.rootHashShort.textContent = `${tree.root_hash.slice(0, 16)}...`;

    if (!keepSelection || !state.selectedRecordId) {
      state.selectedRecordId = tree.entries.length ? tree.entries[0].record_id : null;
    }
    renderRecordList();
    if (state.selectedRecordId) {
      await selectRecord(state.selectedRecordId);
    }
  }

  document.querySelectorAll(".tab").forEach((tab) => {
    tab.addEventListener("click", () => {
      document.querySelectorAll(".tab").forEach((t) => t.classList.remove("active"));
      tab.classList.add("active");
      state.selectedDept = tab.dataset.dept;
      renderRecordList();
    });
  });

  els.btnTamper.addEventListener("click", async () => {
    await api("/demo/tamper", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ record_id: state.selectedRecordId }),
    });
    if (state.selectedRecordId) {
      await selectRecord(state.selectedRecordId);
    }
  });

  els.btnReset.addEventListener("click", async () => {
    await api("/demo/reset", { method: "POST" });
    await loadTree(true);
  });

  loadTree(false).catch((err) => {
    els.verdictSummary.textContent = `Error loading Bharat Trust Log: ${err.message}`;
  });
})();
