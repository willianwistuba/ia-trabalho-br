// ==UserScript==
// @name         Zenodo Envio com Um Toque (Exposição à IA e emprego no Brasil)
// @namespace    ia-trabalho-br
// @version      1.1.0
// @description  Cria o rascunho completo do preprint sobre exposição à IA generativa e emprego no Brasil no Zenodo (metadados nos 5 idiomas, 5 PDFs do artigo, protocolo e material suplementar, conferidos por SHA-256) com um toque e publica com um segundo toque. Usa a sua sessão logada; não precisa de token.
// @match        https://zenodo.org/*
// @run-at       document-idle
// @grant        GM_xmlhttpRequest
// @connect      raw.githubusercontent.com
// @updateURL    https://raw.githubusercontent.com/willianwistuba/ia-trabalho-br/main/zenodo/iatb-zenodo.user.js
// @downloadURL  https://raw.githubusercontent.com/willianwistuba/ia-trabalho-br/main/zenodo/iatb-zenodo.user.js
// ==/UserScript==

(function () {
  'use strict';

  // =================================================================
  // 1. CONFIGURAÇÃO PADRÃO (editável no painel, em "Ajustes")
  // =================================================================
  const INDEX = 'https://raw.githubusercontent.com/willianwistuba/ia-trabalho-br/main/zenodo/iatb.json';
  const CFG_KEY = 'iatb_cfg_v2';           // chave própria (v2: tipo padrão passou a preprint; ajustes antigos não valem)
  const DEFAULTS = {
    mainLang: 'en',                         // idioma principal: título, resumo e palavras-chave
    givenName: 'Willian',
    familyName: 'Wistuba Melo da Cunha',
    orcid: '0009-0008-2875-6607',
    affiliation: '',                        // sem vínculo institucional: vai sem afiliação
    resourceType: 'publication-preprint',
    license: 'cc-by-4.0',
    version: 'v1',
    allKeywords: false,
    publishDirect: false,
  };
  const LANG_NAME = { pt: 'Português', en: 'English', es: 'Español', de: 'Deutsch', fr: 'Français' };
  const SERIES_LINE = {
    pt: 'Versões em português, inglês, espanhol, alemão e francês. Código, dados derivados e protocolo congelado:',
    en: 'Available in Portuguese, English, Spanish, German and French. Code, derived data and frozen protocol:',
    es: 'Versiones en portugués, inglés, español, alemán y francés. Código, datos derivados y protocolo congelado:',
    de: 'Fassungen auf Portugiesisch, Englisch, Spanisch, Deutsch und Französisch. Code, abgeleitete Daten und eingefrorenes Protokoll:',
    fr: 'Versions en portugais, anglais, espagnol, allemand et français. Code, données dérivées et protocole figé :',
  };

  let cfg = Object.assign({}, DEFAULTS, load(CFG_KEY, {}));
  function load(k, d) { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch (e) { return d; } }
  function saveCfg() { try { localStorage.setItem(CFG_KEY, JSON.stringify(cfg)); } catch (e) { /* ignora */ } }

  // =================================================================
  // 2. ACESSO À API DO ZENODO (mesma forma que o formulário usa)
  // =================================================================
  function csrf() {
    const m = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
    return m ? decodeURIComponent(m[1]) : '';
  }

  async function api(method, path, body, opts = {}) {
    const headers = { Accept: 'application/vnd.inveniordm.v1+json', 'X-CSRFToken': csrf() };
    let payload;
    if (opts.binary) { headers['Content-Type'] = 'application/octet-stream'; payload = body; }
    else if (body !== undefined) { headers['Content-Type'] = 'application/json'; payload = JSON.stringify(body); }
    const r = await fetch(path, { method, headers, body: payload, credentials: 'same-origin' });
    const txt = await r.text();
    let j = null;
    try { j = txt ? JSON.parse(txt) : null; } catch (e) { /* resposta não JSON */ }
    if (!r.ok) {
      const msg = j && (j.message || (j.errors && JSON.stringify(j.errors))) || txt.slice(0, 300);
      throw new Error(`${method} ${path.split('?')[0]} respondeu ${r.status}: ${msg}`);
    }
    return j;
  }

  // O Zenodo bloqueia (CSP) downloads de outros domínios feitos pela página;
  // o canal do Tampermonkey (GM_xmlhttpRequest) não passa pela CSP.
  function getRemote(url, asBinary) {
    return new Promise((resolve, reject) => {
      GM_xmlhttpRequest({
        method: 'GET', url,
        responseType: asBinary ? 'arraybuffer' : 'text',
        headers: { 'Cache-Control': 'no-cache' },
        onload: (r) => {
          if (r.status < 200 || r.status >= 300) return reject(new Error(`Não consegui baixar ${url} (status ${r.status}).`));
          if (asBinary) return resolve(r.response);
          try { resolve(JSON.parse(r.responseText)); } catch (e) { reject(new Error(`Resposta inválida de ${url}.`)); }
        },
        onerror: () => reject(new Error(`Falha de rede ao baixar ${url}. Confirme que o Tampermonkey pode acessar raw.githubusercontent.com.`)),
        ontimeout: () => reject(new Error(`Tempo esgotado ao baixar ${url}.`)),
        timeout: 90000,
      });
    });
  }

  async function sha256hex(buf) {
    const h = await crypto.subtle.digest('SHA-256', buf);
    return [...new Uint8Array(h)].map((b) => b.toString(16).padStart(2, '0')).join('');
  }

  // Baixa os PDFs fixados no commit do índice e confere cada um pelo SHA-256
  async function fetchPdfs(note) {
    const bins = {};
    for (const l of langsOf(note)) {
      const L = note.langs[l];
      const buf = await getRemote(L.pdf, true);
      const h = await sha256hex(buf);
      if (h !== L.sha256) throw new Error(`O PDF ${l.toUpperCase()} baixado não confere com o índice (SHA-256 diferente). Gere o índice de novo.`);
      bins[l] = buf;
      say(`   ${fileKey(note, l)} baixado e conferido (${Math.round(buf.byteLength / 1024)} KB)`);
    }
    for (const x of extrasOf(note)) {
      const buf = await getRemote(x.url, true);
      if ((await sha256hex(buf)) !== x.sha256) throw new Error(`O arquivo ${x.key} baixado não confere com o índice (SHA-256 diferente). Gere o índice de novo.`);
      bins['extra:' + x.key] = buf;
      say(`   ${x.key} baixado e conferido (${Math.round(buf.byteLength / 1024)} KB)`);
    }
    return bins;
  }

  // =================================================================
  // 3. MONTAGEM DOS METADADOS
  // =================================================================
  const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  const today = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };
  const langsOf = (note) => INDEX_DATA.langs_order.filter((l) => note.langs[l]);
  const fileKey = (note, l) => `${note.slug}_${l.toUpperCase()}.pdf`;
  const extrasOf = (note) => note.extras || [];
  const main = (note) => (note.langs[cfg.mainLang] ? cfg.mainLang : langsOf(note)[0]);
  const others = (note) => langsOf(note).filter((l) => l !== main(note));

  function descr(note, l) {
    const repo = INDEX_DATA.repo;
    return `<p>${esc(note.langs[l].abstract)}</p><p>${esc(SERIES_LINE[l])} <a href="${repo}">${repo}</a></p>`;
  }

  function buildMetadata(note, prevDoi, keepDate, versionStr) {
    const m = main(note), M = note.langs[m];
    const creator = {
      person_or_org: {
        type: 'personal', given_name: cfg.givenName, family_name: cfg.familyName,
        identifiers: cfg.orcid ? [{ scheme: 'orcid', identifier: cfg.orcid }] : [],
      },
    };
    if (cfg.affiliation.trim()) creator.affiliations = [{ name: cfg.affiliation.trim() }];

    let kws = M.keywords.slice();
    if (cfg.allKeywords) others(note).forEach((l) => kws.push(...note.langs[l].keywords));
    kws = [...new Set(kws)];

    const related = (note.related || []).map((r) => ({
      identifier: r.identifier, scheme: 'url', relation_type: { id: r.relation }, resource_type: { id: r.type },
    }));
    if (prevDoi) related.push({ identifier: prevDoi, scheme: 'doi', relation_type: { id: 'continues' }, resource_type: { id: cfg.resourceType } });

    return {
      resource_type: { id: cfg.resourceType },
      title: M.title,
      additional_titles: others(note).map((l) => ({ title: note.langs[l].title, type: { id: 'translated-title' }, lang: { id: note.langs[l].iso } })),
      publication_date: keepDate || note.date || today(),
      creators: [creator],
      description: descr(note, m),
      additional_descriptions: others(note).map((l) => ({ description: descr(note, l), type: { id: 'abstract' }, lang: { id: note.langs[l].iso } })),
      rights: [{ id: cfg.license }],
      subjects: kws.map((k) => ({ subject: k })),
      languages: [m, ...others(note)].map((l) => ({ id: note.langs[l].iso })),
      version: versionStr || cfg.version,
      publisher: 'Zenodo',
      related_identifiers: related,
      references: (note.references || []).map((r) => ({ reference: r })),
    };
  }

  // =================================================================
  // 4. ESTADO: artigos do índice x registros da sua conta
  // =================================================================
  let INDEX_DATA = null;
  let MINE = [];

  async function refreshData() {
    INDEX_DATA = await getRemote(INDEX + '?t=' + Date.now());
    const j = await api('GET', '/api/user/records?size=100&sort=newest');
    MINE = (j && j.hits && j.hits.hits) || [];
  }

  // Encontra o registro (publicado ou rascunho) de um artigo pelo título em qualquer idioma
  function recordsFor(note) {
    const titles = new Set(Object.values(note.langs).map((x) => x.title.trim()));
    return MINE.filter((r) => {
      const md = r.metadata || {};
      if (titles.has((md.title || '').trim())) return true;
      return (md.additional_titles || []).some((t) => titles.has((t.title || '').trim()));
    });
  }

  function statusOf(note) {
    const rs = recordsFor(note);
    const pub = rs.find((r) => r.is_published);
    const draft = rs.find((r) => r.is_draft && !r.is_published);
    return { pub, draft, doi: pub && pub.pids && pub.pids.doi && pub.pids.doi.identifier };
  }

  function prevDoiFor(note) {
    const prev = INDEX_DATA.notes.find((n) => n.part === note.part - 1);
    return prev ? statusOf(prev).doi || null : null;
  }

  // =================================================================
  // 5. AÇÕES
  // =================================================================
  async function putFiles(id, note, bins) {
    const items = langsOf(note).map((l) => [fileKey(note, l), bins[l]])
      .concat(extrasOf(note).map((x) => [x.key, bins['extra:' + x.key]]));
    await api('POST', `/api/records/${id}/draft/files`, items.map(([key]) => ({ key })));
    for (const [key, buf] of items) {
      const k = encodeURIComponent(key);
      await api('PUT', `/api/records/${id}/draft/files/${k}/content`, buf, { binary: true });
      await api('POST', `/api/records/${id}/draft/files/${k}/commit`);
      say(`   ${key} enviado`);
    }
  }

  function checkErrors(saved, what) {
    if (saved && saved.errors && saved.errors.length) {
      say('O Zenodo apontou problemas:', 'err');
      saved.errors.forEach((e) => say(`   ${e.field}: ${[].concat(e.messages).join(' ')}`, 'err'));
      throw new Error(`${what} ficou com pendências. Abra o rascunho para corrigir antes de publicar.`);
    }
  }

  async function createDraft(note) {
    const st = statusOf(note);
    if (!note.pronto) throw new Error(`O índice marca este artigo como incompleto (faltam: ${note.faltam.join(', ')}).`);
    if (st.pub) throw new Error(`Este artigo já está publicado (DOI ${st.doi}). Use "Nova versão" ou "Atualizar metadados".`);
    if (st.draft) throw new Error(`Já existe um rascunho deste artigo (#${st.draft.id}). Use "Publicar rascunho" ou abra o rascunho.`);

    const prevDoi = prevDoiFor(note);
    if (note.part > 1 && !prevDoi) say(`Aviso: o artigo ${note.part - 1} ainda não está publicado; este envio vai sem o vínculo "Continues".`, 'warn');

    say('1/4 Baixando e conferindo os arquivos...');
    const bins = await fetchPdfs(note);   // confere tudo antes de criar qualquer coisa no Zenodo

    const metadata = buildMetadata(note, prevDoi);
    const base = { access: { record: 'public', files: 'public' }, files: { enabled: true }, metadata, pids: {}, custom_fields: {} };
    say('2/4 Criando o rascunho...');
    const rec = await api('POST', '/api/records', base);
    const id = rec.id;
    say(`Rascunho #${id} criado.`);

    say('3/4 Subindo os arquivos...');
    await putFiles(id, note, bins);

    say('4/4 Gravando a pré-visualização e conferindo o rascunho...');
    base.files = { enabled: true, default_preview: fileKey(note, main(note)) };
    checkErrors(await api('PUT', `/api/records/${id}/draft`, base), 'O rascunho');
    say(`Rascunho #${id} pronto, sem pendências.`, 'ok');
    return id;
  }

  // Nova versão de um artigo já publicado: novo DOI para a versão, mesmo DOI conceito
  async function newVersion(note) {
    const st = statusOf(note);
    if (!st.pub) throw new Error('Este artigo ainda não está publicado.');
    if (st.draft) throw new Error(`Já existe um rascunho pendente (#${st.draft.id}). Publique ou descarte antes.`);
    say('Baixando e conferindo os PDFs...');
    const bins = await fetchPdfs(note);
    say(`Criando nova versão a partir do registro #${st.pub.id}...`);
    const nv = await api('POST', `/api/records/${st.pub.id}/versions`);
    const id = nv.id; const idx = (nv.versions && nv.versions.index) || 2;
    const cur = await api('GET', `/api/records/${id}/draft/files`);
    for (const ent of (cur && cur.entries) || []) await api('DELETE', `/api/records/${id}/draft/files/${encodeURIComponent(ent.key)}`);
    await putFiles(id, note, bins);
    const body = {
      access: nv.access || { record: 'public', files: 'public' },
      files: { enabled: true, default_preview: fileKey(note, main(note)) },
      metadata: buildMetadata(note, prevDoiFor(note), null, `v${idx}`),
      pids: {}, custom_fields: nv.custom_fields || {},
    };
    checkErrors(await api('PUT', `/api/records/${id}/draft`, body), 'A nova versão');
    say(`Versão ${idx} pronta (#${id}). Confira a pré-visualização e clique em "Publicar rascunho".`, 'ok');
    window.open(`/records/${id}?preview=1`, '_blank');
  }

  async function publish(id) {
    say(`Publicando o rascunho #${id}...`);
    const r = await api('POST', `/api/records/${id}/draft/actions/publish`);
    const doi = r && r.pids && r.pids.doi && r.pids.doi.identifier;
    say(`Publicado. DOI: ${doi || '(veja na página do registro)'}`, 'ok');
  }

  // Corrige os metadados de um artigo já publicado (mesmo DOI, mesmos arquivos)
  async function updatePublished(note) {
    const st = statusOf(note);
    if (!st.pub) throw new Error('Este artigo ainda não está publicado.');
    const id = st.pub.id;
    say(`Abrindo edição do registro #${id}...`);
    const draft = await api('POST', `/api/records/${id}/draft`);
    const body = {
      access: draft.access,
      files: { enabled: true, default_preview: (draft.files && draft.files.default_preview) || fileKey(note, main(note)) },
      metadata: buildMetadata(note, prevDoiFor(note), (draft.metadata && draft.metadata.publication_date) || null, draft.metadata && draft.metadata.version),
      pids: draft.pids, custom_fields: draft.custom_fields || {},
    };
    checkErrors(await api('PUT', `/api/records/${id}/draft`, body), 'A edição');
    await publish(id);
  }

  // =================================================================
  // 6. PAINEL (canto inferior direito, para não cobrir o do Física Revisitada)
  // =================================================================
  let panel, sel, logBox, info, btnCreate, btnPublish, btnUpdate, btnReload, btnVersion;
  function say(msg, kind) {
    if (!logBox) return;
    const d = document.createElement('div');
    d.textContent = msg;
    if (kind) d.className = 'i-' + kind;
    logBox.appendChild(d);
    logBox.scrollTop = logBox.scrollHeight;
  }
  function el(tag, props = {}, kids = []) {
    const e = document.createElement(tag);
    Object.assign(e, props);
    kids.forEach((k) => e.appendChild(typeof k === 'string' ? document.createTextNode(k) : k));
    return e;
  }
  const currentNote = () => INDEX_DATA && INDEX_DATA.notes.find((n) => n.code === sel.value);

  function fillSelect() {
    const prev = sel.value;
    sel.innerHTML = '';
    let firstPending = null;
    INDEX_DATA.notes.forEach((n) => {
      const st = statusOf(n);
      const tag = st.pub && st.draft ? `publicado + rascunho #${st.draft.id}` : st.pub ? 'publicado' : st.draft ? `rascunho #${st.draft.id}` : n.pronto ? 'pendente' : 'incompleto';
      if (!st.pub && !st.draft && !firstPending) firstPending = n.code;
      sel.appendChild(el('option', { value: n.code, textContent: `${n.code} · ${tag}` }));
    });
    sel.value = prev && INDEX_DATA.notes.some((n) => n.code === prev) ? prev : (firstPending || INDEX_DATA.notes[0].code);
    showInfo();
  }

  function showInfo() {
    const n = currentNote();
    if (!n) return;
    const st = statusOf(n);
    info.innerHTML = '';
    info.appendChild(el('div', { className: 'i-title', textContent: n.langs[main(n)].title }));
    info.appendChild(el('div', { textContent: `Idiomas no índice: ${langsOf(n).map((l) => l.toUpperCase()).join(', ')} · commit ${INDEX_DATA.commit.slice(0, 7)}` }));
    info.appendChild(el('div', { textContent: `Tipo: ${cfg.resourceType === 'publication-preprint' ? 'Preprint' : cfg.resourceType} · anexos extras: ${extrasOf(n).length}` }));
    if (!n.pronto) info.appendChild(el('div', { className: 'i-warn', textContent: `Faltam: ${n.faltam.map((l) => l.toUpperCase()).join(', ')}` }));
    if (st.pub) info.appendChild(el('div', {}, ['Publicado: ', el('a', { href: `/records/${st.pub.id}`, textContent: st.doi || `#${st.pub.id}`, target: '_blank' })]));
    if (st.draft) info.appendChild(el('div', {}, ['Rascunho: ', el('a', { href: `/uploads/${st.draft.id}`, textContent: 'abrir', target: '_blank' }), ' · ', el('a', { href: `/records/${st.draft.id}?preview=1`, textContent: 'pré-visualizar', target: '_blank' })]));
    btnCreate.disabled = !!(st.pub || st.draft || !n.pronto);
    btnPublish.disabled = !st.draft;
    btnUpdate.disabled = !st.pub || !!st.draft;
    btnVersion.disabled = !st.pub || !!st.draft || !n.pronto;
  }

  async function run(label, fn) {
    [btnCreate, btnPublish, btnUpdate, btnReload, btnVersion].forEach((b) => { b.disabled = true; });
    logBox.innerHTML = '';
    say(label);
    try { await fn(); } catch (e) { say(String(e.message || e), 'err'); }
    try { await refreshData(); fillSelect(); } catch (e) { say('Não consegui recarregar a lista: ' + e.message, 'err'); }
    btnReload.disabled = false;
  }

  function buildPanel() {
    document.head.appendChild(el('style', { textContent: `
      #iatbz{position:fixed;right:14px;bottom:14px;z-index:2147483646;width:340px;background:#0d0d0d;color:#f0f0f0;
        font:12px/1.45 system-ui,sans-serif;border:2px solid #E8480C;border-radius:6px;padding:10px;box-shadow:0 6px 24px rgba(0,0,0,.5)}
      #iatbz h4{margin:0 0 8px;font-size:13px;color:#E8480C;text-transform:uppercase;letter-spacing:.05em;cursor:pointer}
      #iatbz select,#iatbz input[type=text]{width:100%;box-sizing:border-box;background:#000;color:#fff;border:1px solid #555;border-radius:4px;padding:4px;margin:2px 0 6px}
      #iatbz button{background:#1d1d1d;color:#fff;border:1px solid #555;border-radius:4px;padding:6px 8px;margin:2px 3px 2px 0;cursor:pointer;font-size:12px}
      #iatbz button.main{background:#E8480C;color:#000;border-color:#E8480C;font-weight:700}
      #iatbz button:disabled{opacity:.35;cursor:default}
      #iatbz a{color:#ff9a6b}
      #iatbz .i-title{font-weight:600;margin-bottom:2px}
      #iatbz .i-log{max-height:180px;overflow:auto;background:#000;border:1px solid #333;border-radius:4px;padding:5px;margin-top:6px;font-family:ui-monospace,monospace;font-size:11px}
      #iatbz .i-ok{color:#5dff9a}#iatbz .i-err{color:#ff6b6b}#iatbz .i-warn{color:#ffd166}
      #iatbz details{margin-top:6px}#iatbz summary{cursor:pointer;color:#aaa}
      #iatbz label{display:block;color:#bbb;margin-top:3px}
      #iatbz.min > :not(h4){display:none}` }));

    panel = el('div', { id: 'iatbz' });
    const h = el('h4', { textContent: 'Zenodo · IA e emprego no Brasil', title: 'Clique para minimizar' });
    h.onclick = () => panel.classList.toggle('min');
    sel = el('select'); sel.onchange = showInfo;
    info = el('div');
    logBox = el('div', { className: 'i-log' });

    btnCreate = el('button', { className: 'main', textContent: 'Criar rascunho' });
    btnCreate.onclick = () => run('Toque 1: criar rascunho', async () => {
      const id = await createDraft(currentNote());
      if (cfg.publishDirect) await publish(id);
      else { say('Confira a pré-visualização e depois clique em "Publicar rascunho".', 'ok'); window.open(`/records/${id}?preview=1`, '_blank'); }
    });

    btnPublish = el('button', { textContent: 'Publicar rascunho' });
    btnPublish.onclick = () => {
      const n = currentNote(); const st = statusOf(n);
      if (!st.draft) return;
      if (!confirm(`Publicar "${n.langs[main(n)].title}"?\n\nO DOI é permanente e o registro não pode ser apagado depois.`)) return;
      run('Toque 2: publicar', () => publish(st.draft.id));
    };

    btnVersion = el('button', { textContent: 'Nova versão' });
    btnVersion.title = 'Cria uma nova versão do artigo publicado com os PDFs e metadados atuais do índice (novo DOI da versão)';
    btnVersion.onclick = () => {
      const n = currentNote();
      if (!confirm(`Criar uma NOVA VERSÃO de ${n.code} com os PDFs e dados atuais do índice?\n\nA versão anterior continua publicada; a nova só vai ao ar quando você clicar em "Publicar rascunho".`)) return;
      run('Nova versão', () => newVersion(n));
    };

    btnUpdate = el('button', { textContent: 'Atualizar metadados' });
    btnUpdate.title = 'Reaplica os metadados atuais a um artigo já publicado (mesmo DOI, mesmos arquivos)';
    btnUpdate.onclick = () => {
      const n = currentNote();
      if (!confirm(`Reaplicar os metadados de ${n.code} ao registro publicado?\n\nO DOI e os arquivos continuam os mesmos; o Zenodo guarda o histórico.`)) return;
      run('Atualizando metadados do registro publicado', () => updatePublished(n));
    };

    btnReload = el('button', { textContent: 'Recarregar lista' });
    btnReload.onclick = () => run('Recarregando', async () => { say('Lista atualizada.', 'ok'); });

    const det = el('details', {}, [el('summary', { textContent: 'Ajustes' })]);
    const langSel = el('select');
    Object.keys(LANG_NAME).forEach((l) => langSel.appendChild(el('option', { value: l, textContent: `Idioma principal: ${LANG_NAME[l]}` })));
    langSel.value = cfg.mainLang;
    langSel.onchange = () => { cfg.mainLang = langSel.value; saveCfg(); showInfo(); };
    const aff = el('input', { type: 'text', value: cfg.affiliation, placeholder: 'vazio = sem afiliação' });
    aff.onchange = () => { cfg.affiliation = aff.value; saveCfg(); };
    const rt = el('select');
    [['publication-workingpaper', 'Tipo: Working paper'], ['publication-preprint', 'Tipo: Preprint'], ['publication-article', 'Tipo: Journal article'], ['publication-report', 'Tipo: Report']]
      .forEach(([v, t]) => rt.appendChild(el('option', { value: v, textContent: t })));
    rt.value = cfg.resourceType;
    rt.onchange = () => { cfg.resourceType = rt.value; saveCfg(); showInfo(); };
    const kw = el('input', { type: 'checkbox', checked: cfg.allKeywords });
    kw.onchange = () => { cfg.allKeywords = kw.checked; saveCfg(); };
    const pd = el('input', { type: 'checkbox', checked: cfg.publishDirect });
    pd.onchange = () => { cfg.publishDirect = pd.checked; saveCfg(); };
    det.append(langSel, el('label', { textContent: 'Afiliação' }), aff, rt,
      el('label', {}, [kw, ' palavras-chave nos 5 idiomas']),
      el('label', {}, [pd, ' publicar direto no 1º toque (sem conferir)']));

    panel.append(h, sel, info, btnCreate, btnPublish, btnVersion, btnUpdate, btnReload, det, logBox);
    document.body.appendChild(panel);
    [btnCreate, btnPublish, btnUpdate, btnVersion].forEach((b) => { b.disabled = true; });
    say('Carregando o índice do GitHub e os registros da sua conta...');
    refreshData().then(() => { logBox.innerHTML = ''; fillSelect(); say(`${INDEX_DATA.notes.length} artigo(s) no índice, ${MINE.length} registros na sua conta.`); })
      .catch((e) => say('Falha ao carregar: ' + e.message + ' (você está logado no Zenodo?)', 'err'));
  }

  buildPanel();
})();
