(() => {
  const I18N = {
    en: {
      title: "Bharat Trust Log",
      subtitle: "Citizen Record Checker & Merkle Tamper Visualizer",
      treeSize: "Tree Size",
      signedRoot: "Signed Root",
      tamperBtn: "Simulate Tamper",
      resetBtn: "Demo Reset",
      deptRecords: "Department Records",
      tabAll: "All",
      tabLand: "Land",
      tabRti: "RTI",
      tabCerts: "Certs",
      intact: "INTACT",
      changed: "CHANGED",
      intactSummary:
        "Cryptographic proof verified: Department DB record matches the signed Public Log Merkle root.",
      changedSummaryPrefix: "TAMPER DETECTED: ",
      expRec: "Expected Record Hash (Public Log)",
      actRec: "Actual Record Hash (Dept DB)",
      expLeaf: "Expected Leaf Hash",
      actLeaf: "Actual Leaf Hash",
      payloadTitle: "Current Department Record Payload",
      treeTitle: "Interactive Merkle Tree",
      treeHint:
        "Click any leaf node to verify. Tampered records turn the path red all the way to the root.",
      legIntact: "Verified Path",
      legChanged: "Tampered Path",
      legSibling: "Sibling Proof",
      limitsTitle: "Honest Limits & Threat Model",
      provesTitle: "What Bharat Trust Log Proves",
      provesList: [
        "Tamper-evident after logging: silent edits, deletions, or backdating are caught against the signed Merkle root.",
        "Cryptographic inclusion & consistency: Ed25519 checkpoints and RFC 6962 proofs prevent silent history rewrites.",
        "No PII in public log: personal payloads stay in the department DB; only salted SHA-256 hashes are public.",
      ],
      notProvesTitle: "What It Does NOT Prove",
      notProvesList: [
        "Cannot prove a record was true before it was first logged (initial issuance integrity relies on department authority).",
        "An offline receipt/QR check proves inclusion in a trusted checkpoint, not current global consistency without a fresh witness.",
        "Authorized versioned corrections (v2, revoked) are allowed and transparently appended as new leaves.",
      ],
    },
    hi: {
      title: "भारत ट्रस्ट लॉग",
      subtitle: "नागरिक अभिलेख जांच और मर्कल छेड़छाड़ विज़ुअलाइज़र",
      treeSize: "ट्री आकार",
      signedRoot: "हस्ताक्षरित रूट",
      tamperBtn: "छेड़छाड़ का अनुकरण करें",
      resetBtn: "डेमो रीसेट",
      deptRecords: "विभागीय अभिलेख",
      tabAll: "सभी",
      tabLand: "भूमि",
      tabRti: "आरटीआई",
      tabCerts: "प्रमाणपत्र",
      intact: "अखंडित",
      changed: "बदला हुआ",
      intactSummary:
        "क्रिप्टोग्राफ़िक प्रमाण सत्यापित: विभागीय डेटाबेस अभिलेख हस्ताक्षरित पब्लिक लॉग मर्कल रूट से मेल खाता है।",
      changedSummaryPrefix: "छेड़छाड़ पकड़ी गई: ",
      expRec: "अपेक्षित अभिलेख हैश (पब्लिक लॉग)",
      actRec: "वास्तविक अभिलेख हैश (विभागीय DB)",
      expLeaf: "अपेक्षित लीफ हैश",
      actLeaf: "वास्तविक लीफ हैश",
      payloadTitle: "वर्तमान विभागीय अभिलेख विवरण",
      treeTitle: "इंटरैक्टिव मर्कल ट्री",
      treeHint:
        "सत्यापित करने के लिए किसी भी लीफ नोड पर क्लिक करें। छेड़छाड़ होने पर रूट तक पूरा पथ लाल हो जाता है।",
      legIntact: "सत्यापित पथ",
      legChanged: "छेड़छाड़ पथ",
      legSibling: "सिबलिंग प्रमाण",
      limitsTitle: "ईमानदार सीमाएं और खतरा मॉडल",
      provesTitle: "भारत ट्रस्ट लॉग क्या सिद्ध करता है",
      provesList: [
        "लॉगिंग के बाद छेड़छाड़-रोधी: किसी भी गुप्त बदलाव, विलोपन या बैकडेटिंग को हस्ताक्षरित मर्कल रूट से पकड़ा जाता है।",
        "क्रिप्टोग्राफ़िक समावेशन और संगति: Ed25519 चेकपॉइंट और RFC 6962 प्रमाण इतिहास को चुपचाप बदलने से रोकते हैं।",
        "पब्लिक लॉग में कोई व्यक्तिगत डेटा नहीं: केवल सॉल्टेड SHA-256 हैश सार्वजनिक होते हैं।",
      ],
      notProvesTitle: "यह क्या सिद्ध नहीं करता है",
      notProvesList: [
        "यह सिद्ध नहीं कर सकता कि पहली बार लॉग होने से पहले कोई अभिलेख सत्य था।",
        "ऑफ़लाइन रसीद/QR जांच केवल विश्वसनीय चेकपॉइंट में समावेशन सिद्ध करती है, वर्तमान वैश्विक संगति नहीं।",
        "अधिकृत संशोधित संस्करण (v2, निरस्त) पारदर्शी रूप से नए लीफ के रूप में जोड़े जाते हैं।",
      ],
    },
    mr: {
      title: "भारत ट्रस्ट लॉग",
      subtitle: "नागरी अभिलेख तपासणी आणि मर्कल छेडछाड दर्शक",
      treeSize: "ट्री आकार",
      signedRoot: "स्वाक्षरीकृत रूट",
      tamperBtn: "छेडछाड अनुकरण करा",
      resetBtn: "डेमो रीसेट",
      deptRecords: "विभागीय अभिलेख",
      tabAll: "सर्व",
      tabLand: "भूमी",
      tabRti: "माहिती",
      tabCerts: "प्रमाणपत्र",
      intact: "अखंड",
      changed: "बदललेले",
      intactSummary:
        "क्रिप्टोग्राफिक पुरावा पडताळला: विभागीय डेटाबेस अभिलेख स्वाक्षरीकृत पब्लिक लॉग मर्कल रूटशी जुळतो.",
      changedSummaryPrefix: "छेडछाड आढळली: ",
      expRec: "अपेक्षित अभिलेख हॅश (पब्लिक लॉग)",
      actRec: "प्रत्यक्ष अभिलेख हॅश (विभागीय DB)",
      expLeaf: "अपेक्षित लीफ हॅश",
      actLeaf: "प्रत्यक्ष लीफ हॅश",
      payloadTitle: "सध्याचा विभागीय अभिलेख तपशील",
      treeTitle: "परस्परसंवादी मर्कल ट्री",
      treeHint:
        "पडताळणीसाठी कोणत्याही लीफ नोडवर क्लिक करा. छेडछाड झाल्यास रूटपर्यंतचा संपूर्ण मार्ग लाल होतो.",
      legIntact: "पडताळलेला मार्ग",
      legChanged: "छेडछाड मार्ग",
      legSibling: "सिबलिंग पुरावा",
      limitsTitle: "प्रामाणिक मर्यादा आणि धोका मॉडेल",
      provesTitle: "भारत ट्रस्ट लॉग काय सिद्ध करतो",
      provesList: [
        "नोंदणीनंतर छेडछाड-प्रतिरोधक: कोणताही गुप्त बदल, डिलीट किंवा बॅकडेटिंग स्वाक्षरीकृत मर्कल रूटद्वारे पकडले जाते.",
        "क्रिप्टोग्राफिक समावेश आणि सुसंगतता: Ed25519 चेकपॉइंट्स आणि RFC 6962 पुरावे इतिहास बदलण्यापासून रोखतात.",
        "पब्लिक लॉगमध्ये वैयक्तिक माहिती नाही: फक्त सॉल्टेड SHA-256 हॅश सार्वजनिक केले जातात.",
      ],
      notProvesTitle: "हे काय सिद्ध करत नाही",
      notProvesList: [
        "प्रथम नोंदणी होण्यापूर्वी अभिलेख खरा होता हे हे सिद्ध करू शकत नाही.",
        "ऑफलाइन पावती/QR तपासणी केवळ विश्वासार्ह चेकपॉइंटमधील समावेश सिद्ध करते, सध्याची जागतिक सुसंगतता नाही.",
        "अधिकृत नवीन आवृत्त्या (v2, रद्द) पारदर्शकपणे नवीन लीफ म्हणून जोडल्या जातात.",
      ],
    },
  };

  const state = {
    lang: "en",
    departments: {},
    entries: [],
    levels: [],
    selectedRecordId: null,
    selectedDept: "all",
    verification: null,
  };

  const els = {
    uiTitle: document.getElementById("ui-title"),
    uiSubtitle: document.getElementById("ui-subtitle"),
    lblTreeSize: document.getElementById("lbl-tree-size"),
    lblSignedRoot: document.getElementById("lbl-signed-root"),
    lblDeptRecords: document.getElementById("lbl-dept-records"),
    tabAll: document.getElementById("tab-all"),
    tabLand: document.getElementById("tab-land"),
    tabRti: document.getElementById("tab-rti"),
    tabCerts: document.getElementById("tab-certs"),
    lblExpRec: document.getElementById("lbl-exp-rec"),
    lblActRec: document.getElementById("lbl-act-rec"),
    lblExpLeaf: document.getElementById("lbl-exp-leaf"),
    lblActLeaf: document.getElementById("lbl-act-leaf"),
    lblPayload: document.getElementById("lbl-payload"),
    lblTreeTitle: document.getElementById("lbl-tree-title"),
    lblTreeHint: document.getElementById("lbl-tree-hint"),
    lblLegIntact: document.getElementById("lbl-leg-intact"),
    lblLegChanged: document.getElementById("lbl-leg-changed"),
    lblLegSibling: document.getElementById("lbl-leg-sibling"),
    lblLimitsTitle: document.getElementById("lbl-limits-title"),
    lblProvesTitle: document.getElementById("lbl-proves-title"),
    lblNotProvesTitle: document.getElementById("lbl-not-proves-title"),
    listProves: document.getElementById("list-proves"),
    listNotProves: document.getElementById("list-not-proves"),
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

  function getDeptLabel(deptId) {
    const d = state.departments[deptId];
    if (!d) return deptId;
    if (state.lang === "hi" && d.name_hi) return d.name_hi;
    if (state.lang === "mr" && d.name_mr) return d.name_mr;
    return d.name || deptId;
  }

  function applyLanguage(lang) {
    state.lang = lang;
    const t = I18N[lang] || I18N.en;
    els.uiTitle.textContent = t.title;
    els.uiSubtitle.textContent = t.subtitle;
    els.lblTreeSize.textContent = t.treeSize;
    els.lblSignedRoot.textContent = t.signedRoot;
    els.btnTamper.textContent = t.tamperBtn;
    els.btnReset.textContent = t.resetBtn;
    els.lblDeptRecords.textContent = t.deptRecords;
    els.tabAll.textContent = t.tabAll;
    els.tabLand.textContent = t.tabLand;
    els.tabRti.textContent = t.tabRti;
    els.tabCerts.textContent = t.tabCerts;
    els.lblExpRec.textContent = t.expRec;
    els.lblActRec.textContent = t.actRec;
    els.lblExpLeaf.textContent = t.expLeaf;
    els.lblActLeaf.textContent = t.actLeaf;
    els.lblPayload.textContent = t.payloadTitle;
    els.lblTreeTitle.textContent = t.treeTitle;
    els.lblTreeHint.textContent = t.treeHint;
    els.lblLegIntact.textContent = t.legIntact;
    els.lblLegChanged.textContent = t.legChanged;
    els.lblLegSibling.textContent = t.legSibling;
    els.lblLimitsTitle.textContent = t.limitsTitle;
    els.lblProvesTitle.textContent = t.provesTitle;
    els.lblNotProvesTitle.textContent = t.notProvesTitle;

    els.listProves.innerHTML = t.provesList.map((item) => `<li>${item}</li>`).join("");
    els.listNotProves.innerHTML = t.notProvesList.map((item) => `<li>${item}</li>`).join("");

    if (state.verification) {
      renderVerification(state.verification);
    }
  }

  function renderRecordList() {
    els.recordList.innerHTML = "";
    const filtered = state.entries.filter(
      (e) => state.selectedDept === "all" || e.department === state.selectedDept
    );
    const countPill = document.getElementById("record-count-pill");
    if (countPill) countPill.textContent = String(filtered.length);

    for (const entry of filtered) {
      const li = document.createElement("li");
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "record-item";
      if (entry.record_id === state.selectedRecordId) {
        btn.classList.add("active");
      }
      btn.innerHTML = `<span class="record-id">${entry.record_id}</span><span class="record-meta">seq #${entry.seq} · v${entry.version} (${entry.status})</span>`;
      btn.addEventListener("click", () => selectRecord(entry.record_id));
      li.appendChild(btn);
      els.recordList.appendChild(li);
    }
  }

  function renderKvList(container, obj) {
    if (!container || !obj) return;
    container.innerHTML = Object.entries(obj)
      .map(([k, val]) => {
        const display = typeof val === "string" && val.length > 28 ? `${val.slice(0, 18)}...${val.slice(-6)}` : String(val);
        return `<div class="kv-row"><span class="kv-key">${k.replace(/_/g, " ")}</span><span class="kv-val" title="${String(val)}">${display}</span></div>`;
      })
      .join("");
  }

  function renderVerification(v) {
    state.verification = v;
    const isIntact = v.verdict === "INTACT";
    const t = I18N[state.lang] || I18N.en;

    els.selectedDept.textContent = getDeptLabel(v.leaf.department);
    els.selectedRecordId.textContent = `${v.record_id} (seq #${v.seq})`;
    els.verdictBadge.textContent = isIntact ? t.intact : t.changed;
    els.verdictBadge.className = `verdict-badge ${isIntact ? "intact" : "changed"}`;
    els.verdictCard.className = `card verdict-card ${isIntact ? "is-intact" : "is-changed"}`;

    els.verdictSummary.textContent = isIntact
      ? t.intactSummary
      : `${t.changedSummaryPrefix}${v.reasons.join(" | ")}`;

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
    renderKvList(document.getElementById("record-kv"), v.record.payload);
    const pubLogEl = document.getElementById("public-log-entry");
    if (pubLogEl && v.leaf) {
      const pubView = {
        seq: v.leaf.seq,
        record_id: v.leaf.record_id,
        department: v.leaf.department,
        version: v.leaf.version,
        status: v.leaf.status,
        prev_record_hash: v.leaf.prev_record_hash,
        issued_at: v.leaf.issued_at,
        record_hash: v.leaf.record_hash,
        leaf_hash: v.leaf.leaf_hash,
        pii_stored: false,
      };
      pubLogEl.textContent = JSON.stringify(pubView, null, 2);
      renderKvList(document.getElementById("public-log-kv"), {
        seq: pubView.seq,
        version: `v${pubView.version} (${pubView.status})`,
        record_hash: pubView.record_hash,
        leaf_hash: pubView.leaf_hash,
        personal_data: "NONE (Zero PII)",
      });
    }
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
          onPath ? (isChanged ? "#b42318" : "#01472e") : "rgba(1, 71, 46, 0.2)"
        );
        line.setAttribute("stroke-width", onPath ? "3" : "1.2");
        svg.appendChild(line);
      }
    }

    for (let lvl = 0; lvl < numLevels; lvl++) {
      for (let i = 0; i < levels[lvl].length; i++) {
        const key = `${lvl}:${i}`;
        const { x, y } = coords[lvl][i];
        const onPath = pathSet.has(key);
        const isSibling = siblingSet.has(key);

        let fill = "#ccd5ae";
        let radius = lvl === 0 ? 7 : 8;
        if (onPath) {
          fill = isChanged ? "#b42318" : "#01472e";
          radius = lvl === numLevels - 1 ? 12 : 9;
        } else if (isSibling) {
          fill = "#a3b18a";
          radius = 8;
        }

        const circle = document.createElementNS(ns, "circle");
        circle.setAttribute("cx", x);
        circle.setAttribute("cy", y);
        circle.setAttribute("r", radius);
        circle.setAttribute("fill", fill);
        circle.setAttribute("stroke", "#fefae0");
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
          label.setAttribute("fill", onPath && isChanged ? "#b42318" : "#01472e");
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

  async function refreshWatchdogStatus() {
    const banner = document.getElementById("watchdog-banner");
    const title = document.getElementById("watchdog-title");
    const detail = document.getElementById("watchdog-detail");
    const count = document.getElementById("watchdog-count");
    if (!banner) return;
    const status = await api("/watchdog/status");
    if (status.status === "INTACT") {
      banner.classList.remove("watchdog-alarm");
      banner.classList.add("watchdog-intact");
      title.textContent = `ALL ${status.checked_records} INTACT`;
      detail.textContent = "Dept DB matches signed log";
    } else {
      banner.classList.remove("watchdog-intact");
      banner.classList.add("watchdog-alarm");
      const first = status.alerts[0];
      title.textContent = `${status.alert_count} TAMPER ALARM`;
      detail.textContent = `${first.type} on ${first.record_id} (seq ${first.seq})`;
    }
    count.textContent = `${status.checked_records} checked · ${status.alert_count} alerts`;
    const navBadge = document.getElementById("nav-record-badge");
    if (navBadge) navBadge.textContent = String(status.checked_records);
  }

  async function loadInitial() {
    const [deptCfg, tree] = await Promise.all([
      api("/config/departments"),
      api("/log/tree"),
    ]);
    for (const d of deptCfg.departments) {
      state.departments[d.id] = d;
    }
    state.entries = tree.entries;
    state.levels = tree.levels;
    els.treeSize.textContent = String(tree.tree_size);
    els.rootHashShort.textContent = `${tree.root_hash.slice(0, 16)}...`;

    if (!state.selectedRecordId && tree.entries.length) {
      state.selectedRecordId = tree.entries[0].record_id;
    }
    renderRecordList();
    if (state.selectedRecordId) {
      await selectRecord(state.selectedRecordId);
    }
    await refreshWatchdogStatus();
  }

  document.querySelectorAll(".nav-tab").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".nav-tab").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      const targetId = btn.dataset.view;
      document.querySelectorAll(".view-panel").forEach((panel) => {
        const active = panel.id === targetId;
        panel.classList.toggle("active", active);
        panel.hidden = !active;
      });
      if (targetId === "view-qr" && typeof generateQrForSelected === "function") {
        generateQrForSelected();
      }
    });
  });

  document.querySelectorAll(".lang-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".lang-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      applyLanguage(btn.dataset.lang);
    });
  });

  document.querySelectorAll(".tab").forEach((tab) => {
    tab.addEventListener("click", () => {
      document.querySelectorAll(".tab").forEach((t) => t.classList.remove("active"));
      tab.classList.add("active");
      state.selectedDept = tab.dataset.dept;
      renderRecordList();
    });
  });

  const btnLegalV2 = document.getElementById("btn-legal-v2");
  if (btnLegalV2) {
    btnLegalV2.addEventListener("click", async () => {
      if (!state.selectedRecordId) return;
      const current = await api(`/verify/${encodeURIComponent(state.selectedRecordId)}`);
      const nextPayload = {
        ...current.record.payload,
        legal_correction_version: current.record.version + 1,
        authorized_note: "Lawful versioned update (v1 -> v2)",
      };
      await api(`/dept/records/${encodeURIComponent(state.selectedRecordId)}/correct`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ payload: nextPayload, status: "active" }),
      });
      const tree = await api("/log/tree");
      state.entries = tree.entries;
      state.levels = tree.levels;
      els.treeSize.textContent = String(tree.tree_size);
      els.rootHashShort.textContent = `${tree.root_hash.slice(0, 16)}...`;
      renderRecordList();
      await selectRecord(state.selectedRecordId);
      await refreshWatchdogStatus();
    });
  }

  els.btnTamper.addEventListener("click", async () => {
    await api("/demo/tamper", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ record_id: state.selectedRecordId }),
    });
    if (state.selectedRecordId) {
      await selectRecord(state.selectedRecordId);
    }
    await refreshWatchdogStatus();
  });

  els.btnReset.addEventListener("click", async () => {
    els.btnReset.disabled = true;
    try {
      await api("/demo/reset", { method: "POST" });
      const tree = await api("/log/tree");
      state.entries = tree.entries;
      state.levels = tree.levels;
      els.treeSize.textContent = String(tree.tree_size);
      els.rootHashShort.textContent = `${tree.root_hash.slice(0, 16)}...`;
      const navBadge = document.getElementById("nav-record-badge");
      if (navBadge) navBadge.textContent = String(tree.tree_size);
      const stillExists = tree.entries.some((e) => e.record_id === state.selectedRecordId);
      if (!stillExists && tree.entries.length) {
        state.selectedRecordId = tree.entries[0].record_id;
      }
      renderRecordList();
      if (state.selectedRecordId) {
        await selectRecord(state.selectedRecordId);
      }
      await refreshWatchdogStatus();
    } finally {
      els.btnReset.disabled = false;
    }
  });

  loadInitial().catch((err) => {
    els.verdictSummary.textContent = `Error loading Bharat Trust Log: ${err.message}`;
  });

  // Issue #16: Live Attack Arena handlers
  const arenaSingle = document.getElementById("arena-single-result");
  const arenaScorecard = document.getElementById("arena-scorecard");

  document.querySelectorAll(".arena-attack-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const kind = btn.dataset.attack;
      btn.disabled = true;
      try {
        const res = await api(`/arena/attack/${encodeURIComponent(kind)}`, { method: "POST" });
        arenaSingle.hidden = false;
        arenaSingle.className = `arena-result ${res.caught ? "arena-caught" : "arena-missed"}`;
        arenaSingle.innerHTML = `
          <strong>${res.caught ? "CAUGHT" : "MISSED"} · ${res.attack.toUpperCase()}</strong>
          <span>Alarm: <code>${res.alarm_type}</code></span>
          <p>${res.detail}</p>
        `;
      } finally {
        btn.disabled = false;
      }
    });
  });

  const btnRunArena = document.getElementById("btn-run-arena");
  if (btnRunArena) {
    btnRunArena.addEventListener("click", async () => {
      btnRunArena.disabled = true;
      const origText = btnRunArena.textContent;
      btnRunArena.textContent = "Running 1,000 Attacks...";
      try {
        const res = await api("/arena/run?trials=1000&clean_trials=100", { method: "POST" });
        arenaScorecard.hidden = false;
        const rows = Object.entries(res.by_attack)
          .map(
            ([name, s]) =>
              `<tr><td><code>${name}</code></td><td>${s.trials}</td><td>${s.caught}</td><td>${s.missed}</td></tr>`
          )
          .join("");
        arenaScorecard.innerHTML = `
          <div class="arena-kpis">
            <div class="kpi-box"><span>Total Attacks</span><strong>${res.total_attacks}</strong></div>
            <div class="kpi-box kpi-good"><span>Caught</span><strong>${res.caught}</strong></div>
            <div class="kpi-box"><span>Missed</span><strong>${res.missed}</strong></div>
            <div class="kpi-box kpi-good"><span>False Alarms</span><strong>${res.false_alarms} / ${res.clean_trials}</strong></div>
            <div class="kpi-box"><span>Duration</span><strong>${res.elapsed_seconds ?? res.duration_seconds ?? res.duration_sec}s</strong></div>
          </div>
          <table class="arena-table">
            <thead><tr><th>Attack Vector</th><th>Trials</th><th>Caught</th><th>Missed</th></tr></thead>
            <tbody>${rows}</tbody>
          </table>
        `;
      } finally {
        btnRunArena.disabled = false;
        btnRunArena.textContent = origText;
      }
    });
  }

  // Issue #17: Live QR Code & Offline Verifier
  const btnGenQr = document.getElementById("btn-gen-qr");
  const btnDownloadReceipt = document.getElementById("btn-download-receipt");
  const btnVerifyOffline = document.getElementById("btn-verify-offline");
  const qrImg = document.getElementById("qr-img");
  const qrPlaceholder = document.getElementById("qr-placeholder");
  const receiptTextarea = document.getElementById("receipt-json");
  const offlineBadge = document.getElementById("offline-verdict-badge");
  const offlineDetail = document.getElementById("offline-verdict-detail");

  let currentQrObjectUrl = null;

  async function generateQrForSelected() {
    if (!qrImg || !receiptTextarea) return;
    try {
      const matching = state.entries.filter((e) => e.record_id === state.selectedRecordId);
      const entry = matching[matching.length - 1] || state.entries[0];
      if (!entry) return;

      let receipt;
      try {
        receipt = await api(`/log/proof/${entry.seq}`);
      } catch {
        // Fallback if Vercel serverless routed to a fresh seeded instance
        receipt = await api("/log/proof/0");
      }

      receiptTextarea.value = JSON.stringify(receipt, null, 2);

      const qrResp = await fetch("/log/qr/render", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(receipt),
      });
      if (!qrResp.ok) throw new Error(`QR HTTP ${qrResp.status}`);
      const blob = await qrResp.blob();
      if (currentQrObjectUrl) URL.revokeObjectURL(currentQrObjectUrl);
      currentQrObjectUrl = URL.createObjectURL(blob);
      qrImg.src = currentQrObjectUrl;
      qrImg.hidden = false;
      if (qrPlaceholder) qrPlaceholder.hidden = true;
      if (offlineBadge) offlineBadge.hidden = true;
      if (offlineDetail) {
        offlineDetail.textContent = `Loaded receipt for ${receipt.leaf.record_id} (seq ${receipt.leaf.seq}).`;
      }
    } catch (err) {
      if (offlineDetail) {
        offlineDetail.textContent = `Could not generate QR: ${err.message}`;
      }
    }
  }

  if (btnGenQr) {
    btnGenQr.addEventListener("click", generateQrForSelected);
  }

  if (btnDownloadReceipt) {
    btnDownloadReceipt.addEventListener("click", () => {
      if (!receiptTextarea.value.trim()) return;
      const blob = new Blob([receiptTextarea.value], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `${state.selectedRecordId || "receipt"}.json`;
      a.click();
      URL.revokeObjectURL(url);
    });
  }

  if (btnVerifyOffline) {
    btnVerifyOffline.addEventListener("click", async () => {
      try {
        const parsed = JSON.parse(receiptTextarea.value);
        const res = await api("/verify/offline", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(parsed),
        });
        offlineBadge.hidden = false;
        offlineBadge.textContent = res.verdict;
        offlineBadge.className = `verdict-badge ${res.verdict === "INTACT" ? "verdict-intact" : "verdict-changed"}`;
        offlineDetail.textContent =
          res.verdict === "INTACT"
            ? "Offline check passed: Ed25519 checkpoint signature and Merkle inclusion proof are valid."
            : `Offline check failed: ${(res.reasons || []).join("; ")}`;
      } catch (err) {
        offlineBadge.hidden = false;
        offlineBadge.textContent = "CHANGED";
        offlineBadge.className = "verdict-badge verdict-changed";
        offlineDetail.textContent = `Invalid JSON or verification error: ${err.message}`;
      }
    });
  }

  // Issue #18: Live 1,00,000-Record Benchmark
  const btnRunBench = document.getElementById("btn-run-bench");
  const benchContainer = document.getElementById("bench-container");
  if (btnRunBench && benchContainer) {
    btnRunBench.addEventListener("click", async () => {
      btnRunBench.disabled = true;
      const origText = btnRunBench.textContent;
      btnRunBench.textContent = "Benchmarking 1,00,000 records...";
      try {
        const res = await api("/bench/run?records=100000", { method: "POST" });
        benchContainer.hidden = false;
        benchContainer.innerHTML = `
          <div class="arena-kpis">
            <div class="kpi-box"><span>Total Records</span><strong>${res.n_records.toLocaleString()}</strong></div>
            <div class="kpi-box"><span>Tree Build</span><strong>${res.tree_build_seconds}s</strong></div>
            <div class="kpi-box"><span>Proof Size</span><strong>${res.proof_hash_count} hashes</strong></div>
            <div class="kpi-box kpi-good"><span>Avg Verify</span><strong>${res.verify_ms} ms</strong></div>
            <div class="kpi-box kpi-good"><span>Target &lt; 2,000ms</span><strong>${res.target_under_2s ? "PASS" : "FAIL"}</strong></div>
          </div>
          <p class="verdict-summary">Signed Root: <code>${res.root_hash}</code> · All sampled proofs verified: <strong>${res.all_verified}</strong></p>
        `;
      } finally {
        btnRunBench.disabled = false;
        btnRunBench.textContent = origText;
      }
    });
  }

  // Issue #20: Live Issue New Record Modal & Printable Receipt
  const issueModal = document.getElementById("issue-modal");
  const btnOpenIssue = document.getElementById("btn-open-issue");
  const btnCloseModal = document.getElementById("btn-close-modal");
  const issueForm = document.getElementById("issue-form");
  const btnPrintReceipt = document.getElementById("btn-print-receipt");

  if (btnOpenIssue && issueModal) {
    btnOpenIssue.addEventListener("click", () => {
      issueModal.hidden = false;
    });
  }
  if (btnCloseModal && issueModal) {
    btnCloseModal.addEventListener("click", () => {
      issueModal.hidden = true;
    });
  }
  if (issueForm && issueModal) {
    issueForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const department = document.getElementById("issue-dept").value;
      const owner = document.getElementById("issue-owner").value.trim();
      const subject = document.getElementById("issue-subject").value.trim();
      const notes = document.getElementById("issue-notes").value.trim();
      const res = await api("/dept/records", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          department,
          payload: { owner, subject, notes: notes || "Issued via live portal" },
        }),
      });
      issueModal.hidden = true;
      issueForm.reset();
      const tree = await api("/log/tree");
      state.entries = tree.entries;
      state.levels = tree.levels;
      els.treeSize.textContent = String(tree.tree_size);
      els.rootHashShort.textContent = `${tree.root_hash.slice(0, 16)}...`;
      state.selectedRecordId = res.record.record_id;
      renderRecordList();
      await selectRecord(res.record.record_id);
      await refreshWatchdogStatus();
    });
  }

  if (btnPrintReceipt) {
    btnPrintReceipt.addEventListener("click", () => {
      const meta = document.getElementById("print-receipt-meta");
      const cap = document.getElementById("qr-caption");
      const recId = state.selectedRecordId || "RECORD";
      if (meta) meta.textContent = `Record ID: ${recId} · Signed Root: ${els.rootHashShort.textContent}`;
      if (cap) cap.textContent = `${recId} · Verify offline without server`;
      window.print();
    });
  }
})();
