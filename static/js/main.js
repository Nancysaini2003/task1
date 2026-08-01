document.addEventListener('DOMContentLoaded', function () {

  /* ============================ Vitals ticker ============================ */
  var facts = [
    "fever + cough + fatigue → often Common Cold or Pneumonia pattern",
    "itching + skin rash → check Fungal infection / Allergy / Psoriasis",
    "high fever + joint pain + rash → cross-reference Dengue",
    "yellowing of eyes + dark urine → possible Jaundice / Hepatitis pattern",
    "excessive hunger + polyuria → check Diabetes pattern",
    "chest pain + sweating + palpitations → seek urgent care immediately"
  ];
  var ticker = document.getElementById('factTicker');
  if (ticker) {
    var fi = 0;
    function showFact() {
      ticker.style.opacity = 0;
      setTimeout(function () {
        ticker.textContent = "› " + facts[fi % facts.length];
        ticker.style.opacity = 1;
        fi++;
      }, 250);
    }
    ticker.style.transition = 'opacity .25s ease';
    showFact();
    setInterval(showFact, 3400);
  }

  /* ============================ Symptom checker ============================ */
  var ALL_SYMPTOMS = window.ALL_SYMPTOMS || [];
  var selected = [];

  var searchInput = document.getElementById('symptomSearch');
  var suggestionsBox = document.getElementById('symptomSuggestions');
  var chipTray = document.getElementById('chipTray');
  var selCount = document.getElementById('selCount');

  function prettify(s) { return s.replace(/_/g, ' '); }

  function renderChips() {
    if (!chipTray) return;
    chipTray.innerHTML = '';
    if (selected.length === 0) {
      chipTray.innerHTML = '<span class="chip-empty">No symptoms selected yet — search above or tap a common symptom below.</span>';
    } else {
      selected.forEach(function (s) {
        var chip = document.createElement('span');
        chip.className = 'chip';
        chip.innerHTML = '<span>' + prettify(s) + '</span>';
        var btn = document.createElement('button');
        btn.type = 'button';
        btn.innerHTML = '&times;';
        btn.addEventListener('click', function () {
          selected = selected.filter(function (x) { return x !== s; });
          renderChips();
        });
        chip.appendChild(btn);
        chipTray.appendChild(chip);
      });
    }
    if (selCount) selCount.textContent = selected.length + (selected.length === 1 ? ' symptom selected' : ' symptoms selected');
  }

  function addSymptom(s) {
    if (!s || selected.indexOf(s) !== -1) return;
    selected.push(s);
    renderChips();
  }

  if (searchInput) {
    searchInput.addEventListener('input', function () {
      var q = searchInput.value.trim().toLowerCase().replace(/ /g, '_');
      suggestionsBox.innerHTML = '';
      if (!q) { suggestionsBox.classList.remove('open'); return; }
      var matches = ALL_SYMPTOMS.filter(function (s) { return s.indexOf(q) !== -1; }).slice(0, 8);
      if (matches.length === 0) { suggestionsBox.classList.remove('open'); return; }
      matches.forEach(function (m) {
        var div = document.createElement('div');
        div.textContent = prettify(m);
        div.addEventListener('click', function () {
          addSymptom(m);
          searchInput.value = '';
          suggestionsBox.classList.remove('open');
        });
        suggestionsBox.appendChild(div);
      });
      suggestionsBox.classList.add('open');
    });

    document.addEventListener('click', function (e) {
      if (!suggestionsBox.contains(e.target) && e.target !== searchInput) {
        suggestionsBox.classList.remove('open');
      }
    });

    searchInput.addEventListener('keydown', function (e) {
      if (e.key === 'Enter') {
        e.preventDefault();
        var first = suggestionsBox.querySelector('div');
        if (first) first.click();
      }
    });
  }

  document.querySelectorAll('.tag-cloud-btn').forEach(function (btn) {
    btn.addEventListener('click', function () {
      addSymptom(btn.getAttribute('data-symptom'));
    });
  });

  renderChips();

  var analyzeBtn = document.getElementById('analyzeBtn');
  var reportContainer = document.getElementById('reportContainer');

  function escapeHtml(str) {
    return String(str).replace(/[&<>"']/g, function (c) {
      return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c];
    });
  }

  function renderReport(report) {
    var precHtml = (report.precautions || []).map(function (p) { return '<li>' + escapeHtml(p) + '</li>'; }).join('');
    var medHtml = (report.medications || []).map(function (m) { return '<li>' + escapeHtml(m) + '</li>'; }).join('');
    var dietHtml = (report.diet || []).map(function (d) { return '<li>' + escapeHtml(d) + '</li>'; }).join('');
    var workHtml = (report.workout || []).map(function (w) { return '<li>' + escapeHtml(w) + '</li>'; }).join('');

    reportContainer.innerHTML =
      '<div class="report">' +
        '<div class="report-head">' +
          '<div><span class="eyebrow" style="margin-bottom:8px;">Predicted condition</span><h3>' + escapeHtml(report.disease) + '</h3></div>' +
          '<span class="stamp">AI generated · not a diagnosis</span>' +
        '</div>' +
        '<p class="report-desc">' + escapeHtml(report.description || 'No description available.') + '</p>' +
        '<div class="tabs">' +
          '<button class="tab-btn active" data-tab="prec">Precautions</button>' +
          '<button class="tab-btn" data-tab="med">Medications</button>' +
          '<button class="tab-btn" data-tab="diet">Diet</button>' +
          '<button class="tab-btn" data-tab="work">Workout</button>' +
        '</div>' +
        '<div class="tab-panels">' +
          '<div class="tab-panel active" id="tab-prec"><ul>' + (precHtml || '<li>No specific precautions listed.</li>') + '</ul></div>' +
          '<div class="tab-panel" id="tab-med"><ul class="pill-list">' + (medHtml || '<li>Consult a doctor for medication.</li>') + '</ul></div>' +
          '<div class="tab-panel" id="tab-diet"><ul class="pill-list">' + (dietHtml || '<li>General balanced diet recommended.</li>') + '</ul></div>' +
          '<div class="tab-panel" id="tab-work"><ul>' + (workHtml || '<li>Light regular activity recommended.</li>') + '</ul></div>' +
        '</div>' +
      '</div>';

    bindTabs(reportContainer);
    reportContainer.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }

  function bindTabs(scope) {
    scope.querySelectorAll('.tab-btn').forEach(function (btn) {
      btn.addEventListener('click', function () {
        scope.querySelectorAll('.tab-btn').forEach(function (b) { b.classList.remove('active'); });
        scope.querySelectorAll('.tab-panel').forEach(function (p) { p.classList.remove('active'); });
        btn.classList.add('active');
        scope.querySelector('#tab-' + btn.getAttribute('data-tab')).classList.add('active');
      });
    });
  }
  bindTabs(document);

  if (analyzeBtn) {
    analyzeBtn.addEventListener('click', function () {
      if (selected.length === 0) {
        reportContainer.innerHTML = '<div class="msg-alert" style="margin:20px 26px;">⚠ Please select at least one symptom before analyzing.</div>';
        return;
      }
      analyzeBtn.disabled = true;
      analyzeBtn.textContent = 'Analyzing…';
      fetch('/api/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ symptoms: selected })
      }).then(function (r) { return r.json(); })
        .then(function (data) {
          analyzeBtn.disabled = false;
          analyzeBtn.textContent = 'Analyze Symptoms';
          if (data.error) {
            reportContainer.innerHTML = '<div class="msg-alert" style="margin:20px 26px;">⚠ ' + escapeHtml(data.error) + '</div>';
            return;
          }
          renderReport(data);
        }).catch(function () {
          analyzeBtn.disabled = false;
          analyzeBtn.textContent = 'Analyze Symptoms';
          reportContainer.innerHTML = '<div class="msg-alert" style="margin:20px 26px;">⚠ Something went wrong. Please try again.</div>';
        });
    });
  }

  /* ============================ Chatbot ============================ */
  var chatFab = document.getElementById('chatFab');
  var chatPanel = document.getElementById('chatPanel');
  var chatClose = document.getElementById('chatClose');
  var chatBody = document.getElementById('chatBody');
  var chatInput = document.getElementById('chatInput');
  var chatSend = document.getElementById('chatSend');
  var chatQuick = document.getElementById('chatQuick');
  var chatHistory = [];

  function toggleChat() {
    chatPanel.classList.toggle('open');
    if (chatPanel.classList.contains('open')) chatInput.focus();
  }
  if (chatFab) chatFab.addEventListener('click', toggleChat);
  if (chatClose) chatClose.addEventListener('click', toggleChat);

  function addBotMsg(text) {
    var div = document.createElement('div');
    div.className = 'msg bot';
    div.textContent = text;
    chatBody.appendChild(div);
    chatBody.scrollTop = chatBody.scrollHeight;
  }
  function addUserMsg(text) {
    var div = document.createElement('div');
    div.className = 'msg user';
    div.textContent = text;
    chatBody.appendChild(div);
    chatBody.scrollTop = chatBody.scrollHeight;
  }
  function addTyping() {
    var div = document.createElement('div');
    div.className = 'typing';
    div.id = 'typingIndicator';
    div.innerHTML = '<span></span><span></span><span></span>';
    chatBody.appendChild(div);
    chatBody.scrollTop = chatBody.scrollHeight;
  }
  function removeTyping() {
    var t = document.getElementById('typingIndicator');
    if (t) t.remove();
  }
  function addReportMsg(report, matchedSymptoms) {
    var div = document.createElement('div');
    div.className = 'msg report';
    var precHtml = (report.precautions || []).map(function (p) { return '<li>' + escapeHtml(p) + '</li>'; }).join('');
    var medHtml = (report.medications || []).map(function (m) { return '<li>' + escapeHtml(m) + '</li>'; }).join('');
    var dietHtml = (report.diet || []).map(function (d) { return '<li>' + escapeHtml(d) + '</li>'; }).join('');
    var workHtml = (report.workout || []).map(function (w) { return '<li>' + escapeHtml(w) + '</li>'; }).join('');
    var metaLine = matchedSymptoms && matchedSymptoms.length ? 'Matched symptoms: ' + matchedSymptoms.join(', ') : 'Direct disease lookup';

    div.innerHTML =
      '<h5>' + escapeHtml(report.disease) + '</h5>' +
      '<div class="rmeta">' + escapeHtml(metaLine) + '</div>' +
      '<p style="margin:0 0 8px;">' + escapeHtml(report.description || '') + '</p>' +
      '<details open><summary>Precautions</summary><ul>' + (precHtml || '<li>Not listed</li>') + '</ul></details>' +
      '<details><summary>Medications</summary><ul>' + (medHtml || '<li>Not listed</li>') + '</ul></details>' +
      '<details><summary>Diet</summary><ul>' + (dietHtml || '<li>Not listed</li>') + '</ul></details>' +
      '<details><summary>Workout</summary><ul>' + (workHtml || '<li>Not listed</li>') + '</ul></details>';
    chatBody.appendChild(div);
    chatBody.scrollTop = chatBody.scrollHeight;
  }

  function sendChat(text) {
    if (!text || !text.trim()) return;
    addUserMsg(text);
    chatHistory.push({ role: 'user', content: text });
    chatInput.value = '';
    addTyping();
    fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: text, history: chatHistory.slice(-8) })
    }).then(function (r) { return r.json(); })
      .then(function (data) {
        removeTyping();
        if (data.type === 'report') {
          addReportMsg(data.report, data.matched_symptoms);
          chatHistory.push({ role: 'assistant', content: 'Shared a report for ' + data.report.disease });
        } else {
          addBotMsg(data.reply);
          chatHistory.push({ role: 'assistant', content: data.reply });
        }
      }).catch(function () {
        removeTyping();
        addBotMsg('Sorry, I ran into a connection issue. Please try again.');
      });
  }

  if (chatSend) chatSend.addEventListener('click', function () { sendChat(chatInput.value); });
  if (chatInput) chatInput.addEventListener('keydown', function (e) { if (e.key === 'Enter') sendChat(chatInput.value); });
  if (chatQuick) {
    chatQuick.querySelectorAll('button').forEach(function (btn) {
      btn.addEventListener('click', function () { sendChat(btn.getAttribute('data-q')); });
    });
  }

});
