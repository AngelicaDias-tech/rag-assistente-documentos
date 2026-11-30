// Tela do Assistente de Documentos: upload de PDF, lista de documentos e chat com fontes.
const $ = (s) => document.querySelector(s);
const log = $('#log'), form = $('#askForm'), input = $('#q');

const SUGGESTIONS = [
  'Quantos dias de férias eu tenho?',
  'Como peço reembolso de despesas?',
  'Qual o horário de trabalho?',
  'Como acesso a VPN?',
];

function el(tag, cls, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  return e;
}

// ---------- status ----------
async function loadStatus() {
  try {
    const h = await (await fetch('/api/health')).json();
    const s = $('#status');
    s.textContent = h.ai ? `IA ligada · ${h.model}` : 'modo busca (sem chave da IA)';
    s.classList.toggle('ai', h.ai);
  } catch { $('#status').textContent = 'servidor offline'; }
}

// ---------- documentos ----------
async function loadDocs() {
  const docs = await (await fetch('/api/documents')).json();
  const list = $('#docList');
  list.innerHTML = '';
  if (!docs.length) { list.append(el('li', 'doc-empty', 'Nenhum PDF ainda. Envie um para começar.')); return; }
  docs.forEach((d) => {
    const li = el('li');
    const name = el('div', 'name');
    name.append(el('b', '', d.source), el('small', '', `${d.pages} pág. · ${d.chunks} trechos`));
    const del = el('button', '', '×');
    del.title = `Remover ${d.source}`;
    del.setAttribute('aria-label', `Remover ${d.source}`);
    del.onclick = async () => {
      await fetch(`/api/documents/${encodeURIComponent(d.source)}`, { method: 'DELETE' });
      loadDocs(); loadStatus();
    };
    li.append(name, del);
    list.append(li);
  });
}

async function upload(files) {
  const msg = $('#uploadMsg');
  for (const f of files) {
    msg.textContent = `lendo ${f.name}…`;
    const body = new FormData();
    body.append('file', f);
    const res = await fetch('/api/documents', { method: 'POST', body });
    const data = await res.json();
    msg.textContent = res.ok ? `✓ ${data.source}: ${data.pages} pág., ${data.chunks} trechos` : `✗ ${data.detail}`;
  }
  loadDocs(); loadStatus();
}

const drop = $('#drop'), fileInput = $('#fileInput');
fileInput.addEventListener('change', () => upload(fileInput.files));
drop.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); fileInput.click(); } });
['dragenter', 'dragover'].forEach((ev) => drop.addEventListener(ev, (e) => { e.preventDefault(); drop.classList.add('over'); }));
['dragleave', 'drop'].forEach((ev) => drop.addEventListener(ev, (e) => { e.preventDefault(); drop.classList.remove('over'); }));
drop.addEventListener('drop', (e) => upload(e.dataTransfer.files));

// ---------- chat ----------
function addUser(text) { log.append(el('div', 'msg user', text)); log.scrollTop = log.scrollHeight; }

// destaca os [1], [2] da resposta
function renderAnswer(container, text) {
  text.split(/(\[\d+\])/g).forEach((part) => {
    container.append(/^\[\d+\]$/.test(part) ? el('span', 'cite', part) : document.createTextNode(part));
  });
}

function addBot(data) {
  const box = el('div', 'msg bot');
  renderAnswer(box, data.answer);
  if (data.sources.length) {
    const wrap = el('div', 'sources');
    data.sources.forEach((s) => {
      const d = el('details', 'src');
      const sum = el('summary');
      sum.append(el('span', 'n', String(s.number)), el('span', '', `${s.source} · pág. ${s.page}`), el('span', 'score mono', `similaridade ${s.score.toFixed(2)}`));
      d.append(sum, el('p', '', s.text));
      wrap.append(d);
    });
    box.append(wrap);
  }
  box.append(el('div', 'meta mono', `${data.mode === 'ia' ? 'resposta da IA' : 'modo busca'} · ${data.elapsed_ms} ms`));
  log.append(box);
  log.scrollTop = log.scrollHeight;
}

async function ask(question) {
  $('#empty')?.remove();
  addUser(question);
  const typing = el('div', 'msg bot typing');
  typing.innerHTML = '<i></i><i></i><i></i>';
  log.append(typing);
  form.querySelector('button').disabled = true;
  try {
    const res = await fetch('/api/ask', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ question }) });
    const data = await res.json();
    typing.remove();
    if (!res.ok) throw new Error(data.detail?.[0]?.msg || data.detail || 'erro');
    addBot(data);
  } catch (err) {
    typing.remove();
    addBot({ answer: `Não consegui responder agora (${err.message}).`, sources: [], mode: 'erro', elapsed_ms: 0 });
  } finally {
    form.querySelector('button').disabled = false;
    input.focus();
  }
}

form.addEventListener('submit', (e) => {
  e.preventDefault();
  const q = input.value.trim();
  if (q.length < 2) return;
  input.value = '';
  ask(q);
});

const sugg = $('#suggestions');
SUGGESTIONS.forEach((s) => { const b = el('button', 'chip', s); b.type = 'button'; b.onclick = () => ask(s); sugg.append(b); });

loadStatus();
loadDocs();
