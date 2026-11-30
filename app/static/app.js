'use strict';
/* VoiceProof front end. Speech comes from the browser (Web Speech API), so the app needs no
   keys. If the browser cannot listen, typing and the sample buttons run the same flow. */

const T = {
  en: {
    tagline: 'Speak the deal. Keep the proof.', tap: 'Tap and speak the job', listening: 'Listening…',
    thinking: 'Understanding…', typedPh: 'Or type what was agreed. Example: Ravi wiring 4500 rupees advance 1500 Saturday',
    understand: 'Understand', customer: 'Customer', work: 'Work', amount: 'Agreed amount (₹)',
    advance: 'Advance paid (₹)', pending: 'Pending (₹)', deadline: 'Deadline', deadlinePh: 'e.g. Saturday',
    draftTitle: 'Agreement draft', yesSave: 'Yes, save', noChange: 'No, change', hearAgain: 'Hear it again',
    answerBtn: 'Answer', noAdvance: 'No advance', noDeadline: 'No deadline',
    manualHint: 'I could not catch that. Please type it in the box above.',
    askTitle: 'Ask about payments', askPh: 'How much does Ravi owe me?', askHint: 'Try: “How much does Ravi owe me?”, “Ravi paid 1000”, “Total pending”',
    jobs: 'Your jobs', totalPending: 'Total pending', noJobs: 'No jobs yet. Speak your first one above, or load demo data below.',
    waiting: 'Waiting for customer', confirmed: 'Confirmed by customer', disputed: 'Disputed by customer',
    savedTitle: 'Saved. Now send it to your customer', copy: 'Copy link', copied: 'Copied', whatsapp: 'WhatsApp',
    newJob: 'Record another job', workerPh: 'Your name or business (shown to the customer)',
    speakLabel: 'Voice replies', demo: 'Load demo data', modeBasic: 'Basic mode: no AI key set', modeAi: 'AI mode on',
    noMic: 'Voice input needs Chrome or Edge. You can type or use a sample button.',
    insecure: 'The microphone needs https or localhost. You can still type or use a sample button.',
    micBlocked: 'Microphone is blocked. Allow it in the browser address bar, or type instead.',
    noSpeech: 'I did not hear anything. Tap the mic and try again.',
    speechNet: 'Speech recognition could not reach its service. Check the internet connection, or type instead.',
    noDevice: 'No microphone was found.',
    savedSpoken: 'Saved. Send the link to your customer.', sayYesNo: 'Please say yes or no.',
    changePrompt: 'Okay. Tell me what to change.', addPay: 'Add payment (₹)', add: 'Add', open: 'Open customer page',
    agreed: 'Agreed', paidSoFar: 'Paid so far', due: 'Pending', samples: 'Samples:',
    shareMsg: 'Hello {customer}, please confirm our work agreement: {work}, {amount} rupees, advance {advance}, pending {pending}. Confirm here: {link}',
    tabRecord: 'Record', tabJobs: 'Jobs', tabAsk: 'Ask', tabSettings: 'Settings', totalPendingLabel: 'Total Pending Balance',
  },
  ta: {
    tagline: 'பேசுங்கள். ஆதாரம் வைத்திருங்கள்.', tap: 'தொட்டு, வேலையைச் சொல்லுங்கள்', listening: 'கேட்கிறேன்…',
    thinking: 'புரிந்துகொள்கிறேன்…', typedPh: 'அல்லது ஒப்புக்கொண்டதை எழுதுங்கள். உதாரணம்: Ravi wiring 4500 advance 1500 Saturday',
    understand: 'புரிந்துகொள்', customer: 'வாடிக்கையாளர்', work: 'வேலை', amount: 'ஒப்புக்கொண்ட தொகை (₹)',
    advance: 'முன்பணம் (₹)', pending: 'நிலுவை (₹)', deadline: 'கடைசி நாள்', deadlinePh: 'எ.கா. சனிக்கிழமை',
    draftTitle: 'ஒப்பந்த வரைவு', yesSave: 'ஆம், சேமி', noChange: 'இல்லை, மாற்று', hearAgain: 'மீண்டும் கேளுங்கள்',
    answerBtn: 'பதில் சொல்', noAdvance: 'முன்பணம் இல்லை', noDeadline: 'கடைசி நாள் இல்லை',
    manualHint: 'எனக்குப் புரியவில்லை. மேலே உள்ள பெட்டியில் எழுதுங்கள்.',
    askTitle: 'பணம் பற்றி கேளுங்கள்', askPh: 'Ravi எவ்வளவு தர வேண்டும்?', askHint: 'முயற்சிக்கவும்: “Ravi எவ்வளவு தர வேண்டும்?”, “Ravi paid 1000”, “மொத்த நிலுவை”',
    jobs: 'உங்கள் வேலைகள்', totalPending: 'மொத்த நிலுவை', noJobs: 'இன்னும் வேலை இல்லை. மேலே பேசுங்கள் அல்லது கீழே டெமோ தரவை ஏற்றுங்கள்.',
    waiting: 'வாடிக்கையாளர் உறுதிக்காக காத்திருக்கிறது', confirmed: 'வாடிக்கையாளர் உறுதி செய்தார்', disputed: 'வாடிக்கையாளர் மறுத்தார்',
    savedTitle: 'சேமிக்கப்பட்டது. இனி வாடிக்கையாளருக்கு அனுப்புங்கள்', copy: 'இணைப்பை நகலெடு', copied: 'நகலெடுக்கப்பட்டது', whatsapp: 'வாட்ஸ்அப்',
    newJob: 'இன்னொரு வேலை பதிவு செய்', workerPh: 'உங்கள் பெயர் அல்லது கடை (வாடிக்கையாளருக்குத் தெரியும்)',
    speakLabel: 'குரல் பதில்கள்', demo: 'டெமோ தரவை ஏற்று', modeBasic: 'அடிப்படை முறை: AI key இல்லை', modeAi: 'AI முறை இயக்கத்தில்',
    noMic: 'குரல் உள்ளீட்டிற்கு Chrome அல்லது Edge தேவை. எழுதலாம் அல்லது மாதிரி பொத்தானை அழுத்தலாம்.',
    insecure: 'மைக்ரோஃபோனுக்கு https அல்லது localhost தேவை. எழுதலாம்.',
    micBlocked: 'மைக்ரோஃபோன் தடுக்கப்பட்டுள்ளது. உலாவியில் அனுமதியுங்கள் அல்லது எழுதுங்கள்.',
    noSpeech: 'எதுவும் கேட்கவில்லை. மைக்கைத் தொட்டு மீண்டும் முயலுங்கள்.',
    speechNet: 'குரல் அடையாளச் சேவையை அடைய முடியவில்லை. இணையத்தைச் சரிபார்க்கவும் அல்லது எழுதுங்கள்.',
    noDevice: 'மைக்ரோஃபோன் கிடைக்கவில்லை.',
    savedSpoken: 'சேமிக்கப்பட்டது. இணைப்பை வாடிக்கையாளருக்கு அனுப்புங்கள்.', sayYesNo: 'ஆம் அல்லது இல்லை என்று சொல்லுங்கள்.',
    changePrompt: 'சரி. என்ன மாற்ற வேண்டும் என்று சொல்லுங்கள்.', addPay: 'பணம் சேர் (₹)', add: 'சேர்', open: 'வாடிக்கையாளர் பக்கம்',
    agreed: 'ஒப்புக்கொண்டது', paidSoFar: 'இதுவரை செலுத்தியது', due: 'நிலுவை', samples: 'மாதிரிகள்:',
    shareMsg: 'வணக்கம் {customer}, நம் வேலை ஒப்பந்தத்தை உறுதி செய்யவும்: {work}, {amount} ரூபாய், முன்பணம் {advance}, நிலுவை {pending}. இங்கே உறுதி செய்யவும்: {link}',
    tabRecord: 'பதிவு', tabJobs: 'வேலைகள்', tabAsk: 'கேள்', tabSettings: 'அமைப்புகள்', totalPendingLabel: 'மொத்த நிலுவை தொகை',
  },
  hi: {
    tagline: 'बोलिए। सबूत रखिए।', tap: 'दबाकर काम बताइए', listening: 'सुन रहा हूँ…',
    thinking: 'समझ रहा हूँ…', typedPh: 'या लिखिए कि क्या तय हुआ। जैसे: Suresh paint 4500 advance 2000 Monday',
    understand: 'समझो', customer: 'ग्राहक', work: 'काम', amount: 'तय रकम (₹)',
    advance: 'एडवांस (₹)', pending: 'बाकी (₹)', deadline: 'आख़िरी तारीख़', deadlinePh: 'जैसे शनिवार',
    draftTitle: 'समझौते का मसौदा', yesSave: 'हाँ, सेव करो', noChange: 'नहीं, बदलो', hearAgain: 'फिर सुनिए',
    answerBtn: 'जवाब दो', noAdvance: 'कोई एडवांस नहीं', noDeadline: 'कोई तारीख़ नहीं',
    manualHint: 'मैं समझ नहीं पाया। ऊपर के बॉक्स में लिख दीजिए।',
    askTitle: 'पैसों के बारे में पूछिए', askPh: 'Ravi का कितना बाकी है?', askHint: 'कोशिश कीजिए: “Ravi का कितना बाकी है?”, “Ravi paid 1000”, “कुल बाकी”',
    jobs: 'आपके काम', totalPending: 'कुल बाकी', noJobs: 'अभी कोई काम नहीं। ऊपर बोलिए या नीचे डेमो डेटा लोड कीजिए।',
    waiting: 'ग्राहक की पुष्टि का इंतज़ार', confirmed: 'ग्राहक ने पुष्टि की', disputed: 'ग्राहक ने आपत्ति की',
    savedTitle: 'सेव हो गया। अब ग्राहक को भेजिए', copy: 'लिंक कॉपी करें', copied: 'कॉपी हो गया', whatsapp: 'व्हाट्सऐप',
    newJob: 'एक और काम दर्ज करें', workerPh: 'आपका नाम या दुकान (ग्राहक को दिखेगा)',
    speakLabel: 'आवाज़ में जवाब', demo: 'डेमो डेटा लोड करें', modeBasic: 'बेसिक मोड: AI key नहीं है', modeAi: 'AI मोड चालू',
    noMic: 'आवाज़ के लिए Chrome या Edge चाहिए। आप लिख सकते हैं या सैंपल बटन दबा सकते हैं।',
    insecure: 'माइक के लिए https या localhost चाहिए। आप लिख सकते हैं।',
    micBlocked: 'माइक बंद है। ब्राउज़र में अनुमति दीजिए या लिखिए।',
    noSpeech: 'कुछ सुनाई नहीं दिया। माइक दबाकर फिर कोशिश कीजिए।',
    speechNet: 'आवाज़ पहचान सेवा तक नहीं पहुँच सका। इंटरनेट जाँचिए या लिखिए।',
    noDevice: 'माइक नहीं मिला।',
    savedSpoken: 'सेव हो गया। लिंक ग्राहक को भेजिए।', sayYesNo: 'हाँ या नहीं बोलिए।',
    changePrompt: 'ठीक है। क्या बदलना है, बताइए।', addPay: 'पैसे जोड़ें (₹)', add: 'जोड़ें', open: 'ग्राहक का पेज',
    agreed: 'तय', paidSoFar: 'अब तक मिला', due: 'बाकी', samples: 'सैंपल:',
    shareMsg: 'नमस्ते {customer}, कृपया हमारे काम के समझौते की पुष्टि करें: {work}, {amount} रुपये, एडवांस {advance}, बाकी {pending}. यहाँ पुष्टि करें: {link}',
    tabRecord: 'दर्ज करें', tabJobs: 'काम सूची', tabAsk: 'पूछें', tabSettings: 'सेटिंग्स', totalPendingLabel: 'कुल बाकी रकम',
  },
};
const LANGS = { en: { code: 'en-IN', label: 'English' }, ta: { code: 'ta-IN', label: 'தமிழ்' }, hi: { code: 'hi-IN', label: 'हिन्दी' } };
const SAMPLES = [
  ['Tamil + English', 'Ravi veetla wiring work 4500 rupees, advance 1500 kuduthutaru. Saturday work mudikkanum.'],
  ['Hindi + English', 'Suresh ke ghar paint ka kaam, saadhe chaar hazaar rupaye, do hazaar advance diya, Monday tak khatam karna hai.'],
  ['English', "Plumbing work at Anita's house, three thousand two hundred rupees, no advance, finish by tomorrow."],
  ['Number words', 'Murugan veetu AC service, naalu aayiram anju nooru rupees, aayiram advance'],
  ['Missing details', 'Karthik bike service 1200 rupees'],
];
const YES = /\b(yes|yeah|yep|correct|right|ok|okay|sure|aamam|aam|sari|seri|haan|han|ha|haa|theek|thik|sahi|bilkul)\b|ஆம்|ஆமாம்|சரி|हाँ|हां|ठीक|सही/i;
const NO = /\b(no|nope|nahi|nahin|illa|illai|galat|wrong|change)\b|இல்லை|இல்ல|नहीं|नही|गलत/i;

