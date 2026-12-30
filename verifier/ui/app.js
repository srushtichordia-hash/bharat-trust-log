(() => {
  const I18N = {
    en: {
      title: "Bharat Trust Log",
      subtitle: "TAMPER-EVIDENT PUBLIC RECORD VERIFICATION",
      heroHeadline: "Trust Every Government Record",
      heroDesc:
        "Every government record receives a salted SHA-256 fingerprint in an add-only Merkle log. Secret edits turn the proof red; lawful updates link cleanly.",
      searchPlaceholder: "Enter Record ID (e.g. LAND-PUNE-0001) or holder name...",
      searchBtn: "Verify Record",
      trySample: "Quick Check:",
      modeCitizen: "Citizen Portal",
      modeAuditor: "Auditor Console",
      menuBtn: "Menu",
      navChecker: "Home / Verify",
      navGrievances: "Grievances & History",
      navQr: "Offline QR",
      navLimits: "About & Limits",
      navArena: "Attack Arena",
      navBench: "100k Bench",
      issueCta: "+ ISSUE",
      watchdogLabel: "LIVE WATCHDOG",
      watchdogAllIntact: (n) => `ALL ${n} INTACT`,
      watchdogDetailOk: "Dept DB matches signed log",
      watchdogAlarmTitle: (n) => `${n} TAMPER ALARM`,
      watchdogCount: (c, a) => `${c} checked · ${a} alerts`,
      treeSize: "MERKLE TREE",
      treeSub: "RFC 6962 Leaves",
      signedRoot: "ED25519 ROOT",
      rootSub: "Zero-PII Checkpoint",
      tamperBtn: "Simulate Tamper",
      resetBtn: "Demo Reset",
      checkerTitle: "VERIFY RECORD",
      checkerMeta: (n) => `${n} DEPARTMENTS · ZERO PII PUBLIC LOG`,
      expandDeptsBtn: "+ Onboard Extra Depts",
      expandedDeptsBtn: "Extra Depts Onboarded",
      deptRecords: "Department Records",
      tabAll: "All",
      tabLand: "Land",
      tabRti: "RTI",
      tabCerts: "Certs",
      legalV2Btn: "Issue Legal Correction (v2)",
      intact: "INTACT",
      changed: "CHANGED",
      citizenIntactHeadline: "Verified — Record Intact",
      citizenChangedHeadline: "Warning — Modification Detected",
      intactSummary:
        "Cryptographic proof verified: Department DB record matches the signed Public Log Merkle root.",
      changedSummaryPrefix: "TAMPER DETECTED: ",
      outdatedTitle: "Version Notice",
      origFpLabel: "Original Record Fingerprint",
      currFpLabel: "Current Record Fingerprint",
      modDetLabel: "Modification Detected",
      authProofLabel: "Proof of Record Authenticity",
      modNone: "None — Record Unchanged",
      modYes: "Yes — Unauthorized Edit Detected",
      authValid: (sz) => `Valid Ed25519 Checkpoint (#${sz})`,
      authFailed: "Cryptographic Proof Failed",
      docSummaryTitle: "Document Summary",
      citizenViewTag: "Citizen View",
      issuingAuthTitle: "Issuing Authority & Nodal Contact",
      slaTag: (days) => `${days}-Day SLA`,
      actionEyebrow: "ACTION REQUIRED",
      actionTitle: "What To Do Next — Raise Tamper Complaint",
      actionDesc:
        "Cryptographic proof shows this record was altered outside the legal versioning process. Report this immediately to the designated Nodal Officer.",
      raiseComplaintBtn: "Raise Tamper Complaint",
      gotoGrievancesBtn: "View in Grievance Tracker",
      ticketCreatedText: (id) => `Complaint ${id} submitted to Nodal Officer.`,
      versionTimelineTitle: "Version Timeline",
      inspectorHint: "Need raw hashes, zero-PII JSON, or Merkle tree proof?",
      showInspector: "Show Technical Inspector",
      hideInspector: "Hide Technical Inspector",
      techInspectorTitle: "Technical Inspector & Zero-PII Glass Wall",
      auditorTag: "AUDITOR VIEW",
      payloadTitle: "Department DB (Private Record)",
      storedLocally: "Stored Locally",
      rawPayloadSum: "Raw JSON Payload",
      publicLogTitle: "Public Log Entry (Zero PII)",
      hashesOnly: "Hashes Only",
      rawLeafSum: "Raw Public Leaf JSON",
      expRec: "Expected Record Hash (Public Log)",
      actRec: "Actual Record Hash (Dept DB)",
      expLeaf: "Expected Leaf Hash",
      actLeaf: "Actual Leaf Hash",
      treeTitle: "Interactive Merkle Tree",
      treeHint:
        "Click any leaf node to verify. Tampered records turn the path red all the way to the root.",
      legIntact: "Verified Path",
      legChanged: "Tampered Path",
      legSibling: "Sibling Proof",
      keysEyebrow: "ED25519 CHECKPOINT AUTHORITY",
      keysTitle: "Signing Key Status & Rotation",
      keysDesc:
        "Active key signs new Merkle checkpoints. Rotated keys remain archived so older citizen receipts stay verifiable.",
      rotateKeyBtn: "Rotate Signing Key",
      activeKeyLabel: "Active Key ID",
      activeFpLabel: "Public Key Fingerprint",
      grievancesTitle: "GRIEVANCES & HISTORY",
      grievancesMeta: "CITIZEN TAMPER COMPLAINTS & SESSION CHECKS",
      refreshTicketsBtn: "Refresh Tickets",
      liveTicketsTitle: "Live Grievance Tickets",
      sessionHistoryTitle: "Verification Checks This Session",
      noTickets: "No grievance tickets filed yet. Simulate tampering on any record and click 'Raise Tamper Complaint'.",
      noHistory: "Verify any record in Home / Verify to build your session history.",
      stepSubmitted: "Submitted",
      stepAudit: "Under Audit",
      stepLegalV2: "Legal v2 Issued",
      stepResolved: "Resolved",
      btnMarkAudit: "Mark Under Audit",
      btnResolveV2: "Resolve via Legal v2",
      btnMarkResolved: "Mark Resolved",
      qrTitle: "OFFLINE QR RECEIPT",
      genQrBtn: "Generate QR",
      printBtn: "Print / PDF",
      downloadBtn: "Download JSON",
      freshnessTitle: "Snapshot Freshness Notice:",
      freshnessDefault: "Generate a receipt to view the signed checkpoint timestamp and tree size.",
      freshnessText: (sz, ts) =>
        `Valid at Checkpoint #${sz} (${ts}) — connect online to verify latest updates or revocations.`,
      qrPlaceholder: 'Click "Generate QR" to render the offline QR code.',
      receiptJsonLabel: "Signed Receipt JSON (Editable for Tamper Test)",
      verifyOfflineBtn: "Verify Offline",
      qrTamperTestBtn: "1-Char Tamper Test",
      offlinePass:
        "Offline check passed: Ed25519 checkpoint signature and Merkle inclusion proof are valid.",
      offlineFailPrefix: "Offline check failed: ",
      aboutTitle: "ABOUT & HONEST LIMITS",
      aboutMeta: "TRANSPARENCY · CRYPTOGRAPHIC GUARANTEES & BOUNDARIES",
      faqTitle: "Citizen Frequently Asked Questions",
      faqItems: [
        {
          q: "Does the public log expose my personal details?",
          a: "No. Your name, plot, and remarks stay inside the Department DB. Only salted SHA-256 hashes are written to the Public Log.",
        },
        {
          q: "What happens if an insider edits my record secretly?",
          a: "The recomputed SHA-256 hash no longer matches the signed Merkle root, turning the verdict red and flagging the live Watchdog.",
        },
        {
          q: "How are lawful corrections handled?",
          a: "Authorized updates append a new linked version (v1 -> v2 -> revoked) to the log without altering historical entries.",
        },
        {
          q: "What does an offline QR code prove?",
          a: "It proves your record was included in a signed checkpoint at a specific tree size and timestamp; connect online for newer revocations.",
        },
      ],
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
      arenaTitle: "SECURITY ATTACK ARENA",
      arenaMeta: "6 ADVERSARIAL VECTORS · 1,000-TRIAL STRESS HARNESS",
      runArenaBtn: "RUN 1,000",
      runningArenaBtn: "Running 1,000 Attacks...",
      launchTestBtn: "Launch Test",
      beforeLbl: "Before",
      afterLbl: "After",
      attacks: {
        edit: {
          title: "Silent DB Edit",
          desc: "An insider quietly changes a citizen's name or plot area in SQLite without updating the public log.",
          caught: "Caught by Salted Record Hash",
        },
        delete: {
          title: "Record Deletion",
          desc: "An attacker erases an inconvenient RTI reply from the department database to hide it from citizens.",
          caught: "Caught by Log vs DB Diff",
        },
        backdate: {
          title: "Timestamp Backdate",
          desc: "An official alters a certificate's issuance date in the DB to make it look older than it actually is.",
          caught: "Caught by Leaf Timestamp Hash",
        },
        rebuild_tree: {
          title: "Rebuild Entire Tree",
          desc: "A rogue log server rewrites an earlier record and recomputes a brand-new Merkle tree from scratch.",
          caught: "Caught by Consistency Proof",
        },
        split_view: {
          title: "Split-View Equivocation",
          desc: "A dishonest server signs two different Merkle roots for the same tree size to show conflicting histories.",
          caught: "Caught by Witness Gossip",
        },
        forge_signature: {
          title: "Forged Checkpoint Key",
          desc: "An attacker signs a fake Merkle root using an unauthorized Ed25519 private key.",
          caught: "Caught by Ed25519 VerifyKey",
        },
      },
      benchTitle: "100K SCALE BENCHMARK",
      benchMeta: "SUB-MILLISECOND VERIFICATION · O(LOG N) PROOF SIZE",
      runBenchBtn: "RUN 100K",
      runningBenchBtn: "Benchmarking 1,00,000 records...",
      benchC1Eyebrow: "01 · Compact Proof",
      benchC1Title: "~17 Hashes Total",
      benchC1Desc:
        "Verifying 1 record out of 1,00,000 requires only log₂(N) ≈ 17 sibling hashes—small enough for a QR code.",
      benchC2Eyebrow: "02 · Batch Signing",
      benchC2Title: "1 Ed25519 Checkpoint",
      benchC2Desc:
        "Instead of 1,00,000 slow signatures, only the single top Merkle root is signed per batch.",
      benchC3Eyebrow: "03 · Sub-Millisecond",
      benchC3Title: "< 2,000ms SLA",
      benchC3Desc:
        "Citizen devices verify inclusion + signature in ~0.3ms without downloading the database.",
      footerKicker: "PUBLIC AUDIT DISPATCH",
      footerHeading: "TAMPER-EVIDENT CIVIC INFRASTRUCTURE",
      footerModules: "MODULES",
      footerGuarantees: "GUARANTEES",
      footerTagline: "TAMPER-EVIDENT & PROVABLE · NEVER CLAIMS TAMPER-PROOF",
      issueEyebrow: "Live Anchoring",
      issueModalTitle: "Issue New Government Record",
      closeBtn: "Close",
      issueDeptLbl: "Department",
      issueOwnerLbl: "Holder / Citizen Name",
      issueSubjectLbl: "Reference / Plot / Subject",
      issueNotesLbl: "Details / Remarks",
      issueSubmitBtn: "Issue & Anchor to Merkle Log",
      grvEyebrow: "Citizen Redressal",
      grvModalTitle: "Raise Tamper Complaint",
      grvRecLbl: "Record ID",
      grvNodalLbl: "Nodal Officer",
      grvEvidenceLbl: "Cryptographic Evidence",
      grvNameLbl: "Your Full Name",
      grvContactLbl: "Phone or Email",
      grvTypeLbl: "Issue Type",
      grvDescLbl: "Complaint Details",
      grvSubmitBtn: "Submit Tamper Complaint",
      officerLbl: "Nodal Officer",
      roleLbl: "Designation",
      helplineLbl: "Helpline",
      emailLbl: "Escalation Email",
      slaDaysLbl: "Resolution SLA",
    },
    hi: {
      title: "भारत ट्रस्ट लॉग",
      subtitle: "छेड़छाड़-रोधी सार्वजनिक अभिलेख सत्यापन",
      heroHeadline: "हर सरकारी अभिलेख पर पूरा भरोसा करें",
      heroDesc:
        "प्रत्येक सरकारी अभिलेख को ऐड-ओनली मर्कल लॉग में सॉल्टेड SHA-256 फिंगरप्रिंट मिलता है। गुप्त बदलाव प्रमाण को लाल कर देते हैं; वैध सुधार साफ जुड़ते हैं।",
      searchPlaceholder: "रिकॉर्ड आईडी (जैसे LAND-PUNE-0001) या धारक का नाम दर्ज करें...",
      searchBtn: "अभिलेख सत्यापित करें",
      trySample: "त्वरित जांच:",
      modeCitizen: "नागरिक पोर्टल",
      modeAuditor: "ऑडिटर कंसोल",
      menuBtn: "मेनू",
      navChecker: "होम / सत्यापन",
      navGrievances: "शिकायत और इतिहास",
      navQr: "ऑफ़लाइन QR",
      navLimits: "जानकारी और सीमाएं",
      navArena: "अटैक एरीना",
      navBench: "100k बेंचमार्क",
      issueCta: "+ जारी करें",
      watchdogLabel: "लाइव वॉचडॉग",
      watchdogAllIntact: (n) => `सभी ${n} सुरक्षित`,
      watchdogDetailOk: "विभागीय DB हस्ताक्षरित लॉग से मेल खाता है",
      watchdogAlarmTitle: (n) => `${n} छेड़छाड़ अलार्म`,
      watchdogCount: (c, a) => `${c} जांचे गए · ${a} अलर्ट`,
      treeSize: "मर्कल ट्री",
      treeSub: "RFC 6962 लीफ",
      signedRoot: "ED25519 रूट",
      rootSub: "शून्य-PII चेकपॉइंट",
      tamperBtn: "छेड़छाड़ का अनुकरण करें",
      resetBtn: "डेमो रीसेट",
      checkerTitle: "अभिलेख सत्यापन",
      checkerMeta: (n) => `${n} विभाग · शून्य PII पब्लिक लॉग`,
      expandDeptsBtn: "+ अतिरिक्त विभाग जोड़ें",
      expandedDeptsBtn: "अतिरिक्त विभाग जोड़े गए",
      deptRecords: "विभागीय अभिलेख",
      tabAll: "सभी",
      tabLand: "भूमि",
      tabRti: "आरटीआई",
      tabCerts: "प्रमाणपत्र",
      legalV2Btn: "कानूनी सुधार जारी करें (v2)",
      intact: "अखंडित",
      changed: "बदला हुआ",
      citizenIntactHeadline: "सत्यापित — अभिलेख सुरक्षित है",
      citizenChangedHeadline: "चेतावनी — अनधिकृत बदलाव पकड़ा गया",
      intactSummary:
        "क्रिप्टोग्राफ़िक प्रमाण सत्यापित: विभागीय डेटाबेस अभिलेख हस्ताक्षरित पब्लिक लॉग मर्कल रूट से मेल खाता है।",
      changedSummaryPrefix: "छेड़छाड़ पकड़ी गई: ",
      outdatedTitle: "संस्करण सूचना",
      origFpLabel: "मूल अभिलेख फिंगरप्रिंट",
      currFpLabel: "वर्तमान अभिलेख फिंगरप्रिंट",
      modDetLabel: "क्या बदलाव पाया गया?",
      authProofLabel: "अभिलेख प्रामाणिकता प्रमाण",
      modNone: "नहीं — अभिलेख अपरिवर्तित है",
      modYes: "हाँ — अनधिकृत बदलाव पाया गया",
      authValid: (sz) => `वैध Ed25519 चेकपॉइंट (#${sz})`,
      authFailed: "क्रिप्टोग्राफ़िक प्रमाण विफल",
      docSummaryTitle: "दस्तावेज़ सारांश",
      citizenViewTag: "नागरिक दृश्य",
      issuingAuthTitle: "जारीकर्ता प्राधिकरण और नोडल संपर्क",
      slaTag: (days) => `${days}-दिन SLA`,
      actionEyebrow: "त्वरित कार्रवाई आवश्यक",
      actionTitle: "आगे क्या करें — छेड़छाड़ शिकायत दर्ज करें",
      actionDesc:
        "क्रिप्टोग्राफ़िक प्रमाण दर्शाता है कि यह अभिलेख कानूनी प्रक्रिया के बाहर बदला गया है। तुरंत नामित नोडल अधिकारी को शिकायत भेजें।",
      raiseComplaintBtn: "छेड़छाड़ शिकायत दर्ज करें",
      gotoGrievancesBtn: "शिकायत ट्रैकर देखें",
      ticketCreatedText: (id) => `शिकायत ${id} नोडल अधिकारी को भेजी गई।`,
      versionTimelineTitle: "संस्करण समयरेखा",
      inspectorHint: "क्या आपको रॉ हैश, शून्य-PII JSON या मर्कल ट्री प्रमाण देखना है?",
      showInspector: "तकनीकी इंस्पेक्टर दिखाएं",
      hideInspector: "तकनीकी इंस्पेक्टर छुपाएं",
      techInspectorTitle: "तकनीकी इंस्पेक्टर और शून्य-PII ग्लास वॉल",
      auditorTag: "ऑडिटर दृश्य",
      payloadTitle: "विभागीय DB (निजी अभिलेख)",
      storedLocally: "स्थानीय संग्रह",
      rawPayloadSum: "रॉ JSON विवरण",
      publicLogTitle: "पब्लिक लॉग प्रविष्टि (शून्य PII)",
      hashesOnly: "केवल हैश",
      rawLeafSum: "रॉ पब्लिक लीफ JSON",
      expRec: "अपेक्षित अभिलेख हैश (पब्लिक लॉग)",
      actRec: "वास्तविक अभिलेख हैश (विभागीय DB)",
      expLeaf: "अपेक्षित लीफ हैश",
      actLeaf: "वास्तविक लीफ हैश",
      treeTitle: "इंटरैक्टिव मर्कल ट्री",
      treeHint:
        "सत्यापित करने के लिए किसी भी लीफ नोड पर क्लिक करें। छेड़छाड़ होने पर रूट तक पूरा पथ लाल हो जाता है।",
      legIntact: "सत्यापित पथ",
      legChanged: "छेड़छाड़ पथ",
      legSibling: "सिबलिंग प्रमाण",
      keysEyebrow: "ED25519 चेकपॉइंट प्राधिकरण",
      keysTitle: "हस्ताक्षर कुंजी स्थिति और रोटेशन",
      keysDesc:
        "सक्रिय कुंजी नए मर्कल चेकपॉइंट पर हस्ताक्षर करती है। पुरानी कुंजियाँ सुरक्षित रहती हैं ताकि पुरानी रसीदें सत्यापित हो सकें।",
      rotateKeyBtn: "हस्ताक्षर कुंजी रोटेट करें",
      activeKeyLabel: "सक्रिय कुंजी ID",
      activeFpLabel: "पब्लिक कुंजी फिंगरप्रिंट",
      grievancesTitle: "शिकायत और जांच इतिहास",
      grievancesMeta: "नागरिक छेड़छाड़ शिकायतें और सत्र जांच",
      refreshTicketsBtn: "टिकट रीफ्रेश करें",
      liveTicketsTitle: "लाइव शिकायत टिकट",
      sessionHistoryTitle: "इस सत्र में की गई जांच",
      noTickets: "अभी कोई शिकायत दर्ज नहीं है। किसी अभिलेख पर छेड़छाड़ अनुकरण करें और 'छेड़छाड़ शिकायत दर्ज करें' चुनें।",
      noHistory: "सत्र इतिहास बनाने के लिए होम / सत्यापन में किसी भी अभिलेख की जांच करें।",
      stepSubmitted: "दर्ज",
      stepAudit: "ऑडिट में",
      stepLegalV2: "कानूनी v2 जारी",
      stepResolved: "निपटारा हुआ",
      btnMarkAudit: "ऑडिट में भेजें",
      btnResolveV2: "कानूनी v2 से हल करें",
      btnMarkResolved: "समाधान चिह्नित करें",
      qrTitle: "ऑफ़लाइन QR रसीद",
      genQrBtn: "QR बनाएं",
      printBtn: "प्रिंट / PDF",
      downloadBtn: "JSON डाउनलोड",
      freshnessTitle: "स्नैपशॉट ताज़गी सूचना:",
      freshnessDefault: "हस्ताक्षरित चेकपॉइंट समय और ट्री आकार देखने के लिए रसीद बनाएं।",
      freshnessText: (sz, ts) =>
        `चेकपॉइंट #${sz} (${ts}) पर वैध — नवीनतम अपडेट या निरस्तीकरण जांचने के लिए ऑनलाइन जुड़ें।`,
      qrPlaceholder: 'ऑफ़लाइन QR कोड देखने के लिए "QR बनाएं" पर क्लिक करें।',
      receiptJsonLabel: "हस्ताक्षरित रसीद JSON (छेड़छाड़ परीक्षण के लिए संपादन योग्य)",
      verifyOfflineBtn: "ऑफ़लाइन सत्यापित करें",
      qrTamperTestBtn: "1-अक्षर छेड़छाड़ परीक्षण",
      offlinePass: "ऑफ़लाइन जांच सफल: Ed25519 हस्ताक्षर और मर्कल प्रमाण वैध हैं।",
      offlineFailPrefix: "ऑफ़लाइन जांच विफल: ",
      aboutTitle: "जानकारी और ईमानदार सीमाएं",
      aboutMeta: "पारदर्शिता · क्रिप्टोग्राफ़िक गारंटी और सीमाएं",
      faqTitle: "नागरिक सामान्य प्रश्न (FAQ)",
      faqItems: [
        {
          q: "क्या पब्लिक लॉग में मेरी व्यक्तिगत जानकारी दिखती है?",
          a: "नहीं। आपका नाम और विवरण विभागीय DB में ही रहते हैं। पब्लिक लॉग में केवल सॉल्टेड SHA-256 हैश जाते हैं।",
        },
        {
          q: "यदि कोई अंदरूनी व्यक्ति चुपचाप अभिलेख बदल दे तो क्या होगा?",
          a: "नया SHA-256 हैश हस्ताक्षरित मर्कल रूट से मेल नहीं खाएगा, जिससे परिणाम लाल हो जाएगा और वॉचडॉग अलार्म बजेगा।",
        },
        {
          q: "कानूनी सुधार कैसे किए जाते हैं?",
          a: "अधिकृत सुधार पुराने इतिहास को बदले बिना एक नया लिंक किया गया संस्करण (v1 -> v2 -> निरस्त) जोड़ते हैं।",
        },
        {
          q: "ऑफ़लाइन QR कोड क्या सिद्ध करता है?",
          a: "यह सिद्ध करता है कि आपका अभिलेख उस समय के हस्ताक्षरित चेकपॉइंट में शामिल था; नए अपडेट के लिए ऑनलाइन जांचें।",
        },
      ],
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
      arenaTitle: "सुरक्षा अटैक एरीना",
      arenaMeta: "6 हमले के तरीके · 1,000-परीक्षण स्ट्रेस हार्नेस",
      runArenaBtn: "1,000 चलाएं",
      runningArenaBtn: "1,000 हमले चल रहे हैं...",
      launchTestBtn: "परीक्षण चलाएं",
      beforeLbl: "पहले",
      afterLbl: "बाद में",
      attacks: {
        edit: {
          title: "गुप्त डेटाबेस संपादन",
          desc: "कोई अंदरूनी व्यक्ति पब्लिक लॉग को अपडेट किए बिना SQLite में नागरिक का नाम बदल देता है।",
          caught: "सॉल्टेड रिकॉर्ड हैश द्वारा पकड़ा गया",
        },
        delete: {
          title: "अभिलेख विलोपन",
          desc: "हमलावर विभागीय डेटाबेस से एक RTI उत्तर मिटा देता है।",
          caught: "लॉग बनाम DB अंतर द्वारा पकड़ा गया",
        },
        backdate: {
          title: "समय-चिह्न बैकडेटिंग",
          desc: "अधिकारी प्रमाणपत्र की जारी तिथि को पुराना दिखाने के लिए बदल देता है।",
          caught: "लीफ टाइमस्टैम्प हैश द्वारा पकड़ा गया",
        },
        rebuild_tree: {
          title: "संपूर्ण ट्री पुनर्निर्माण",
          desc: "दुष्ट सर्वर पुराने अभिलेख को बदलकर नया मर्कल ट्री दोबारा बना देता है।",
          caught: "कंसिस्टेंसी प्रूफ द्वारा पकड़ा गया",
        },
        split_view: {
          title: "स्प्लिट-व्यू छल",
          desc: "धोखेबाज सर्वर एक ही आकार के लिए दो नागरिकों को अलग-अलग रूट देता है।",
          caught: "विटनेस गॉसिप द्वारा पकड़ा गया",
        },
        forge_signature: {
          title: "नकली चेकपॉइंट कुंजी",
          desc: "हमलावर अनधिकृत Ed25519 कुंजी से नकली मर्कल रूट पर हस्ताक्षर करता है।",
          caught: "Ed25519 VerifyKey द्वारा पकड़ा गया",
        },
      },
      benchTitle: "100K स्केल बेंचमार्क",
      benchMeta: "सब-मिलीसेकंड सत्यापन · O(LOG N) प्रमाण आकार",
      runBenchBtn: "100K चलाएं",
      runningBenchBtn: "1,00,000 अभिलेखों का बेंचमार्क...",
      benchC1Eyebrow: "01 · कॉम्पैक्ट प्रमाण",
      benchC1Title: "~17 कुल हैश",
      benchC1Desc:
        "1,00,000 में से 1 अभिलेख सत्यापित करने के लिए केवल log₂(N) ≈ 17 हैश चाहिए—QR कोड के लिए पर्याप्त छोटा।",
      benchC2Eyebrow: "02 · बैच हस्ताक्षर",
      benchC2Title: "1 Ed25519 चेकपॉइंट",
      benchC2Desc:
        "1,00,000 धीमे हस्ताक्षरों के बजाय प्रति बैच केवल शीर्ष मर्कल रूट पर हस्ताक्षर होता है।",
      benchC3Eyebrow: "03 · सब-मिलीसेकंड",
      benchC3Title: "< 2,000ms SLA",
      benchC3Desc:
        "नागरिक डिवाइस पूरा डेटाबेस डाउनलोड किए बिना ~0.3ms में प्रमाण सत्यापित करते हैं।",
      footerKicker: "सार्वजनिक ऑडिट डिस्पैच",
      footerHeading: "छेड़छाड़-रोधी नागरिक अवसंरचना",
      footerModules: "मॉड्यूल",
      footerGuarantees: "गारंटी",
      footerTagline: "छेड़छाड़-प्रमाणित और सिद्ध · कभी भी पूर्णतः अजेय होने का झूठा दावा नहीं",
      issueEyebrow: "लाइव एंकरिंग",
      issueModalTitle: "नया सरकारी अभिलेख जारी करें",
      closeBtn: "बंद करें",
      issueDeptLbl: "विभाग",
      issueOwnerLbl: "धारक / नागरिक का नाम",
      issueSubjectLbl: "संदर्भ / प्लॉट / विषय",
      issueNotesLbl: "विवरण / टिप्पणी",
      issueSubmitBtn: "जारी करें और मर्कल लॉग में जोड़ें",
      grvEyebrow: "नागरिक निवारण",
      grvModalTitle: "छेड़छाड़ शिकायत दर्ज करें",
      grvRecLbl: "अभिलेख ID",
      grvNodalLbl: "नोडल अधिकारी",
      grvEvidenceLbl: "क्रिप्टोग्राफ़िक साक्ष्य",
      grvNameLbl: "आपका पूरा नाम",
      grvContactLbl: "फ़ोन या ईमेल",
      grvTypeLbl: "शिकायत प्रकार",
      grvDescLbl: "शिकायत विवरण",
      grvSubmitBtn: "छेड़छाड़ शिकायत जमा करें",
      officerLbl: "नोडल अधिकारी",
      roleLbl: "पद",
      helplineLbl: "हेल्पलाइन",
      emailLbl: "ईमेल",
      slaDaysLbl: "निपटान समय (SLA)",
    },
    mr: {
      title: "भारत ट्रस्ट लॉग",
      subtitle: "छेडछाड-प्रतिरोधक सार्वजनिक अभिलेख पडताळणी",
      heroHeadline: "प्रत्येक सरकारी अभिलेखावर पूर्ण विश्वास ठेवा",
      heroDesc:
        "प्रत्येक सरकारी अभिलेखाला अ‍ॅड-ओन्ली मर्कल लॉगमध्ये सॉल्टेड SHA-256 फिंगरप्रिंट मिळतो. गुप्त बदल पुरावा लाल करतात; कायदेशीर सुधारणा स्पष्टपणे जोडल्या जातात.",
      searchPlaceholder: "अभिलेख आयडी (उदा. LAND-PUNE-0001) किंवा नाव प्रविष्ट करा...",
      searchBtn: "अभिलेख तपासा",
      trySample: "त्वरित तपासणी:",
      modeCitizen: "नागरिक पोर्टल",
      modeAuditor: "ऑडिटर कन्सोल",
      menuBtn: "मेनू",
      navChecker: "मुख्य / पडताळणी",
      navGrievances: "तक्रारी आणि इतिहास",
      navQr: "ऑफलाइन QR",
      navLimits: "माहिती आणि मर्यादा",
      navArena: "अटॅक अरेना",
      navBench: "100k बेंचमार्क",
      issueCta: "+ जारी करा",
      watchdogLabel: "लाइव्ह वॉचडॉग",
      watchdogAllIntact: (n) => `सर्व ${n} सुरक्षित`,
      watchdogDetailOk: "विभागीय DB स्वाक्षरीकृत लॉगशी जुळतो",
      watchdogAlarmTitle: (n) => `${n} छेडछाड अलार्म`,
      watchdogCount: (c, a) => `${c} तपासले · ${a} अलर्ट`,
      treeSize: "मर्कल ट्री",
      treeSub: "RFC 6962 लीफ",
      signedRoot: "ED25519 रूट",
      rootSub: "शून्य-PII चेकपॉइंट",
      tamperBtn: "छेडछाड अनुकरण करा",
      resetBtn: "डेमो रीसेट",
      checkerTitle: "अभिलेख पडताळणी",
      checkerMeta: (n) => `${n} विभाग · शून्य PII पब्लिक लॉग`,
      expandDeptsBtn: "+ अतिरिक्त विभाग जोडा",
      expandedDeptsBtn: "अतिरिक्त विभाग जोडले",
      deptRecords: "विभागीय अभिलेख",
      tabAll: "सर्व",
      tabLand: "भूमी",
      tabRti: "माहिती",
      tabCerts: "प्रमाणपत्र",
      legalV2Btn: "कायदेशीर सुधारणा जारी करा (v2)",
      intact: "अखंड",
      changed: "बदललेले",
      citizenIntactHeadline: "पडताळले — अभिलेख सुरक्षित आहे",
      citizenChangedHeadline: "इशारा — अनधिकृत बदल आढळला",
      intactSummary:
        "क्रिप्टोग्राफिक पुरावा पडताळला: विभागीय डेटाबेस अभिलेख स्वाक्षरीकृत पब्लिक लॉग मर्कल रूटशी जुळतो.",
      changedSummaryPrefix: "छेडछाड आढळली: ",
      outdatedTitle: "आवृत्ती सूचना",
      origFpLabel: "मूळ अभिलेख फिंगरप्रिंट",
      currFpLabel: "सध्याचा अभिलेख फिंगरप्रिंट",
      modDetLabel: "बदल आढळला का?",
      authProofLabel: "अभिलेख सत्यता पुरावा",
      modNone: "नाही — अभिलेख अबाधित आहे",
      modYes: "होय — अनधिकृत बदल आढळला",
      authValid: (sz) => `वैध Ed25519 चेकपॉइंट (#${sz})`,
      authFailed: "क्रिप्टोग्राफिक पुरावा अयशस्वी",
      docSummaryTitle: "दस्तऐवज सारांश",
      citizenViewTag: "नागरिक दृश्य",
      issuingAuthTitle: "जारी करणारे प्राधिकरण आणि नोडल संपर्क",
      slaTag: (days) => `${days}-दिवस SLA`,
      actionEyebrow: "त्वरित कार्यवाही आवश्यक",
      actionTitle: "पुढे काय करावे — छेडछाड तक्रार नोंदवा",
      actionDesc:
        "क्रिप्टोग्राफिक पुरावा दर्शवितो की हा अभिलेख कायदेशीर प्रक्रियेबाहेर बदलला गेला आहे. त्वरित नियुक्त नोडल अधिकाऱ्याकडे तक्रार करा.",
      raiseComplaintBtn: "छेडछाड तक्रार नोंदवा",
      gotoGrievancesBtn: "तक्रार ट्रॅकर पहा",
      ticketCreatedText: (id) => `तक्रार ${id} नोडल अधिकाऱ्याकडे पाठवली.`,
      versionTimelineTitle: "आवृत्ती टाइमलाइन",
      inspectorHint: "कच्चे हॅश, शून्य-PII JSON किंवा मर्कल ट्री पुरावा पहायचा आहे का?",
      showInspector: "तांत्रिक इंस्पेक्टर दाखवा",
      hideInspector: "तांत्रिक इंस्पेक्टर लपवा",
      techInspectorTitle: "तांत्रिक इंस्पेक्टर आणि शून्य-PII ग्लास वॉल",
      auditorTag: "ऑडिटर दृश्य",
      payloadTitle: "विभागीय DB (खाजगी अभिलेख)",
      storedLocally: "स्थानिक साठा",
      rawPayloadSum: "कच्चा JSON तपशील",
      publicLogTitle: "पब्लिक लॉग नोंद (शून्य PII)",
      hashesOnly: "फक्त हॅश",
      rawLeafSum: "कच्चा पब्लिक लीफ JSON",
      expRec: "अपेक्षित अभिलेख हॅश (पब्लिक लॉग)",
      actRec: "प्रत्यक्ष अभिलेख हॅश (विभागीय DB)",
      expLeaf: "अपेक्षित लीफ हॅश",
      actLeaf: "प्रत्यक्ष लीफ हॅश",
      treeTitle: "परस्परसंवादी मर्कल ट्री",
      treeHint:
        "पडताळणीसाठी कोणत्याही लीफ नोडवर क्लिक करा. छेडछाड झाल्यास रूटपर्यंतचा संपूर्ण मार्ग लाल होतो.",
      legIntact: "पडताळलेला मार्ग",
      legChanged: "छेडछाड मार्ग",
      legSibling: "सिबलिंग पुरावा",
      keysEyebrow: "ED25519 चेकपॉइंट प्राधिकरण",
      keysTitle: "स्वाक्षरी की स्थिती आणि रोटेशन",
      keysDesc:
        "सक्रिय की नवीन मर्कल चेकपॉइंटवर स्वाक्षरी करते. जुन्या पावत्या पडताळण्यासाठी जुन्या की जतन ठेवल्या जातात.",
      rotateKeyBtn: "स्वाक्षरी की रोटेट करा",
      activeKeyLabel: "सक्रिय की ID",
      activeFpLabel: "पब्लिक की फिंगरप्रिंट",
      grievancesTitle: "तक्रारी आणि तपासणी इतिहास",
      grievancesMeta: "नागरी छेडछाड तक्रारी आणि सत्र तपासण्या",
      refreshTicketsBtn: "तिकिटे रिफ्रेश करा",
      liveTicketsTitle: "लाइव्ह तक्रार तिकिटे",
      sessionHistoryTitle: "या सत्रातील तपासण्या",
      noTickets: "अद्याप कोणतीही तक्रार नाही. छेडछाड अनुकरण करून 'छेडछाड तक्रार नोंदवा' वर क्लिक करा.",
      noHistory: "सत्र इतिहास तयार करण्यासाठी मुख्य / पडताळणी मध्ये कोणताही अभिलेख तपासा.",
      stepSubmitted: "नोंदवली",
      stepAudit: "ऑडिटमध्ये",
      stepLegalV2: "कायदेशीर v2 जारी",
      stepResolved: "निकाली काढली",
      btnMarkAudit: "ऑडिटमध्ये पाठवा",
      btnResolveV2: "कायदेशीर v2 ने सोडवा",
      btnMarkResolved: "पूर्ण झाले चिन्हांकित करा",
      qrTitle: "ऑफलाइन QR पावती",
      genQrBtn: "QR तयार करा",
      printBtn: "प्रिंट / PDF",
      downloadBtn: "JSON डाउनलोड",
      freshnessTitle: "स्नॅपशॉट अद्ययावत सूचना:",
      freshnessDefault: "स्वाक्षरीकृत चेकपॉइंट वेळ आणि ट्री आकार पाहण्यासाठी पावती तयार करा.",
      freshnessText: (sz, ts) =>
        `चेकपॉइंट #${sz} (${ts}) वर वैध — नवीनतम बदल किंवा रद्दबातल स्थिती तपासण्यासाठी ऑनलाइन जोडा.`,
      qrPlaceholder: 'ऑफलाइन QR कोड पाहण्यासाठी "QR तयार करा" वर क्लिक करा.',
      receiptJsonLabel: "स्वाक्षरीकृत पावती JSON (छेडछाड चाचणीसाठी संपादनयोग्य)",
      verifyOfflineBtn: "ऑफलाइन पडताळणी करा",
      qrTamperTestBtn: "1-अक्षर छेडछाड चाचणी",
      offlinePass: "ऑफलाइन तपासणी यशस्वी: Ed25519 स्वाक्षरी आणि मर्कल पुरावा वैध आहे.",
      offlineFailPrefix: "ऑफलाइन तपासणी अयशस्वी: ",
      aboutTitle: "माहिती आणि प्रामाणिक मर्यादा",
      aboutMeta: "पारदर्शकता · क्रिप्टोग्राफिक हमी आणि मर्यादा",
      faqTitle: "नागरिक नेहमी विचारले जाणारे प्रश्न (FAQ)",
      faqItems: [
        {
          q: "पब्लिक लॉगमध्ये माझी वैयक्तिक माहिती दिसते का?",
          a: "नाही. तुमचे नाव आणि तपशील विभागीय DB मध्येच राहतात. पब्लिक लॉगमध्ये फक्त सॉल्टेड SHA-256 हॅश जातात.",
        },
        {
          q: "एखाद्याने गुपचूप अभिलेख बदलला तर काय होते?",
          a: "नवीन SHA-256 हॅश स्वाक्षरीकृत मर्कल रूटशी जुळत नाही, परिणाम लाल होतो आणि वॉचडॉग अलार्म वाजतो.",
        },
        {
          q: "कायदेशीर दुरुस्त्या कशा हाताळल्या जातात?",
          a: "अधिकृत सुधारणा जुना इतिहास न बदलता नवीन लिंक केलेली आवृत्ती (v1 -> v2 -> रद्द) जोडतात.",
        },
        {
          q: "ऑफलाइन QR कोड काय सिद्ध करतो?",
          a: "तुमचा अभिलेख त्या वेळच्या स्वाक्षरीकृत चेकपॉइंटमध्ये होता हे सिद्ध होते; नवीन बदलांसाठी ऑनलाइन तपासा.",
        },
      ],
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
      arenaTitle: "सुरक्षा अटॅक अरेना",
      arenaMeta: "6 हल्ल्याचे प्रकार · 1,000-चाचण्या स्ट्रेस हार्नेस",
      runArenaBtn: "1,000 चालवा",
      runningArenaBtn: "1,000 हल्ले सुरू आहेत...",
      launchTestBtn: "चाचणी चालवा",
      beforeLbl: "आधी",
      afterLbl: "नंतर",
      attacks: {
        edit: {
          title: "गुप्त डेटाबेस संपादन",
          desc: "अंतर्गत व्यक्ती पब्लिक लॉग न बदलता SQLite मध्ये नागरिकाचे नाव बदलतो.",
          caught: "सॉल्टेड रेकॉर्ड हॅशने पकडले",
        },
        delete: {
          title: "अभिलेख डिलीट करणे",
          desc: "हल्लेखोर विभागीय डेटाबेसमधून RTI उत्तर हटवतो.",
          caught: "लॉग विरुद्ध DB फरकाने पकडले",
        },
        backdate: {
          title: "दिनांक बॅकडेटिंग",
          desc: "अधिकारी प्रमाणपत्राची तारीख जुनी दाखवण्यासाठी बदलतो.",
          caught: "लीफ टाइमस्टॅम्प हॅशने पकडले",
        },
        rebuild_tree: {
          title: "संपूर्ण ट्री पुनर्बांधणी",
          desc: "दोषी सर्व्हर जुना अभिलेख बदलून नवीन मर्कल ट्री तयार करतो.",
          caught: "कन्सिस्टन्सी प्रूफने पकडले",
        },
        split_view: {
          title: "स्प्लिट-व्ह्यू फसवणूक",
          desc: "फसवणूक करणारा सर्व्हर एकाच आकारासाठी दोन नागरिकांना वेगवेगळे रूट देतो.",
          caught: "विटनेस गॉसिपने पकडले",
        },
        forge_signature: {
          title: "बनावट चेकपॉइंट की",
          desc: "हल्लेखोर अनधिकृत Ed25519 की वापरून बनावट रूटवर स्वाक्षरी करतो.",
          caught: "Ed25519 VerifyKey ने पकडले",
        },
      },
      benchTitle: "100K स्केल बेंचमार्क",
      benchMeta: "सब-मिलीसेकंद पडताळणी · O(LOG N) पुरावा आकार",
      runBenchBtn: "100K चालवा",
      runningBenchBtn: "1,00,000 अभिलेखांचा बेंचमार्क...",
      benchC1Eyebrow: "01 · कॉम्पॅक्ट पुरावा",
      benchC1Title: "~17 एकूण हॅश",
      benchC1Desc:
        "1,00,000 मधून 1 अभिलेख तपासण्यासाठी फक्त log₂(N) ≈ 17 हॅश लागतात—QR कोडसाठी पुरेसे लहान.",
      benchC2Eyebrow: "02 · बॅच स्वाक्षरी",
      benchC2Title: "1 Ed25519 चेकपॉइंट",
      benchC2Desc:
        "1,00,000 धीम्या स्वाक्षऱ्यांऐवजी प्रत्येक बॅचसाठी फक्त वरच्या मर्कल रूटवर स्वाक्षरी होते.",
      benchC3Eyebrow: "03 · सब-मिलीसेकंद",
      benchC3Title: "< 2,000ms SLA",
      benchC3Desc:
        "नागरिक उपकरणे संपूर्ण डेटाबेस डाउनलोड न करता ~0.3ms मध्ये पुरावा पडताळतात.",
      footerKicker: "सार्वजनिक ऑडिट डिस्पॅच",
      footerHeading: "छेडछाड-प्रतिरोधक नागरी पायाभूत सुविधा",
      footerModules: "मॉड्यूल्स",
      footerGuarantees: "हमी",
      footerTagline: "छेडछाड-दर्शक आणि सिद्ध · कधीही पूर्णपणे अभेद्य असल्याचा खोटा दावा नाही",
      issueEyebrow: "लाइव्ह अँकरिंग",
      issueModalTitle: "नवीन सरकारी अभिलेख जारी करा",
      closeBtn: "बंद करा",
      issueDeptLbl: "विभाग",
      issueOwnerLbl: "धारक / नागरिकाचे नाव",
      issueSubjectLbl: "संदर्भ / प्लॉट / विषय",
      issueNotesLbl: "तपशील / शेरा",
      issueSubmitBtn: "जारी करा आणि मर्कल लॉगमध्ये जोडा",
      grvEyebrow: "नागरिक निवारण",
      grvModalTitle: "छेडछाड तक्रार नोंदवा",
      grvRecLbl: "अभिलेख ID",
      grvNodalLbl: "नोडल अधिकारी",
      grvEvidenceLbl: "क्रिप्टोग्राफिक पुरावा",
      grvNameLbl: "तुमचे पूर्ण नाव",
      grvContactLbl: "फोन किंवा ईमेल",
      grvTypeLbl: "तक्रार प्रकार",
      grvDescLbl: "तक्रारीचा तपशील",
      grvSubmitBtn: "छेडछाड तक्रार पाठवा",
      officerLbl: "नोडल अधिकारी",
      roleLbl: "पदनाम",
      helplineLbl: "हेल्पलाइन",
      emailLbl: "ईमेल",
      slaDaysLbl: "निवारण कालावधी (SLA)",
    },
  };

  const state = {
    lang: "en",
    mode: "citizen", // "citizen" | "auditor"
    inspectorOpen: false,
    departments: {},
    departmentList: [],
    entries: [],
    levels: [],
    selectedRecordId: null,
    selectedDept: "all",
    searchQuery: "",
    verification: null,
    sessionHistory: [],
    grievances: [],
    grievanceCounts: {},
    keysState: null,
    lastFocusedElement: null,
  };

  const els = {
    uiTitle: document.getElementById("ui-title"),
    uiSubtitle: document.getElementById("ui-subtitle"),
    heroHeadline: document.getElementById("hero-headline"),
    heroDesc: document.getElementById("hero-desc"),
    recordSearchInput: document.getElementById("record-search-input"),
    btnSearchRecord: document.getElementById("btn-search-record"),
    recordSearchForm: document.getElementById("record-search-form"),
    lblTrySample: document.getElementById("lbl-try-sample"),
    btnMobileNav: document.getElementById("btn-mobile-nav"),
    lblMenuBtn: document.getElementById("lbl-menu-btn"),
    navDrawer: document.getElementById("main-nav-drawer"),
    modeCitizen: document.getElementById("mode-citizen"),
    modeAuditor: document.getElementById("mode-auditor"),
    navChecker: document.getElementById("nav-checker"),
    navGrievances: document.getElementById("nav-grievances"),
    lblNavGrievances: document.getElementById("lbl-nav-grievances"),
    navGrievanceBadge: document.getElementById("nav-grievance-badge"),
    navQr: document.getElementById("nav-qr"),
    navLimits: document.getElementById("nav-limits"),
    navArena: document.getElementById("nav-arena"),
    navBench: document.getElementById("nav-bench"),
    lblIssueCta: document.getElementById("lbl-issue-cta"),
    lblWatchdog: document.getElementById("lbl-watchdog"),
    lblTreeSize: document.getElementById("lbl-tree-size"),
    lblTreeSub: document.getElementById("lbl-tree-sub"),
    lblSignedRoot: document.getElementById("lbl-signed-root"),
    lblRootSub: document.getElementById("lbl-root-sub"),
    lblCheckerTitle: document.getElementById("lbl-checker-title"),
    checkerSectionMeta: document.getElementById("checker-section-meta"),
    btnExpandDepts: document.getElementById("btn-expand-depts"),
    lblDeptRecords: document.getElementById("lbl-dept-records"),
    deptTabs: document.getElementById("dept-tabs"),
    tabAll: document.getElementById("tab-all"),
    tabLand: document.getElementById("tab-land"),
    tabRti: document.getElementById("tab-rti"),
    tabCerts: document.getElementById("tab-certs"),
    btnLegalV2: document.getElementById("btn-legal-v2"),
    citizenVerdictBanner: document.getElementById("citizen-verdict-banner"),
    citizenVerdictIcon: document.getElementById("citizen-verdict-icon"),
    citizenVerdictHeadline: document.getElementById("citizen-verdict-headline"),
    outdatedWarningBanner: document.getElementById("outdated-warning-banner"),
    lblOutdatedTitle: document.getElementById("lbl-outdated-title"),
    outdatedWarningText: document.getElementById("outdated-warning-text"),
    citizenOrigFp: document.getElementById("citizen-orig-fp"),
    citizenCurrFp: document.getElementById("citizen-curr-fp"),
    citizenModDet: document.getElementById("citizen-mod-det"),
    citizenAuthProof: document.getElementById("citizen-auth-proof"),
    cardCurrFp: document.getElementById("card-curr-fp"),
    cardModDet: document.getElementById("card-mod-det"),
    cardAuthProof: document.getElementById("card-auth-proof"),
    citizenDocKv: document.getElementById("citizen-doc-kv"),
    citizenAuthorityKv: document.getElementById("citizen-authority-kv"),
    lblSlaTag: document.getElementById("lbl-sla-tag"),
    tamperActionPanel: document.getElementById("tamper-action-panel"),
    nodalContactBox: document.getElementById("nodal-contact-box"),
    btnRaiseComplaint: document.getElementById("btn-raise-complaint"),
    grievanceSubmitBanner: document.getElementById("grievance-submit-banner"),
    grievanceSubmitText: document.getElementById("grievance-submit-text"),
    btnGotoGrievances: document.getElementById("btn-goto-grievances"),
    versionTimelineList: document.getElementById("version-timeline-list"),
    versionCountTag: document.getElementById("version-count-tag"),
    btnToggleInspector: document.getElementById("btn-toggle-inspector"),
    auditorInspectorPanel: document.getElementById("auditor-inspector-panel"),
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
    activeKeyId: document.getElementById("active-key-id"),
    activeKeyFingerprint: document.getElementById("active-key-fingerprint"),
    keyHistoryList: document.getElementById("key-history-list"),
    btnRotateKey: document.getElementById("btn-rotate-key"),
    grievancesList: document.getElementById("grievances-list"),
    grievanceCounts: document.getElementById("grievance-counts"),
    btnRefreshGrievances: document.getElementById("btn-refresh-grievances"),
    sessionHistoryList: document.getElementById("session-history-list"),
    sessionHistoryCount: document.getElementById("session-history-count"),
    qrFreshnessText: document.getElementById("qr-freshness-text"),
    btnQrTamperTest: document.getElementById("btn-qr-tamper-test"),
    faqGrid: document.getElementById("faq-grid"),
  };

  function t() {
    return I18N[state.lang] || I18N.en;
  }

  function escapeHtml(val) {
    return String(val ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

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

  function getShortDeptLabel(dept) {
    if (dept.id === "land_records") return t().tabLand;
    if (dept.id === "rti_replies") return t().tabRti;
    if (dept.id === "certificates") return t().tabCerts;
    return dept.record_prefix || getDeptLabel(dept.id).split(" ")[0];
  }

  function setActiveView(targetId) {
    document.querySelectorAll(".nav-tab").forEach((b) => {
      const isMatch = b.dataset.view === targetId;
      b.classList.toggle("active", isMatch);
      b.setAttribute("aria-selected", isMatch ? "true" : "false");
    });
    document.querySelectorAll(".view-panel").forEach((panel) => {
      const active = panel.id === targetId;
      panel.classList.toggle("active", active);
      panel.hidden = !active;
    });
    if (targetId === "view-qr" && typeof generateQrForSelected === "function") {
      generateQrForSelected();
    }
    if (targetId === "view-grievances") {
      loadGrievances().catch(() => {});
      renderSessionHistory();
    }
    if (els.navDrawer && els.navDrawer.classList.contains("is-open")) {
      els.navDrawer.classList.remove("is-open");
      if (els.btnMobileNav) els.btnMobileNav.setAttribute("aria-expanded", "false");
    }
  }

  function syncInspectorVisibility() {
    const show = state.mode === "auditor" || state.inspectorOpen;
    if (els.auditorInspectorPanel) {
      els.auditorInspectorPanel.hidden = !show;
    }
    if (els.btnToggleInspector) {
      els.btnToggleInspector.setAttribute("aria-expanded", show ? "true" : "false");
      els.btnToggleInspector.textContent = show ? t().hideInspector : t().showInspector;
    }
    if (show) {
      renderMerkleTree();
    }
  }

  function setPortalMode(mode) {
    state.mode = mode === "auditor" ? "auditor" : "citizen";
    document.body.classList.toggle("mode-auditor", state.mode === "auditor");
    if (els.modeCitizen && els.modeAuditor) {
      const isCit = state.mode === "citizen";
      els.modeCitizen.classList.toggle("active", isCit);
      els.modeCitizen.setAttribute("aria-pressed", isCit ? "true" : "false");
      els.modeAuditor.classList.toggle("active", !isCit);
      els.modeAuditor.setAttribute("aria-pressed", !isCit ? "true" : "false");
    }
    syncInspectorVisibility();
    if (state.mode === "auditor") {
      loadKeys().catch(() => {});
    }
  }

  function setText(id, val) {
    const el = document.getElementById(id);
    if (el) el.textContent = val;
  }

  function applyLanguage(lang) {
    state.lang = lang;
    document.documentElement.lang = lang;
    const tr = t();

    els.uiTitle.textContent = tr.title;
    els.uiSubtitle.textContent = tr.subtitle;
    if (els.heroHeadline) els.heroHeadline.textContent = tr.heroHeadline;
    if (els.heroDesc) els.heroDesc.textContent = tr.heroDesc;
    if (els.recordSearchInput) els.recordSearchInput.placeholder = tr.searchPlaceholder;
    if (els.btnSearchRecord) els.btnSearchRecord.textContent = tr.searchBtn;
    if (els.lblTrySample) els.lblTrySample.textContent = tr.trySample;
    if (els.modeCitizen) els.modeCitizen.textContent = tr.modeCitizen;
    if (els.modeAuditor) els.modeAuditor.textContent = tr.modeAuditor;
    if (els.lblMenuBtn) els.lblMenuBtn.textContent = tr.menuBtn;
    if (els.navChecker) els.navChecker.textContent = tr.navChecker;
    if (els.lblNavGrievances) els.lblNavGrievances.textContent = tr.navGrievances;
    if (els.navQr) els.navQr.textContent = tr.navQr;
    if (els.navLimits) els.navLimits.textContent = tr.navLimits;
    if (els.navArena) els.navArena.textContent = tr.navArena;
    if (els.navBench) els.navBench.textContent = tr.navBench;
    if (els.lblIssueCta) els.lblIssueCta.textContent = tr.issueCta;
    if (els.lblWatchdog) els.lblWatchdog.textContent = tr.watchdogLabel;
    els.lblTreeSize.textContent = tr.treeSize;
    if (els.lblTreeSub) els.lblTreeSub.textContent = tr.treeSub;
    els.lblSignedRoot.textContent = tr.signedRoot;
    if (els.lblRootSub) els.lblRootSub.textContent = tr.rootSub;
    els.btnTamper.textContent = tr.tamperBtn;
    els.btnReset.textContent = tr.resetBtn;
    if (els.lblCheckerTitle) els.lblCheckerTitle.textContent = tr.checkerTitle;
    if (els.checkerSectionMeta) {
      els.checkerSectionMeta.textContent = tr.checkerMeta(state.departmentList.length || 3);
    }
    if (els.btnExpandDepts) {
      els.btnExpandDepts.textContent =
        state.departmentList.length > 3 ? tr.expandedDeptsBtn : tr.expandDeptsBtn;
    }
    els.lblDeptRecords.textContent = tr.deptRecords;
    renderDeptTabs();
    if (els.btnLegalV2) els.btnLegalV2.textContent = tr.legalV2Btn;

    setText("lbl-outdated-title", tr.outdatedTitle);
    setText("lbl-orig-fp", tr.origFpLabel);
    setText("lbl-curr-fp", tr.currFpLabel);
    setText("lbl-mod-det", tr.modDetLabel);
    setText("lbl-auth-proof", tr.authProofLabel);
    setText("lbl-doc-summary", tr.docSummaryTitle);
    setText("lbl-citizen-view-tag", tr.citizenViewTag);
    setText("lbl-issuing-auth", tr.issuingAuthTitle);
    setText("lbl-action-eyebrow", tr.actionEyebrow);
    setText("lbl-action-title", tr.actionTitle);
    setText("lbl-action-desc", tr.actionDesc);
    if (els.btnRaiseComplaint) els.btnRaiseComplaint.textContent = tr.raiseComplaintBtn;
    if (els.btnGotoGrievances) els.btnGotoGrievances.textContent = tr.gotoGrievancesBtn;
    setText("lbl-version-timeline", tr.versionTimelineTitle);
    setText("lbl-inspector-hint", tr.inspectorHint);
    syncInspectorVisibility();

    setText("lbl-tech-inspector", tr.techInspectorTitle);
    setText("lbl-auditor-tag", tr.auditorTag);
    els.lblPayload.textContent = tr.payloadTitle;
    setText("lbl-stored-locally", tr.storedLocally);
    setText("lbl-raw-payload-sum", tr.rawPayloadSum);
    setText("lbl-public-log", tr.publicLogTitle);
    setText("lbl-hashes-only", tr.hashesOnly);
    setText("lbl-raw-leaf-sum", tr.rawLeafSum);
    els.lblExpRec.textContent = tr.expRec;
    els.lblActRec.textContent = tr.actRec;
    els.lblExpLeaf.textContent = tr.expLeaf;
    els.lblActLeaf.textContent = tr.actLeaf;
    els.lblTreeTitle.textContent = tr.treeTitle;
    els.lblTreeHint.textContent = tr.treeHint;
    els.lblLegIntact.textContent = tr.legIntact;
    els.lblLegChanged.textContent = tr.legChanged;
    els.lblLegSibling.textContent = tr.legSibling;

    setText("lbl-keys-eyebrow", tr.keysEyebrow);
    setText("lbl-keys-title", tr.keysTitle);
    setText("lbl-keys-desc", tr.keysDesc);
    if (els.btnRotateKey) els.btnRotateKey.textContent = tr.rotateKeyBtn;
    setText("lbl-active-key", tr.activeKeyLabel);
    setText("lbl-active-fp", tr.activeFpLabel);

    setText("lbl-grievances-title", tr.grievancesTitle);
    setText("lbl-grievances-meta", tr.grievancesMeta);
    if (els.btnRefreshGrievances) els.btnRefreshGrievances.textContent = tr.refreshTicketsBtn;
    setText("lbl-live-tickets", tr.liveTicketsTitle);
    setText("lbl-session-history", tr.sessionHistoryTitle);

    setText("lbl-qr-title", tr.qrTitle);
    setText("btn-gen-qr", tr.genQrBtn);
    setText("btn-print-receipt", tr.printBtn);
    setText("btn-download-receipt", tr.downloadBtn);
    setText("lbl-freshness-title", tr.freshnessTitle);
    setText("qr-placeholder", tr.qrPlaceholder);
    setText("lbl-receipt-json", tr.receiptJsonLabel);
    setText("btn-verify-offline", tr.verifyOfflineBtn);
    if (els.btnQrTamperTest) els.btnQrTamperTest.textContent = tr.qrTamperTestBtn;

    setText("lbl-about-title", tr.aboutTitle);
    setText("lbl-about-meta", tr.aboutMeta);
    setText("lbl-faq-title", tr.faqTitle);
    if (els.faqGrid) {
      els.faqGrid.innerHTML = tr.faqItems
        .map(
          (item) =>
            `<article class="faq-item"><h3>${escapeHtml(item.q)}</h3><p>${escapeHtml(item.a)}</p></article>`
        )
        .join("");
    }
    els.lblLimitsTitle.textContent = tr.limitsTitle;
    els.lblProvesTitle.textContent = tr.provesTitle;
    els.lblNotProvesTitle.textContent = tr.notProvesTitle;
    els.listProves.innerHTML = tr.provesList.map((item) => `<li>${escapeHtml(item)}</li>`).join("");
    els.listNotProves.innerHTML = tr.notProvesList.map((item) => `<li>${escapeHtml(item)}</li>`).join("");

    setText("lbl-arena-title", tr.arenaTitle);
    setText("lbl-arena-meta", tr.arenaMeta);
    setText("btn-run-arena", tr.runArenaBtn);
    document.querySelectorAll(".attack-card").forEach((card) => {
      const key = card.dataset.attackCard;
      const info = tr.attacks[key];
      if (!info) return;
      const h3 = card.querySelector("[data-i18n-title]");
      const p = card.querySelector("[data-i18n-desc]");
      const badge = card.querySelector("[data-i18n-caught]");
      const btn = card.querySelector(".arena-attack-btn");
      if (h3) h3.textContent = info.title;
      if (p) p.textContent = info.desc;
      if (badge) badge.textContent = info.caught;
      if (btn) btn.textContent = tr.launchTestBtn;
      const bLbl = card.querySelector(".compare-before .compare-lbl");
      const aLbl = card.querySelector(".compare-after .compare-lbl");
      if (bLbl) bLbl.textContent = tr.beforeLbl;
      if (aLbl) aLbl.textContent = tr.afterLbl;
    });

    setText("lbl-bench-title", tr.benchTitle);
    setText("lbl-bench-meta", tr.benchMeta);
    setText("btn-run-bench", tr.runBenchBtn);
    setText("lbl-bench-c1-eyebrow", tr.benchC1Eyebrow);
    setText("lbl-bench-c1-title", tr.benchC1Title);
    setText("lbl-bench-c1-desc", tr.benchC1Desc);
    setText("lbl-bench-c2-eyebrow", tr.benchC2Eyebrow);
    setText("lbl-bench-c2-title", tr.benchC2Title);
    setText("lbl-bench-c2-desc", tr.benchC2Desc);
    setText("lbl-bench-c3-eyebrow", tr.benchC3Eyebrow);
    setText("lbl-bench-c3-title", tr.benchC3Title);
    setText("lbl-bench-c3-desc", tr.benchC3Desc);

    setText("lbl-footer-kicker", tr.footerKicker);
    setText("lbl-footer-heading", tr.footerHeading);
    setText("lbl-footer-modules", tr.footerModules);
    setText("lbl-footer-guarantees", tr.footerGuarantees);
    setText("lbl-footer-tagline", tr.footerTagline);
    setText("lnk-footer-checker", tr.navChecker.toUpperCase());
    setText("lnk-footer-grievances", tr.navGrievances.toUpperCase());
    setText("lnk-footer-qr", tr.navQr.toUpperCase());
    setText("lnk-footer-arena", tr.navArena.toUpperCase());
    setText("lnk-footer-limits", tr.navLimits.toUpperCase());

    setText("lbl-issue-eyebrow", tr.issueEyebrow);
    setText("issue-modal-title", tr.issueModalTitle);
    setText("btn-close-modal", tr.closeBtn);
    setText("lbl-issue-dept", tr.issueDeptLbl);
    setText("lbl-issue-owner", tr.issueOwnerLbl);
    setText("lbl-issue-subject", tr.issueSubjectLbl);
    setText("lbl-issue-notes", tr.issueNotesLbl);
    setText("btn-issue-submit", tr.issueSubmitBtn);

    setText("lbl-grv-eyebrow", tr.grvEyebrow);
    setText("grievance-modal-title", tr.grvModalTitle);
    setText("btn-close-grievance-modal", tr.closeBtn);
    setText("lbl-grv-rec", tr.grvRecLbl);
    setText("lbl-grv-nodal", tr.grvNodalLbl);
    setText("lbl-grv-evidence", tr.grvEvidenceLbl);
    setText("lbl-grv-name", tr.grvNameLbl);
    setText("lbl-grv-contact", tr.grvContactLbl);
    setText("lbl-grv-type", tr.grvTypeLbl);
    setText("lbl-grv-desc", tr.grvDescLbl);
    setText("btn-submit-grievance", tr.grvSubmitBtn);

    if (state.verification) {
      renderVerification(state.verification);
    }
    renderGrievances();
    renderSessionHistory();
    refreshWatchdogStatus().catch(() => {});
  }

  function renderDeptTabs() {
    if (!els.deptTabs) return;
    const tr = t();
    const idMap = {
      land_records: "tab-land",
      rti_replies: "tab-rti",
      certificates: "tab-certs",
    };

    const buttons = [
      `<button class="tab ${state.selectedDept === "all" ? "active" : ""}" data-dept="all" type="button" id="tab-all">${escapeHtml(tr.tabAll)}</button>`,
    ];

    for (const d of state.departmentList) {
      const btnId = idMap[d.id] || `tab-${d.id}`;
      const isActive = state.selectedDept === d.id ? "active" : "";
      buttons.push(
        `<button class="tab ${isActive}" data-dept="${escapeHtml(d.id)}" type="button" id="${escapeHtml(btnId)}">${escapeHtml(getShortDeptLabel(d))}</button>`
      );
    }

    els.deptTabs.innerHTML = buttons.join("");
    els.deptTabs.querySelectorAll(".tab").forEach((tab) => {
      tab.addEventListener("click", () => {
        state.selectedDept = tab.dataset.dept;
        renderDeptTabs();
        renderRecordList();
      });
    });

    const issueSelect = document.getElementById("issue-dept");
    if (issueSelect && state.departmentList.length) {
      const prev = issueSelect.value;
      issueSelect.innerHTML = state.departmentList
        .map(
          (d) =>
            `<option value="${escapeHtml(d.id)}">${escapeHtml(getDeptLabel(d.id))} (${escapeHtml(d.record_prefix || d.id.toUpperCase())})</option>`
        )
        .join("");
      if (state.departments[prev]) {
        issueSelect.value = prev;
      }
    }
  }

  function renderRecordList() {
    els.recordList.innerHTML = "";
    const q = state.searchQuery.trim().toLowerCase();
    const filtered = state.entries.filter((e) => {
      const deptMatch = state.selectedDept === "all" || e.department === state.selectedDept;
      const queryMatch =
        !q ||
        e.record_id.toLowerCase().includes(q) ||
        String(e.department).toLowerCase().includes(q);
      return deptMatch && queryMatch;
    });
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
      btn.innerHTML = `<span class="record-id">${escapeHtml(entry.record_id)}</span><span class="record-meta">seq #${entry.seq} · v${entry.version} (${escapeHtml(entry.status)})</span>`;
      btn.addEventListener("click", () => selectRecord(entry.record_id));
      li.appendChild(btn);
      els.recordList.appendChild(li);
    }
  }

  function renderKvList(container, obj) {
    if (!container || !obj) return;
    container.innerHTML = Object.entries(obj)
      .map(([k, val]) => {
        const display =
          typeof val === "string" && val.length > 34
            ? `${val.slice(0, 20)}...${val.slice(-8)}`
            : String(val);
        return `<div class="kv-row"><span class="kv-key">${escapeHtml(k.replace(/_/g, " "))}</span><span class="kv-val" title="${escapeHtml(String(val))}">${escapeHtml(display)}</span></div>`;
      })
      .join("");
  }

  function shortFp(hash) {
    if (!hash || hash.length < 16) return hash || "-";
    return `${hash.slice(0, 12)}...${hash.slice(-6)}`;
  }

  function getNodalContact(v) {
    if (v && v.nodal_contact) return v.nodal_contact;
    const dept = v && v.leaf ? state.departments[v.leaf.department] : null;
    if (!dept) return null;
    return {
      grievance_officer: dept.grievance_officer || "Nodal Grievance Officer",
      officer_role: dept.officer_role || "Departmental Audit Cell",
      helpline: dept.helpline || "1800-11-2027",
      escalation_email: dept.escalation_email || "grievance@bharattrust.gov.in",
      sla_days: dept.sla_days || 7,
    };
  }

  function renderVersionTimeline(v) {
    if (!els.versionTimelineList) return;
    const versions =
      Array.isArray(v.versions) && v.versions.length
        ? v.versions
        : [
            {
              version: v.record.version,
              seq: v.seq,
              status: v.record.status,
              is_latest: true,
              issued_at: v.record.issued_at,
              record_hash: v.expected_record_hash,
              leaf_hash: v.expected_leaf_hash,
            },
          ];

    if (els.versionCountTag) {
      els.versionCountTag.textContent = `${versions.length} ${versions.length === 1 ? "version" : "versions"}`;
    }

    els.versionTimelineList.innerHTML = versions
      .map((ver, idx) => {
        const isRevoked = ver.status === "revoked";
        const isViewing = v.record && v.record.version === ver.version;
        const cls = isRevoked
          ? "version-step is-revoked"
          : ver.is_latest
            ? "version-step is-latest"
            : "version-step";
        const arrow = idx < versions.length - 1 ? `<span class="version-arrow" aria-hidden="true">→</span>` : "";
        return `
          <button type="button" class="${cls}${isViewing ? " is-viewing" : ""}" data-version-num="${ver.version}" title="Inspect v${ver.version}">
            <div class="version-step-head">
              <span>v${ver.version} · ${escapeHtml(ver.status)}</span>
              <span class="tag tag-neutral">seq #${ver.seq}</span>
            </div>
            <code>${escapeHtml(shortFp(ver.leaf_hash || ver.record_hash))}</code>
            <span class="version-step-meta">${escapeHtml((ver.issued_at || "").slice(0, 19).replace("T", " "))}${ver.is_latest ? " · Latest" : ""}</span>
          </button>
          ${arrow}
        `;
      })
      .join("");

    els.versionTimelineList.querySelectorAll("[data-version-num]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const verNum = Number(btn.dataset.versionNum);
        selectRecord(v.record_id, verNum);
      });
    });
  }

  function renderVerification(v) {
    state.verification = v;
    const isIntact = v.verdict === "INTACT";
    const tr = t();

    els.selectedDept.textContent = getDeptLabel(v.leaf.department);
    els.selectedRecordId.textContent = `${v.record_id} (seq #${v.seq})`;
    els.verdictBadge.textContent = isIntact ? tr.intact : tr.changed;
    els.verdictBadge.className = `verdict-badge ${isIntact ? "intact" : "changed"}`;
    els.verdictCard.className = `card verdict-card ${isIntact ? "is-intact" : "is-changed"}`;

    if (els.citizenVerdictBanner) {
      els.citizenVerdictBanner.className = `citizen-verdict-banner ${isIntact ? "is-intact" : "is-changed"}`;
    }
    if (els.citizenVerdictIcon) {
      els.citizenVerdictIcon.textContent = isIntact ? "✓" : "!";
    }
    if (els.citizenVerdictHeadline) {
      els.citizenVerdictHeadline.textContent = isIntact
        ? tr.citizenIntactHeadline
        : tr.citizenChangedHeadline;
    }

    els.verdictSummary.textContent = isIntact
      ? tr.intactSummary
      : `${tr.changedSummaryPrefix}${v.reasons.join(" | ")}`;

    // Outdated / Revoked Warning Banner
    if (els.outdatedWarningBanner) {
      if (v.outdated_warning) {
        els.outdatedWarningBanner.hidden = false;
        els.outdatedWarningText.textContent = v.outdated_warning;
      } else {
        els.outdatedWarningBanner.hidden = true;
      }
    }

    // Citizen Plain Proof Indicators
    if (els.citizenOrigFp) els.citizenOrigFp.textContent = shortFp(v.expected_record_hash);
    if (els.citizenCurrFp) els.citizenCurrFp.textContent = shortFp(v.actual_record_hash);
    if (els.citizenModDet) els.citizenModDet.textContent = isIntact ? tr.modNone : tr.modYes;
    if (els.citizenAuthProof) {
      els.citizenAuthProof.textContent = isIntact
        ? tr.authValid(v.tree_size)
        : tr.authFailed;
    }
    if (els.cardCurrFp) els.cardCurrFp.classList.toggle("is-mismatch", !isIntact);
    if (els.cardModDet) els.cardModDet.classList.toggle("is-mismatch", !isIntact);
    if (els.cardAuthProof) els.cardAuthProof.classList.toggle("is-mismatch", !isIntact);

    // Citizen Document Summary & Issuing Authority
    renderKvList(els.citizenDocKv, {
      record_id: v.record_id,
      version: `v${v.record.version} (${v.record.status})`,
      issued_at: (v.record.issued_at || "").slice(0, 19).replace("T", " "),
      ...v.record.payload,
    });

    const nodal = getNodalContact(v);
    if (els.lblSlaTag && nodal) {
      els.lblSlaTag.textContent = tr.slaTag(nodal.sla_days || 7);
    }
    renderKvList(els.citizenAuthorityKv, {
      department: getDeptLabel(v.leaf.department),
      [tr.officerLbl]: nodal ? nodal.grievance_officer : "-",
      [tr.roleLbl]: nodal ? nodal.officer_role : "-",
      [tr.helplineLbl]: nodal ? nodal.helpline : "-",
      [tr.emailLbl]: nodal ? nodal.escalation_email : "-",
    });

    // Citizen Action Flow After Tampering
    if (els.tamperActionPanel) {
      if (!isIntact) {
        els.tamperActionPanel.hidden = false;
        if (els.nodalContactBox && nodal) {
          els.nodalContactBox.innerHTML = `
            <div class="nodal-chip"><span>${escapeHtml(tr.officerLbl)}</span><strong>${escapeHtml(nodal.grievance_officer)}</strong></div>
            <div class="nodal-chip"><span>${escapeHtml(tr.roleLbl)}</span><strong>${escapeHtml(nodal.officer_role)}</strong></div>
            <div class="nodal-chip"><span>${escapeHtml(tr.helplineLbl)}</span><strong>${escapeHtml(nodal.helpline)}</strong></div>
            <div class="nodal-chip"><span>${escapeHtml(tr.emailLbl)}</span><strong>${escapeHtml(nodal.escalation_email)}</strong></div>
            <div class="nodal-chip"><span>${escapeHtml(tr.slaDaysLbl)}</span><strong>${escapeHtml(String(nodal.sla_days || 7))} days</strong></div>
          `;
        }
      } else {
        els.tamperActionPanel.hidden = true;
        if (els.grievanceSubmitBanner) els.grievanceSubmitBanner.hidden = true;
      }
    }

    renderVersionTimeline(v);

    // Technical Inspector fields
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
        salt_exposed: false,
        pii_stored: false,
      };
      pubLogEl.textContent = JSON.stringify(pubView, null, 2);
      renderKvList(document.getElementById("public-log-kv"), {
        seq: pubView.seq,
        version: `v${pubView.version} (${pubView.status})`,
        record_hash: pubView.record_hash,
        leaf_hash: pubView.leaf_hash,
        salt_in_public_log: "NONE (Zero Salt)",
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
    if (!svg) return;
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
          onPath ? (isChanged ? "#b91c1c" : "#01472e") : "rgba(1, 71, 46, 0.22)"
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
          fill = isChanged ? "#b91c1c" : "#01472e";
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
          label.setAttribute("fill", onPath && isChanged ? "#b91c1c" : "#01472e");
          label.textContent = onPath && isChanged ? "ROOT (MISMATCH)" : "SIGNED ROOT";
          svg.appendChild(label);
        }
      }
    }
  }

  function recordSessionCheck(v) {
    if (!v || !v.record_id) return;
    const item = {
      record_id: v.record_id,
      department: v.leaf ? v.leaf.department : "",
      verdict: v.verdict,
      seq: v.seq,
      checked_at: new Date().toLocaleTimeString(),
    };
    state.sessionHistory = [
      item,
      ...state.sessionHistory.filter((h) => h.record_id !== v.record_id || h.verdict !== v.verdict),
    ].slice(0, 20);
    renderSessionHistory();
  }

  function renderSessionHistory() {
    if (!els.sessionHistoryList) return;
    if (els.sessionHistoryCount) {
      els.sessionHistoryCount.textContent = String(state.sessionHistory.length);
    }
    if (!state.sessionHistory.length) {
      els.sessionHistoryList.innerHTML = `<p class="verdict-summary">${escapeHtml(t().noHistory)}</p>`;
      return;
    }
    els.sessionHistoryList.innerHTML = state.sessionHistory
      .map((h) => {
        const isOk = h.verdict === "INTACT";
        return `
          <button type="button" class="history-row" data-hist-record="${escapeHtml(h.record_id)}">
            <div>
              <strong class="record-id">${escapeHtml(h.record_id)}</strong>
              <div class="record-meta">${escapeHtml(getDeptLabel(h.department))} · seq #${h.seq} · ${escapeHtml(h.checked_at)}</div>
            </div>
            <span class="verdict-badge ${isOk ? "verdict-intact" : "verdict-changed"}">${escapeHtml(isOk ? t().intact : t().changed)}</span>
          </button>
        `;
      })
      .join("");

    els.sessionHistoryList.querySelectorAll("[data-hist-record]").forEach((btn) => {
      btn.addEventListener("click", () => {
        setActiveView("view-checker");
        selectRecord(btn.dataset.histRecord);
      });
    });
  }

  async function selectRecord(recordId, version = null) {
    state.selectedRecordId = recordId;
    renderRecordList();
    const qs = version ? `?version=${encodeURIComponent(version)}` : "";
    const v = await api(`/verify/${encodeURIComponent(recordId)}${qs}`);
    renderVerification(v);
    recordSessionCheck(v);
  }

  async function refreshWatchdogStatus() {
    const banner = document.getElementById("watchdog-banner");
    const title = document.getElementById("watchdog-title");
    const detail = document.getElementById("watchdog-detail");
    const count = document.getElementById("watchdog-count");
    if (!banner) return;
    const tr = t();
    const status = await api("/watchdog/status");
    if (status.status === "INTACT") {
      banner.classList.remove("watchdog-alarm");
      banner.classList.add("watchdog-intact");
      title.textContent = tr.watchdogAllIntact(status.checked_records);
      detail.textContent = tr.watchdogDetailOk;
    } else {
      banner.classList.remove("watchdog-intact");
      banner.classList.add("watchdog-alarm");
      const first = status.alerts[0];
      title.textContent = tr.watchdogAlarmTitle(status.alert_count);
      detail.textContent = `${first.type} on ${first.record_id} (seq ${first.seq})`;
    }
    count.textContent = tr.watchdogCount(status.checked_records, status.alert_count);
    const navBadge = document.getElementById("nav-record-badge");
    if (navBadge) navBadge.textContent = String(status.checked_records);
  }

  async function loadDepartmentsConfig() {
    const deptCfg = await api("/config/departments");
    state.departments = {};
    state.departmentList = deptCfg.departments || [];
    for (const d of state.departmentList) {
      state.departments[d.id] = d;
    }
    if (els.checkerSectionMeta) {
      els.checkerSectionMeta.textContent = t().checkerMeta(state.departmentList.length);
    }
    if (els.btnExpandDepts) {
      els.btnExpandDepts.textContent =
        state.departmentList.length > 3 ? t().expandedDeptsBtn : t().expandDeptsBtn;
      els.btnExpandDepts.disabled = state.departmentList.length > 3;
    }
    renderDeptTabs();
  }

  async function loadKeys() {
    try {
      const data = await api("/log/keys");
      state.keysState = data;
      renderKeys(data);
    } catch {
      // Optional endpoint fallback before backend finishes
    }
  }

  function renderKeys(data) {
    if (!data) return;
    if (els.activeKeyId) els.activeKeyId.textContent = data.active_key_id || "-";
    const keys = data.keys || [];
    const active = keys.find((k) => k.key_id === data.active_key_id) || keys[0];
    if (els.activeKeyFingerprint) {
      els.activeKeyFingerprint.textContent = active ? active.public_key_hex : "-";
    }
    if (els.keyHistoryList) {
      els.keyHistoryList.innerHTML = keys
        .map((k) => {
          const badgeCls =
            k.status === "active"
              ? "tag tag-safe"
              : k.status === "revoked"
                ? "tag tag-danger"
                : "tag tag-neutral";
          return `
            <div class="key-row">
              <div>
                <strong>${escapeHtml(k.key_id)}</strong>
                <div class="record-meta">${escapeHtml((k.created_at || "").slice(0, 19).replace("T", " "))}</div>
              </div>
              <code>${escapeHtml(shortFp(k.public_key_hex))}</code>
              <span class="${badgeCls}">${escapeHtml(k.status)}</span>
            </div>
          `;
        })
        .join("");
    }
  }

  async function loadGrievances() {
    try {
      const data = await api("/grievances");
      state.grievances = data.grievances || [];
      state.grievanceCounts = data.counts || {};
      renderGrievances();
    } catch {
      // Graceful fallback
    }
  }

  function renderGrievances() {
    const tr = t();
    if (els.navGrievanceBadge) {
      const total = state.grievances.length;
      els.navGrievanceBadge.textContent = String(total);
      els.navGrievanceBadge.hidden = total === 0;
    }

    if (els.grievanceCounts) {
      const counts = state.grievanceCounts || {};
      const entries = Object.entries(counts);
      els.grievanceCounts.innerHTML = entries
        .map(([k, v]) => `<span class="tag tag-neutral">${escapeHtml(k)}: ${v}</span>`)
        .join("");
    }

    if (!els.grievancesList) return;
    if (!state.grievances.length) {
      els.grievancesList.innerHTML = `<p class="verdict-summary">${escapeHtml(tr.noTickets)}</p>`;
      return;
    }

    const steps = ["Submitted", "Under Audit", "Legal v2 Issued", "Resolved"];
    const stepLabels = [tr.stepSubmitted, tr.stepAudit, tr.stepLegalV2, tr.stepResolved];

    els.grievancesList.innerHTML = state.grievances
      .map((g) => {
        const currentIdx = Math.max(0, steps.indexOf(g.status));
        const stepperHtml = steps
          .map((st, idx) => {
            const cls =
              idx < currentIdx
                ? "step-pill is-done"
                : idx === currentIdx
                  ? "step-pill is-current"
                  : "step-pill";
            return `<div class="${cls}">${escapeHtml(stepLabels[idx])}</div>`;
          })
          .join("");

        return `
          <article class="grievance-ticket-card" data-ticket-id="${escapeHtml(g.ticket_id)}">
            <div class="ticket-head">
              <div>
                <span class="ticket-id-mono">${escapeHtml(g.ticket_id)}</span>
                <span class="tag tag-neutral">${escapeHtml(g.record_id)}</span>
              </div>
              <span class="tag ${g.status === "Resolved" || g.status === "Legal v2 Issued" ? "tag-safe" : "tag-danger"}">${escapeHtml(g.status)}</span>
            </div>
            <div class="ticket-meta">
              <strong>${escapeHtml(g.citizen_name)}</strong> (${escapeHtml(g.contact)}) · ${escapeHtml(g.issue_type)} · ${escapeHtml(tr.officerLbl)}: ${escapeHtml(g.nodal_officer || "-")}
            </div>
            <p class="verdict-summary">${escapeHtml(g.description)}</p>
            <div class="ticket-meta">
              <code>Expected: ${escapeHtml(shortFp(g.expected_hash))}</code> | <code>Actual: ${escapeHtml(shortFp(g.actual_hash))}</code>
            </div>
            ${g.resolution_note ? `<div class="ticket-meta"><strong>Note:</strong> ${escapeHtml(g.resolution_note)}</div>` : ""}
            <div class="ticket-stepper">${stepperHtml}</div>
            <div class="ticket-actions">
              <button type="button" class="btn btn-secondary btn-sm grv-action-btn" data-ticket="${escapeHtml(g.ticket_id)}" data-action="audit" ${g.status !== "Submitted" ? "disabled" : ""}>${escapeHtml(tr.btnMarkAudit)}</button>
              <button type="button" class="btn btn-primary btn-sm grv-action-btn" data-ticket="${escapeHtml(g.ticket_id)}" data-action="legal_v2" ${g.status === "Legal v2 Issued" || g.status === "Resolved" ? "disabled" : ""}>${escapeHtml(tr.btnResolveV2)}</button>
              <button type="button" class="btn btn-secondary btn-sm grv-action-btn" data-ticket="${escapeHtml(g.ticket_id)}" data-action="resolve" ${g.status === "Resolved" ? "disabled" : ""}>${escapeHtml(tr.btnMarkResolved)}</button>
            </div>
          </article>
        `;
      })
      .join("");

    els.grievancesList.querySelectorAll(".grv-action-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const ticketId = btn.dataset.ticket;
        const action = btn.dataset.action;
        btn.disabled = true;
        try {
          let payload = {};
          if (action === "audit") {
            payload = { status: "Under Audit" };
          } else if (action === "legal_v2") {
            payload = {
              issue_legal_v2: true,
              status: "Legal v2 Issued",
              resolution_note: "Authorized v2 correction issued after audit",
            };
          } else if (action === "resolve") {
            payload = {
              status: "Resolved",
              resolution_note: "Citizen verified and grievance closed",
            };
          }
          await api(`/grievances/${encodeURIComponent(ticketId)}`, {
            method: "PATCH",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
          });
          await loadGrievances();
          if (action === "legal_v2") {
            await refreshTreeAndSelection();
          }
        } finally {
          btn.disabled = false;
        }
      });
    });
  }

  async function refreshTreeAndSelection() {
    const tree = await api("/log/tree");
    state.entries = tree.entries;
    state.levels = tree.levels;
    els.treeSize.textContent = String(tree.tree_size);
    els.rootHashShort.textContent = `${tree.root_hash.slice(0, 16)}...`;
    const stillExists = tree.entries.some((e) => e.record_id === state.selectedRecordId);
    if (!stillExists && tree.entries.length) {
      state.selectedRecordId = tree.entries[0].record_id;
    }
    renderRecordList();
    if (state.selectedRecordId) {
      await selectRecord(state.selectedRecordId);
    }
    await refreshWatchdogStatus();
  }

  async function loadInitial() {
    await loadDepartmentsConfig();
    const tree = await api("/log/tree");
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
    await Promise.all([refreshWatchdogStatus(), loadKeys(), loadGrievances()]);
    applyLanguage(state.lang);
  }

  // Topbar Mode Switch
  if (els.modeCitizen) {
    els.modeCitizen.addEventListener("click", () => setPortalMode("citizen"));
  }
  if (els.modeAuditor) {
    els.modeAuditor.addEventListener("click", () => setPortalMode("auditor"));
  }

  // Mobile Nav Drawer Toggle
  if (els.btnMobileNav && els.navDrawer) {
    els.btnMobileNav.addEventListener("click", () => {
      const open = els.navDrawer.classList.toggle("is-open");
      els.btnMobileNav.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  // Navigation Tabs & Footer Links
  document.querySelectorAll(".nav-tab").forEach((btn) => {
    btn.addEventListener("click", () => setActiveView(btn.dataset.view));
  });
  document.querySelectorAll("[data-jump-view]").forEach((lnk) => {
    lnk.addEventListener("click", (e) => {
      e.preventDefault();
      setActiveView(lnk.dataset.jumpView);
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
  });

  // Language Switch
  document.querySelectorAll(".lang-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".lang-btn").forEach((b) => {
        b.classList.remove("active");
        b.setAttribute("aria-pressed", "false");
      });
      btn.classList.add("active");
      btn.setAttribute("aria-pressed", "true");
      applyLanguage(btn.dataset.lang);
    });
  });

  // Technical Inspector Toggle inside Citizen Verify
  if (els.btnToggleInspector) {
    els.btnToggleInspector.addEventListener("click", () => {
      state.inspectorOpen = !state.inspectorOpen;
      syncInspectorVisibility();
      if (state.inspectorOpen) {
        loadKeys().catch(() => {});
      }
    });
  }

  // Hero Instant Search & Quick Sample Chips
  if (els.recordSearchForm && els.recordSearchInput) {
    els.recordSearchForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const raw = els.recordSearchInput.value.trim();
      state.searchQuery = raw;
      state.selectedDept = "all";
      renderDeptTabs();
      renderRecordList();
      setActiveView("view-checker");
      if (!raw) return;

      const exact = state.entries.find(
        (entry) => entry.record_id.toLowerCase() === raw.toLowerCase()
      );
      if (exact) {
        await selectRecord(exact.record_id);
        return;
      }
      const partial = state.entries.find((entry) =>
        entry.record_id.toLowerCase().includes(raw.toLowerCase())
      );
      if (partial) {
        await selectRecord(partial.record_id);
        return;
      }
      try {
        await selectRecord(raw);
      } catch (err) {
        els.verdictSummary.textContent = `Record "${raw}" not found (${err.message}).`;
      }
    });
    els.recordSearchInput.addEventListener("input", () => {
      state.searchQuery = els.recordSearchInput.value;
      renderRecordList();
    });
  }

  document.querySelectorAll(".sample-chip").forEach((chip) => {
    chip.addEventListener("click", async () => {
      const recId = chip.dataset.recordId;
      if (els.recordSearchInput) els.recordSearchInput.value = recId;
      state.searchQuery = "";
      state.selectedDept = "all";
      renderDeptTabs();
      setActiveView("view-checker");
      await selectRecord(recId);
    });
  });

  // Expand Extra Departments (3 -> 5)
  if (els.btnExpandDepts) {
    els.btnExpandDepts.addEventListener("click", async () => {
      els.btnExpandDepts.disabled = true;
      try {
        await api("/config/departments/expand", { method: "POST" });
        await loadDepartmentsConfig();
        await refreshTreeAndSelection();
      } catch (err) {
        els.btnExpandDepts.disabled = false;
        els.verdictSummary.textContent = `Could not onboard extra departments: ${err.message}`;
      }
    });
  }

  // Legal v2 Correction
  if (els.btnLegalV2) {
    els.btnLegalV2.addEventListener("click", async () => {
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
      await refreshTreeAndSelection();
    });
  }

  // Simulate Tamper & Demo Reset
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
      state.selectedDept = "all";
      state.searchQuery = "";
      if (els.recordSearchInput) els.recordSearchInput.value = "";
      if (els.grievanceSubmitBanner) els.grievanceSubmitBanner.hidden = true;
      await loadDepartmentsConfig();
      await refreshTreeAndSelection();
      await Promise.all([loadKeys(), loadGrievances()]);
    } finally {
      els.btnReset.disabled = false;
    }
  });

  // Key Rotation Button
  if (els.btnRotateKey) {
    els.btnRotateKey.addEventListener("click", async () => {
      els.btnRotateKey.disabled = true;
      try {
        const res = await api("/log/keys/rotate", { method: "POST" });
        renderKeys(res);
        if (res.checkpoint && res.checkpoint.root_hash) {
          els.rootHashShort.textContent = `${res.checkpoint.root_hash.slice(0, 16)}...`;
        }
      } finally {
        els.btnRotateKey.disabled = false;
      }
    });
  }

  // Grievances Refresh & Jump
  if (els.btnRefreshGrievances) {
    els.btnRefreshGrievances.addEventListener("click", () => loadGrievances());
  }
  if (els.btnGotoGrievances) {
    els.btnGotoGrievances.addEventListener("click", () => setActiveView("view-grievances"));
  }

  // Attack Arena Handlers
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
          <strong>${res.caught ? "CAUGHT" : "MISSED"} · ${escapeHtml(res.attack.toUpperCase())}</strong>
          <span>Alarm: <code>${escapeHtml(res.alarm_type)}</code></span>
          <p>${escapeHtml(res.detail)}</p>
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
      btnRunArena.textContent = t().runningArenaBtn;
      try {
        const res = await api("/arena/run?trials=1000&clean_trials=100", { method: "POST" });
        arenaScorecard.hidden = false;
        const rows = Object.entries(res.by_attack)
          .map(
            ([name, s]) =>
              `<tr><td><code>${escapeHtml(name)}</code></td><td>${s.trials}</td><td>${s.caught}</td><td>${s.missed}</td></tr>`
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
        btnRunArena.textContent = t().runArenaBtn;
      }
    });
  }

  // Offline QR Code & Receipt
  const btnGenQr = document.getElementById("btn-gen-qr");
  const btnDownloadReceipt = document.getElementById("btn-download-receipt");
  const btnVerifyOffline = document.getElementById("btn-verify-offline");
  const qrImg = document.getElementById("qr-img");
  const qrPlaceholder = document.getElementById("qr-placeholder");
  const receiptTextarea = document.getElementById("receipt-json");
  const offlineBadge = document.getElementById("offline-verdict-badge");
  const offlineDetail = document.getElementById("offline-verdict-detail");

  let currentQrObjectUrl = null;

  function updateQrFreshness(treeSize, timestamp) {
    if (!els.qrFreshnessText) return;
    if (treeSize !== undefined && timestamp) {
      els.qrFreshnessText.textContent = t().freshnessText(treeSize, timestamp);
    } else {
      els.qrFreshnessText.textContent = t().freshnessDefault;
    }
  }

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
        receipt = await api("/log/proof/0");
      }

      receiptTextarea.value = JSON.stringify(receipt, null, 2);
      if (receipt.checkpoint) {
        updateQrFreshness(receipt.checkpoint.tree_size ?? receipt.tree_size, receipt.checkpoint.timestamp);
      }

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

  async function runOfflineVerify() {
    try {
      const parsed = JSON.parse(receiptTextarea.value);
      const res = await api("/verify/offline", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(parsed),
      });
      const isOk = res.verdict === "INTACT";
      offlineBadge.hidden = false;
      offlineBadge.textContent = isOk ? t().intact : t().changed;
      offlineBadge.className = `verdict-badge ${isOk ? "verdict-intact" : "verdict-changed"}`;
      offlineDetail.textContent = isOk
        ? t().offlinePass
        : `${t().offlineFailPrefix}${(res.reasons || []).join("; ")}`;
      if (res.checkpoint_tree_size || res.checkpoint_timestamp) {
        updateQrFreshness(
          res.checkpoint_tree_size ?? (parsed.checkpoint && parsed.checkpoint.tree_size),
          res.checkpoint_timestamp ?? (parsed.checkpoint && parsed.checkpoint.timestamp)
        );
      }
    } catch (err) {
      offlineBadge.hidden = false;
      offlineBadge.textContent = t().changed;
      offlineBadge.className = "verdict-badge verdict-changed";
      offlineDetail.textContent = `Invalid JSON or verification error: ${err.message}`;
    }
  }

  if (btnVerifyOffline) {
    btnVerifyOffline.addEventListener("click", runOfflineVerify);
  }

  if (els.btnQrTamperTest && receiptTextarea) {
    els.btnQrTamperTest.addEventListener("click", async () => {
      if (!receiptTextarea.value.trim()) {
        await generateQrForSelected();
      }
      try {
        const parsed = JSON.parse(receiptTextarea.value);
        if (parsed.leaf && parsed.leaf.record_hash) {
          const h = parsed.leaf.record_hash;
          const flipped = (h[0] === "0" ? "f" : "0") + h.slice(1);
          parsed.leaf.record_hash = flipped;
          receiptTextarea.value = JSON.stringify(parsed, null, 2);
        }
      } catch {
        receiptTextarea.value = receiptTextarea.value.replace(/[a-f0-9]/, "f");
      }
      await runOfflineVerify();
    });
  }

  // 100k Benchmark
  const btnRunBench = document.getElementById("btn-run-bench");
  const benchContainer = document.getElementById("bench-container");
  if (btnRunBench && benchContainer) {
    btnRunBench.addEventListener("click", async () => {
      btnRunBench.disabled = true;
      btnRunBench.textContent = t().runningBenchBtn;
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
          <p class="verdict-summary">Signed Root: <code>${escapeHtml(res.root_hash)}</code> · All sampled proofs verified: <strong>${res.all_verified}</strong></p>
        `;
      } finally {
        btnRunBench.disabled = false;
        btnRunBench.textContent = t().runBenchBtn;
      }
    });
  }

  // Accessible Modal Helpers (Focus Management & Esc)
  function openModal(modalEl, focusSelector) {
    if (!modalEl) return;
    state.lastFocusedElement = document.activeElement;
    modalEl.hidden = false;
    const focusTarget = focusSelector ? modalEl.querySelector(focusSelector) : modalEl.querySelector("button, input");
    if (focusTarget) focusTarget.focus();
  }

  function closeModal(modalEl) {
    if (!modalEl || modalEl.hidden) return;
    modalEl.hidden = true;
    if (state.lastFocusedElement && typeof state.lastFocusedElement.focus === "function") {
      state.lastFocusedElement.focus();
    }
    state.lastFocusedElement = null;
  }

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      closeModal(document.getElementById("issue-modal"));
      closeModal(document.getElementById("grievance-modal"));
    }
  });

  // Issue New Record Modal
  const issueModal = document.getElementById("issue-modal");
  const btnOpenIssue = document.getElementById("btn-open-issue");
  const btnCloseModal = document.getElementById("btn-close-modal");
  const issueForm = document.getElementById("issue-form");
  const btnPrintReceipt = document.getElementById("btn-print-receipt");

  if (btnOpenIssue && issueModal) {
    btnOpenIssue.addEventListener("click", () => openModal(issueModal, "#issue-dept"));
  }
  if (btnCloseModal && issueModal) {
    btnCloseModal.addEventListener("click", () => closeModal(issueModal));
  }
  if (issueModal) {
    issueModal.addEventListener("click", (e) => {
      if (e.target === issueModal) closeModal(issueModal);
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
      closeModal(issueModal);
      issueForm.reset();
      state.selectedRecordId = res.record.record_id;
      await refreshTreeAndSelection();
    });
  }

  // Raise Tamper Complaint Modal
  const grievanceModal = document.getElementById("grievance-modal");
  const btnCloseGrievanceModal = document.getElementById("btn-close-grievance-modal");
  const grievanceForm = document.getElementById("grievance-form");

  if (els.btnRaiseComplaint && grievanceModal) {
    els.btnRaiseComplaint.addEventListener("click", () => {
      const v = state.verification;
      if (!v) return;
      const nodal = getNodalContact(v);
      setText("grv-record-id-display", `${v.record_id} (seq #${v.seq})`);
      setText(
        "grv-nodal-display",
        nodal ? `${nodal.grievance_officer} · ${nodal.helpline}` : "-"
      );
      setText(
        "grv-evidence-display",
        `Expected: ${shortFp(v.expected_record_hash)} | Actual: ${shortFp(v.actual_record_hash)}`
      );
      const descEl = document.getElementById("grv-description");
      if (descEl && !descEl.value.trim()) {
        descEl.value = `Tampering detected on ${v.record_id} (seq #${v.seq}). Expected hash ${v.expected_record_hash.slice(0, 16)}... does not match DB hash ${v.actual_record_hash.slice(0, 16)}...`;
      }
      openModal(grievanceModal, "#grv-citizen-name");
    });
  }

  if (btnCloseGrievanceModal && grievanceModal) {
    btnCloseGrievanceModal.addEventListener("click", () => closeModal(grievanceModal));
  }
  if (grievanceModal) {
    grievanceModal.addEventListener("click", (e) => {
      if (e.target === grievanceModal) closeModal(grievanceModal);
    });
  }

  if (grievanceForm && grievanceModal) {
    grievanceForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      if (!state.selectedRecordId) return;
      const citizen_name = document.getElementById("grv-citizen-name").value.trim();
      const contact = document.getElementById("grv-contact").value.trim();
      const issue_type = document.getElementById("grv-issue-type").value;
      const description = document.getElementById("grv-description").value.trim();

      const res = await api("/grievances", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          record_id: state.selectedRecordId,
          citizen_name,
          contact,
          issue_type,
          description,
        }),
      });
      closeModal(grievanceModal);
      grievanceForm.reset();
      const ticketId = res.ticket ? res.ticket.ticket_id : "GRV-SUBMITTED";
      if (els.grievanceSubmitBanner && els.grievanceSubmitText) {
        els.grievanceSubmitText.textContent = t().ticketCreatedText(ticketId);
        els.grievanceSubmitBanner.hidden = false;
      }
      await loadGrievances();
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

  loadInitial().catch((err) => {
    if (els.verdictSummary) {
      els.verdictSummary.textContent = `Error loading Bharat Trust Log: ${err.message}`;
    }
  });
})();