const $ = (s, el = document) => el.querySelector(s);
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const inr = (n) => Number(n || 0).toLocaleString('en-IN');
const emptyDraft = () => ({ customer: null, work: null, amount: null, advance: null, pending: null, deadline_text: null, deadline_date: null, notes: null, language: null, asked: {} });
function load(key, fallback) { try { const v = localStorage.getItem(key); return v === null ? fallback : JSON.parse(v); } catch { return fallback; } }
function save(key, val) { try { localStorage.setItem(key, JSON.stringify(val)); } catch { /* private mode: fine */ } }

const S = {
  lang: load('vp_lang', 'ta'), worker: load('vp_worker', ''), ids: load('vp_ids', []), speak: load('vp_speak', true),
  draft: emptyDraft(), reply: null, stage: 'idle', listening: null, flow: 0, records: [], open: null,
  saved: null, mode: 'basic', transcript: '',
};
const t = (key, lang = S.lang) => (T[lang] && T[lang][key]) || T.en[key];

// ---------------------------------------------------------------- API
async function api(path, body) {
  const res = await fetch(path, body === undefined ? {} : { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
  if (!res.ok) {
    let msg = res.statusText;
    try { const j = await res.json(); msg = typeof j.detail === 'string' ? j.detail : 'Please check the details and try again.'; } catch { /* keep statusText */ }
    throw new Error(msg);
  }
  return res.json();
}

// ---------------------------------------------------------------- speech
const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
let recognizer = null;
const canListen = () => Boolean(SR) && window.isSecureContext;

function stopAll() {
  try { if (recognizer) recognizer.abort(); } catch { /* already stopped */ }
  recognizer = null;
  try { window.speechSynthesis && speechSynthesis.cancel(); } catch { /* no TTS */ }
  S.listening = null;
}

function listen(onInterim) {
  return new Promise((resolve) => {
    if (!canListen()) { resolve({ text: '', error: SR ? 'insecure' : 'unsupported' }); return; }
    const r = new SR();
    recognizer = r;
    r.lang = LANGS[S.lang].code; r.interimResults = true; r.maxAlternatives = 1; r.continuous = false;
    let finalText = '', interim = '', done = false;
    const finish = (error) => {
      if (done) return; done = true;
      if (recognizer === r) recognizer = null;
      resolve({ text: (finalText || interim).trim(), error: error || null });
    };
    r.onresult = (e) => {
      interim = '';
      for (let i = e.resultIndex; i < e.results.length; i++) {
        const txt = e.results[i][0].transcript;
        if (e.results[i].isFinal) finalText += txt + ' '; else interim += txt;
      }
      onInterim && onInterim((finalText + interim).trim());
    };
    r.onerror = (e) => finish(e.error);
    r.onend = () => finish(null);
    try { r.start(); } catch { finish('start-failed'); }
  });
}

function speak(text, lang) {
  return new Promise((resolve) => {
    if (!S.speak || !('speechSynthesis' in window) || !text) { resolve(); return; }
    try {
      speechSynthesis.cancel();
      const u = new SpeechSynthesisUtterance(text);
      u.lang = (LANGS[lang] || LANGS.en).code; u.rate = 0.95;
      const voices = speechSynthesis.getVoices();
      const v = voices.find((x) => x.lang.replace('_', '-').toLowerCase() === u.lang.toLowerCase()) || voices.find((x) => x.lang.toLowerCase().startsWith(lang));
      if (v) u.voice = v;
      const guard = setTimeout(resolve, 4000 + text.length * 90);   // some browsers never fire onend
      u.onend = u.onerror = () => { clearTimeout(guard); resolve(); };
      speechSynthesis.speak(u);
    } catch { resolve(); }
  });
}

function notice(msg) {
  const el = $('#notice');
  el.textContent = msg || ''; el.hidden = !msg;
}
function explain(error) {
  const map = { 'not-allowed': 'micBlocked', 'service-not-allowed': 'micBlocked', 'no-speech': 'noSpeech', network: 'speechNet', 'audio-capture': 'noDevice', unsupported: 'noMic', insecure: 'insecure' };
  if (map[error]) notice(t(map[error])); else if (error && error !== 'aborted') notice(t('noSpeech'));
}

// ---------------------------------------------------------------- flows
function setListening(kind) { S.listening = kind; renderMic(); }

async function startJob() {
  if (S.listening) { S.flow++; stopAll(); renderMic(); return; }
  const id = ++S.flow;
  stopAll(); notice('');
  S.draft = emptyDraft(); S.reply = null; S.saved = null; S.stage = 'idle'; render();
  setListening('job');
  const res = await listen((txt) => { $('#typed').value = txt; S.transcript = txt; });
  if (id !== S.flow) return;
  setListening(null);
  if (!res.text) { explain(res.error); return; }
  $('#typed').value = res.text; S.transcript = res.text;
  await processText(res.text, null, id, { listen: true });
}

async function understandTyped() {
  const text = $('#typed').value.trim();
  if (!text) return;
  const id = ++S.flow;
  stopAll(); notice('');
  S.draft = emptyDraft(); S.reply = null; S.saved = null; S.transcript = text;
  await processText(text, null, id, { listen: false });
}

async function processText(text, asking, id, opts = {}) {
  S.stage = 'thinking'; renderMic();
  let r;
  try { r = await api('/api/parse', { text, asking, draft: S.draft, lang_hint: S.lang }); }
  catch (e) { notice(e.message); S.stage = 'idle'; render(); return; }
  if (id !== S.flow) return;
  S.reply = r; S.draft = r.draft; S.mode = r.mode;
  S.stage = r.ready ? 'confirming' : (r.question && r.question.manual ? 'manual' : 'asking');
  render();
  if (opts.listen !== undefined) await converse(r, id, opts);   // field edits pass {} and stay silent
}

async function converse(r, id, opts) {
  const lang = r.language;
  if (r.ready) {
    await speak(r.readback, lang);
    if (id !== S.flow || !opts.listen || !canListen()) return;
    for (let tries = 0; tries < 2; tries++) {
      await sleep(250);
      if (id !== S.flow) return;
      setListening('answer');
      const res = await listen();
      setListening(null);
      if (id !== S.flow) return;
      if (NO.test(res.text)) return startChange(id, lang);
      if (YES.test(res.text)) return saveRecord(id);
      if (tries === 0) { await speak(t('sayYesNo', lang), lang); if (id !== S.flow) return; }
    }
    return;
  }
  if (r.question && !r.question.manual) {
    await speak(r.question.text, lang);
    if (id !== S.flow || !opts.listen || !canListen()) return;
    await sleep(250);
    if (id !== S.flow) return;
    setListening('answer');
    const res = await listen();
    setListening(null);
    if (id !== S.flow) return;
    if (res.text) return processText(res.text, r.question.field, id, { listen: true });
    explain(res.error);
  }
}

async function answerNow() {            // the "Answer" button next to a question
  if (!S.reply || !S.reply.question) return;
  const id = ++S.flow;
  stopAll(); notice('');
  const field = S.reply.question.field;
  setListening('answer');
  const res = await listen();
  setListening(null);
  if (id !== S.flow) return;
  if (!res.text) { explain(res.error); return; }
  await processText(res.text, field, id, { listen: true });
}

async function startChange(id, lang) {
  await speak(t('changePrompt', lang), lang);
  if (id !== S.flow || !canListen()) return;
  await sleep(250);
  setListening('answer');
  const res = await listen();
  setListening(null);
  if (id !== S.flow) return;
  if (res.text) await processText(res.text, null, id, { listen: true });
}

async function hearAgain() {
  if (!S.reply) return;
  const id = ++S.flow;
  stopAll();
  await speak(S.reply.readback || (S.reply.question && S.reply.question.text), S.reply.language);
  void id;
}

async function editField(field, value) {
  const id = ++S.flow;
  stopAll();
  const d = S.draft;
  value = value.trim();
  try {
    if (field === 'customer' || field === 'work') d[field] = value || null;
    else if (field === 'amount' || field === 'advance') {
      const n = value === '' ? null : Math.max(0, Math.round(Number(value)));
      d[field] = Number.isFinite(n) ? n : null; d.pending = null;
    } else if (field === 'deadline') {
      d.deadline_text = null; d.deadline_date = null;
      if (value) {
        const r = await api('/api/parse', { text: value, asking: 'deadline', draft: d, lang_hint: S.lang });
        Object.assign(d, r.draft);
        if (d.deadline_text === null) d.deadline_text = value;      // free text such as "end of month"
      }
    }
    await processText('', null, id, {});
  } catch (e) { notice(e.message); }
}

async function skipOptional(field) {
  const id = ++S.flow;
  stopAll();
  if (field === 'advance') { S.draft.advance = 0; S.draft.pending = null; }
  if (field === 'deadline') { S.draft.deadline_text = ''; S.draft.deadline_date = null; }
  await processText('', null, id, {});
}

async function saveRecord(id) {
  const d = S.draft;
  if (S.stage === 'saving') return;
  S.stage = 'saving'; render();
  try {
    const rec = await api('/api/records', {
      customer: d.customer, work: d.work, amount: d.amount, advance: d.advance || 0,
      deadline_text: d.deadline_text || null, deadline_date: d.deadline_date, notes: d.notes,
      language: S.reply ? S.reply.language : S.lang, worker_name: S.worker || null, transcript: S.transcript || null,
    });
    S.ids.unshift(rec.id); save('vp_ids', S.ids);
    S.saved = rec; S.draft = emptyDraft(); S.reply = null; S.stage = 'saved'; S.transcript = '';
    $('#typed').value = '';
    await refreshRecords();
    render();
    speak(t('savedSpoken', rec.language), rec.language);
  } catch (e) { S.stage = 'confirming'; notice(e.message); render(); }
  void id;
}

// ---------------------------------------------------------------- ask about payments
async function ask(text) {
  text = text.trim();
  if (!text) return;
  try {
    const r = await api('/api/ask', { text, ids: S.ids, lang_hint: S.lang });
    $('#askAnswer').textContent = r.answer;
    if (r.intent === 'payment') await refreshRecords();
    speak(r.answer, r.language);
  } catch (e) { notice(e.message); }
}
async function askVoice() {
  if (S.listening) { S.flow++; stopAll(); renderMic(); return; }
  const id = ++S.flow;
  stopAll(); notice('');
  setListening('ask');
  const res = await listen((txt) => { $('#askText').value = txt; });
  if (id !== S.flow) return;
  setListening(null);
  if (!res.text) { explain(res.error); return; }
  $('#askText').value = res.text;
  await ask(res.text);
}

// ---------------------------------------------------------------- records
async function refreshRecords() {
  if (!S.ids.length) { S.records = []; renderRecords(); return; }
  try {
    S.records = await api('/api/records/lookup', { ids: S.ids });
    const alive = new Set(S.records.map((r) => r.id));
    S.ids = S.ids.filter((i) => alive.has(i)); save('vp_ids', S.ids);
  } catch (e) { notice(e.message); }
  renderRecords();
}
const linkFor = (rec) => `${location.origin}/c/${rec.id}`;
function shareText(rec) {
  return t('shareMsg', rec.language).replace('{customer}', rec.customer).replace('{work}', rec.work)
    .replace('{amount}', inr(rec.amount)).replace('{advance}', inr(rec.advance)).replace('{pending}', inr(rec.pending)).replace('{link}', linkFor(rec));
}
async function copyLink(rec, btn) {
  try { await navigator.clipboard.writeText(linkFor(rec)); btn.textContent = t('copied'); }
  catch { window.prompt(t('copy'), linkFor(rec)); }
}

// ---------------------------------------------------------------- rendering
function renderMic() {
  const mic = $('#mic'), label = $('#micLabel');
  const busy = S.stage === 'thinking';
  mic.dataset.state = S.listening === 'job' || S.listening === 'answer' ? 'listening' : 'idle';
  mic.textContent = S.listening === 'job' || S.listening === 'answer' ? '⏹' : '🎤';
  mic.setAttribute('aria-label', t('tap'));
  label.textContent = S.listening ? t('listening') : busy ? t('thinking') : t('tap');
  $('#askMic').textContent = S.listening === 'ask' ? '⏹' : '🎤';
}

function fieldHtml(key, label, value, opts = {}) {
  const missing = opts.missing ? ' missing' : '';
  return `<div class="field${missing}${opts.wide ? ' wide' : ''}"><label for="f_${key}">${esc(label)}</label>` +
    `<input id="f_${key}" data-field="${key}" type="${opts.type || 'text'}" ${opts.type === 'number' ? 'inputmode="numeric" min="0"' : ''} value="${esc(value ?? '')}" placeholder="${esc(opts.ph || '')}" autocomplete="off"></div>`;
}

function renderDraft() {
  const el = $('#draft'), r = S.reply;
  if (!r || S.stage === 'saved') { el.innerHTML = ''; return; }
  const d = S.draft, q = r.question;
  const known = (f) => (f === 'deadline' ? d.deadline_text !== null || d.deadline_date : f === 'advance' ? d.advance !== null : Boolean(d[f]));
  const deadlineValue = r.deadline_display || d.deadline_text || '';
  let html = `<div class="card draft"><h2>${esc(t('draftTitle'))}</h2><div class="grid">` +
    fieldHtml('customer', t('customer'), d.customer, { missing: !known('customer') }) +
    fieldHtml('work', t('work'), d.work, { missing: !known('work') }) +
    fieldHtml('amount', t('amount'), d.amount, { type: 'number', missing: !known('amount') }) +
    fieldHtml('advance', t('advance'), d.advance, { type: 'number', missing: !known('advance') }) +
    `<div class="field"><label>${esc(t('pending'))}</label><div class="computed">${d.pending === null ? '—' : '₹' + inr(d.pending)}</div></div>` +
    fieldHtml('deadline', t('deadline'), deadlineValue, { missing: !known('deadline'), ph: t('deadlinePh') }) +
    '</div>';
  for (const w of r.warnings) html += `<div class="warn" role="alert">⚠ ${esc(w.text)}</div>`;
  if (r.ready) {
    html += `<div class="confirm"><p class="readback">${esc(r.readback)}</p><div class="row">` +
      `<button class="btn ok" data-act="save" ${S.stage === 'saving' ? 'disabled' : ''}>✔ ${esc(t('yesSave'))}</button>` +
      `<button class="btn alt" data-act="change">${esc(t('noChange'))}</button>` +
      `<button class="btn alt small" data-act="again">🔊 ${esc(t('hearAgain'))}</button></div></div>`;
  } else if (q) {
    html += `<div class="qbox"><div class="q">${esc(q.text)}</div><div class="row">` +
      (q.manual ? `<span class="hint">${esc(t('manualHint'))}</span>` : `<button class="btn" data-act="answer">🎤 ${esc(t('answerBtn'))}</button>`) +
      `<button class="btn alt small" data-act="again">🔊 ${esc(t('hearAgain'))}</button>` +
      (q.optional ? `<button class="btn alt small" data-act="skip" data-field="${q.field}">${esc(t(q.field === 'advance' ? 'noAdvance' : 'noDeadline'))}</button>` : '') +
      '</div></div>';
  }
  el.innerHTML = html + '</div>';
}

function renderSaved() {
  const el = $('#saved'), rec = S.saved;
  if (!rec || S.stage !== 'saved') { el.innerHTML = ''; return; }
  const wa = 'https://wa.me/?text=' + encodeURIComponent(shareText(rec));
  el.innerHTML = `<div class="card" style="border: 2px solid var(--ok); background: var(--card)">` +
    `<h2 style="color:var(--ok);margin-bottom:8px">✅ ${esc(t('savedTitle'))}</h2>` +
    `<p style="font-size:16px;margin-bottom:8px"><strong>${esc(rec.customer)}</strong> · ${esc(rec.work)} · ₹${inr(rec.amount)} · <span style="font-weight:700;color:var(--accent)">${esc(t('due'))} ₹${inr(rec.pending)}</span></p>` +
    `<div class="link" style="margin:12px 0">${esc(linkFor(rec))}</div><div class="row">` +
    `<a class="btn wa-btn" style="text-decoration:none;display:inline-flex;align-items:center" href="${esc(wa)}" target="_blank" rel="noopener">📱 ${esc(t('whatsapp'))}</a>` +
    `<button class="btn alt" data-act="copy" data-id="${rec.id}">📋 ${esc(t('copy'))}</button>` +
    `<button class="btn alt" data-act="new">+ ${esc(t('newJob'))}</button></div></div>`;
}

function renderRecords() {
  const el = $('#records'), recs = S.records;
  const total = recs.reduce((a, r) => a + r.pending, 0);
  $('#totalPending').textContent = recs.length ? '₹' + inr(total) : '';
  if (!recs.length) { el.innerHTML = `<p class="empty">${esc(t('noJobs'))}</p>`; return; }
  el.innerHTML = recs.map((r) => {
    const open = S.open === r.id;
    const dl = r.deadline_date ? new Date(r.deadline_date + 'T00:00:00').toLocaleDateString(LANGS[S.lang].code, { weekday: 'short', day: 'numeric', month: 'short' }) : (r.deadline_text || '');
    let body = '';
    if (open) {
      const pays = (r.payments || []).map((p) => `+₹${inr(p.amount)}`).join(', ');
      body = `<div class="rec-body"><div class="hint">${esc(t('agreed'))} ₹${inr(r.amount)} · ${esc(t('advance'))} ₹${inr(r.advance)}${pays ? ' · ' + esc(pays) : ''} · ${esc(t('paidSoFar'))} ₹${inr(r.paid_total)}</div>` +
        `<div class="row" style="margin:0"><a class="btn small" style="text-decoration:none;display:inline-flex;align-items:center" target="_blank" rel="noopener" href="https://wa.me/?text=${encodeURIComponent(shareText(r))}">${esc(t('whatsapp'))}</a>` +
        `<button class="btn alt small" data-act="copy" data-id="${r.id}">${esc(t('copy'))}</button>` +
        `<a class="btn alt small" style="text-decoration:none;display:inline-flex;align-items:center" target="_blank" rel="noopener" href="${esc(linkFor(r))}">${esc(t('open'))}</a></div>` +
        `<div class="row" style="margin:0"><input type="number" min="1" inputmode="numeric" placeholder="${esc(t('addPay'))}" data-pay="${r.id}" aria-label="${esc(t('addPay'))}"><button class="btn small" data-act="pay" data-id="${r.id}">${esc(t('add'))}</button></div></div>`;
    }
    return `<div class="rec"><button class="rec-head" data-act="toggle" data-id="${r.id}" aria-expanded="${open}">` +
      `<span><span class="rec-name">${esc(r.customer)}</span><span class="rec-sub"> · ${esc(r.work)}${dl ? ' · ' + esc(dl) : ''}</span><br><span class="badge ${esc(r.status)}">${esc(t(r.status))}</span></span>` +
      `<span class="rec-pend">₹${inr(r.pending)}<small>${esc(t('due'))}</small></span></button>${body}</div>`;
  }).join('');
}

function renderMode() {
  $('#modeBadge').textContent = S.mode === 'ai' ? t('modeAi') : t('modeBasic');
}

function render() { renderMic(); renderDraft(); renderSaved(); renderRecords(); renderMode(); }

function switchTab(targetTabId) {
  document.querySelectorAll('.tab-btn').forEach((btn) => {
    const active = btn.dataset.tab === targetTabId;
    btn.classList.toggle('active', active);
    btn.setAttribute('aria-selected', active);
  });
  document.querySelectorAll('.tab-panel').forEach((panel) => {
    panel.classList.toggle('active', panel.id === targetTabId);
  });
}

function applyLang() {
  document.documentElement.lang = S.lang;
  $('#tagline').textContent = t('tagline');
  $('#typed').placeholder = t('typedPh');
  $('#understand').textContent = t('understand');
  $('#askTitle').textContent = t('askTitle');
  $('#askText').placeholder = t('askPh');
  $('#askHint').textContent = t('askHint');
  $('#jobsTitle').textContent = t('jobs');
  $('#workerName').placeholder = t('workerPh');
  $('#speakLabel').textContent = t('speakLabel');
  $('#demo').textContent = t('demo');
  const tr = $('#tabLabelRecord'); if (tr) tr.textContent = t('tabRecord');
  const tj = $('#tabLabelJobs'); if (tj) tj.textContent = t('tabJobs');
  const ta = $('#tabLabelAsk'); if (ta) ta.textContent = t('tabAsk');
  const ts = $('#tabLabelSettings'); if (ts) ts.textContent = t('tabSettings');
  const tpl = $('#totalPendingLabel'); if (tpl) tpl.textContent = t('totalPendingLabel');
  $('#langs').innerHTML = Object.entries(LANGS).map(([k, v]) => `<button type="button" data-lang="${k}" aria-pressed="${k === S.lang}">${esc(v.label)}</button>`).join('');
  $('#samples').innerHTML = SAMPLES.map(([label], i) => `<button type="button" class="chip" data-sample="${i}">${esc(label)}</button>`).join('');
  render();
}

// ---------------------------------------------------------------- wiring
document.querySelectorAll('.tab-btn').forEach((btn) => {
  btn.addEventListener('click', () => switchTab(btn.dataset.tab));
});

document.addEventListener('click', async (e) => {
  const lang = e.target.closest('[data-lang]');
  if (lang) { S.lang = lang.dataset.lang; save('vp_lang', S.lang); applyLang(); return; }
  const sample = e.target.closest('[data-sample]');
  if (sample) { $('#typed').value = SAMPLES[Number(sample.dataset.sample)][1]; await understandTyped(); return; }
  const btn = e.target.closest('[data-act]');
  if (!btn) return;
  const act = btn.dataset.act;
  if (act === 'save') saveRecord(S.flow);
  else if (act === 'switch-record') switchTab('tab-record');
  else if (act === 'change') { const id = ++S.flow; stopAll(); startChange(id, S.reply ? S.reply.language : S.lang); }
  else if (act === 'again') hearAgain();
  else if (act === 'answer') answerNow();
  else if (act === 'skip') skipOptional(btn.dataset.field);
  else if (act === 'new') { S.saved = null; S.stage = 'idle'; render(); switchTab('tab-record'); window.scrollTo({ top: 0, behavior: 'smooth' }); }
  else if (act === 'toggle') { S.open = S.open === btn.dataset.id ? null : btn.dataset.id; renderRecords(); }
  else if (act === 'copy') copyLink(S.records.find((r) => r.id === btn.dataset.id) || S.saved, btn);
  else if (act === 'pay') {
    const input = $(`[data-pay="${btn.dataset.id}"]`), amount = Math.round(Number(input.value));
    if (amount > 0) { try { await api(`/api/records/${btn.dataset.id}/payments`, { amount }); await refreshRecords(); } catch (err) { notice(err.message); } }
  }
});
document.addEventListener('change', (e) => {
  const f = e.target.closest('#draft [data-field]');
  if (f) editField(f.dataset.field, f.value);
});
$('#mic').addEventListener('click', startJob);
$('#understand').addEventListener('click', understandTyped);
$('#typed').addEventListener('keydown', (e) => { if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) understandTyped(); });
$('#askMic').addEventListener('click', askVoice);
$('#askGo').addEventListener('click', () => ask($('#askText').value));
$('#askText').addEventListener('keydown', (e) => { if (e.key === 'Enter') ask(e.target.value); });
$('#workerName').value = S.worker;
$('#workerName').addEventListener('input', (e) => { S.worker = e.target.value; save('vp_worker', S.worker); });
$('#speakToggle').checked = S.speak;
$('#speakToggle').addEventListener('change', (e) => { S.speak = e.target.checked; save('vp_speak', S.speak); if (!S.speak) stopAll(); });
$('#demo').addEventListener('click', async () => {
  try {
    const demoBtn = $('#demo');
    demoBtn.disabled = true;
    demoBtn.textContent = 'Loading…';
    const recs = await api('/api/demo', {});
    S.ids.unshift(...recs.map((r) => r.id));
    save('vp_ids', S.ids);
    await refreshRecords();
    demoBtn.textContent = '✔ Loaded!';
    setTimeout(() => {
      demoBtn.disabled = false;
      demoBtn.textContent = t('demo');
      switchTab('tab-jobs');
    }, 700);
  } catch (e) {
    notice(e.message);
    $('#demo').disabled = false;
    $('#demo').textContent = t('demo');
  }
});

(async function init() {
  applyLang();
  if (!SR) notice(t('noMic')); else if (!window.isSecureContext) notice(t('insecure'));
  try { S.mode = (await api('/api/config')).mode; } catch { /* keep basic */ }
  renderMode();
  await refreshRecords();
  if ('speechSynthesis' in window) speechSynthesis.getVoices();   // warm up the voice list
})();
