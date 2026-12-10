// ==UserScript==
// @name         ORCID: adicionar obra por DOI com um toque
// @namespace    ia-trabalho-br
// @version      1.0.0
// @description  No ORCID (my-orcid), adiciona obras a partir de um ou mais DOIs: busca os metadados no DataCite/Crossref, preenche tipo, data, periódico e título traduzido e para para conferência (ou salva direto, se você marcar). Localiza tudo pelos ids e textos dos elementos, nunca por coordenadas.
// @match        https://orcid.org/my-orcid*
// @run-at       document-idle
// @grant        GM_xmlhttpRequest
// @connect      api.datacite.org
// @connect      api.crossref.org
// @updateURL    https://raw.githubusercontent.com/willianwistuba/ia-trabalho-br/main/ferramentas/orcid-adicionar-doi.user.js
// @downloadURL  https://raw.githubusercontent.com/willianwistuba/ia-trabalho-br/main/ferramentas/orcid-adicionar-doi.user.js
// ==/UserScript==

(function () {
  'use strict';

  // =================================================================
  // 1. CONFIGURAÇÃO
  // =================================================================
  const CFG_KEY = 'orcid_doi_cfg_v1';
  const DEFAULTS = {
    langTraduzido: 'Portuguese',   // idioma do título traduzido a procurar no DataCite (pt)
    salvarDireto: false,           // false: preenche e para; você confere e clica em "Add this work"
  };
  // Tipo do DataCite/Crossref -> rótulo do tipo de obra no ORCID
  const TIPOS = {
    Preprint: 'Preprint', 'posted-content': 'Preprint',
    JournalArticle: 'Journal article', 'journal-article': 'Journal article',
    BookChapter: 'Book chapter', 'book-chapter': 'Book chapter',
    Book: 'Book', book: 'Book',
    ConferencePaper: 'Conference paper', 'proceedings-article': 'Conference paper',
    Report: 'Report', report: 'Report',
    Dataset: 'Data set', dataset: 'Data set',
    Software: 'Software',
    Dissertation: 'Dissertation or Thesis', dissertation: 'Dissertation or Thesis',
  };
  const ISO_NOME = { pt: 'Portuguese', en: 'English', es: 'Spanish', de: 'German', fr: 'French', it: 'Italian' };
  // códigos ISO 639-1 e 639-2/3 (o Zenodo grava 'por', 'spa', 'deu', 'fra')
  const ISO3 = { por: 'pt', eng: 'en', spa: 'es', deu: 'de', ger: 'de', fra: 'fr', fre: 'fr', ita: 'it' };
  const nomeLang = (c) => { c = (c || '').toLowerCase(); return ISO_NOME[ISO3[c] || c.slice(0, 2)]; };

  let cfg = Object.assign({}, DEFAULTS, load(CFG_KEY, {}));
  function load(k, d) { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch (e) { return d; } }
  function saveCfg() { try { localStorage.setItem(CFG_KEY, JSON.stringify(cfg)); } catch (e) { /* ignora */ } }

  // =================================================================
  // 2. UTILITÁRIOS (sempre por id, atributo ou texto)
  // =================================================================
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  async function waitFor(fn, ms = 10000, passo = 150) {
    const fim = Date.now() + ms;
    while (Date.now() < fim) { const v = fn(); if (v) return v; await sleep(passo); }
    return null;
  }
  const porTexto = (sel, re, raiz = document) => [...raiz.querySelectorAll(sel)].find((e) => re.test((e.innerText || '').trim()));
  const esc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const dialogo = () => document.querySelector('mat-dialog-container');

  function preencher(input, valor) {
    input.focus();
    input.value = valor;
    input.dispatchEvent(new Event('input', { bubbles: true }));
    input.dispatchEvent(new Event('change', { bubbles: true }));
    input.blur();
  }

  // Abre um mat-select pelo id e escolhe a opção de texto exato
  async function escolherSelect(id, texto) {
    const s = dialogo().querySelector('#' + id);
    if (!s) throw new Error(`Campo ${id} não encontrado.`);
    s.click();
    const op = await waitFor(() => porTexto('mat-option', new RegExp('^' + esc(texto) + '$')), 4000);
    if (!op) { document.body.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true })); throw new Error(`Opção "${texto}" não encontrada em ${id}.`); }
    op.click();
    await sleep(300);
  }

  // Tipo de obra: menu com itens populares e categorias com submenus
  async function escolherTipo(rotulo) {
    const campo = dialogo().querySelector('input[aria-label="Work type"]');
    campo.click();
    await waitFor(() => document.querySelector('.mat-mdc-menu-item'), 4000);
    const re = new RegExp('^' + esc(rotulo) + '$');
    let item = porTexto('.mat-mdc-menu-item', re);
    if (!item) {
      const categorias = [...document.querySelectorAll('.mat-mdc-menu-item.mat-mdc-menu-trigger')];
      for (const c of categorias) {
        c.click();
        item = await waitFor(() => porTexto('.mat-mdc-menu-item', re), 1200);
        if (item) break;
      }
    }
    if (!item) throw new Error(`Tipo "${rotulo}" não encontrado no menu do ORCID.`);
    item.click();
    await sleep(400);
    if (campo.value !== rotulo) throw new Error(`O tipo ficou "${campo.value}", e não "${rotulo}".`);
  }

  function getJSON(url) {
    return new Promise((resolve, reject) => {
      GM_xmlhttpRequest({
        method: 'GET', url, headers: { Accept: 'application/json' }, timeout: 30000,
        onload: (r) => (r.status === 200 ? resolve(JSON.parse(r.responseText)) : reject(new Error(`status ${r.status}`))),
        onerror: () => reject(new Error('falha de rede')), ontimeout: () => reject(new Error('tempo esgotado')),
      });
    });
  }

  // =================================================================
  // 3. METADADOS DO DOI (DataCite primeiro; Crossref como reserva)
  // =================================================================
  async function metadados(doi) {
    try {
      const a = (await getJSON(`https://api.datacite.org/dois/${encodeURIComponent(doi)}`)).data.attributes;
      const emitido = (a.dates || []).find((d) => d.dateType === 'Issued');
      const data = (emitido && emitido.date) || String(a.publicationYear || '');
      const trad = (a.titles || []).filter((t) => t.titleType === 'TranslatedTitle');
      const alvo = trad.find((t) => nomeLang(t.lang) === cfg.langTraduzido) || null;
      return {
        fonte: 'DataCite', titulo: (a.titles || [])[0] && a.titles[0].title,
        tipo: TIPOS[a.types && a.types.resourceTypeGeneral] || '',
        data, periodico: a.publisher && (a.publisher.name || a.publisher),
        traduzido: alvo && alvo.title, langTraduzido: alvo && cfg.langTraduzido,
      };
    } catch (e) {
      const m = (await getJSON(`https://api.crossref.org/works/${encodeURIComponent(doi)}`)).message;
      const p = (m.published && m.published['date-parts'][0]) || [];
      return {
        fonte: 'Crossref', titulo: (m.title || [])[0], tipo: TIPOS[m.type] || '',
        data: p.map((x, i) => (i ? String(x).padStart(2, '0') : x)).join('-'),
        periodico: (m['container-title'] || [])[0] || m.publisher, traduzido: null,
      };
    }
  }

  // =================================================================
  // 4. FLUXO NO ORCID
  // =================================================================
  const titulosNaPagina = () => [...document.querySelectorAll('app-work-stack h4, app-works h4, h4')].map((e) => e.innerText.trim().toLowerCase());

  async function adicionar(doi, say) {
    doi = doi.trim().replace(/^https?:\/\/(dx\.)?doi\.org\//i, '');
    if (!doi) return;
    say(`DOI ${doi}: buscando metadados...`);
    const md = await metadados(doi);
    say(`   ${md.fonte}: "${(md.titulo || '').slice(0, 70)}" · tipo ${md.tipo || '(não mapeado)'} · ${md.data}`);
    if (md.titulo && titulosNaPagina().includes(md.titulo.trim().toLowerCase())) {
      say('   Já está no seu ORCID: pulei.', 'warn'); return 'pulado';
    }
    if (dialogo()) throw new Error('Há um diálogo aberto no ORCID. Feche-o antes.');

    document.querySelector('#cy-menu-add-works').click();
    (await waitFor(() => document.querySelector('#cy-add-work-doi'), 5000)).click();
    const campo = await waitFor(() => dialogo() && dialogo().querySelector('#external-id-input'), 6000);
    if (!campo) throw new Error('O diálogo "Add work with a DOI" não abriu.');
    preencher(campo, doi);
    dialogo().querySelector('#cy-retrieve-work-details-from-0').click();
    const titulo = await waitFor(() => { const t = dialogo() && dialogo().querySelector('#title-input'); return t && t.value ? t : null; }, 15000);
    if (!titulo) throw new Error('O ORCID não trouxe os dados do DOI (o DOI já está registrado ou não foi resolvido).');
    say('   Dados do DOI carregados no formulário.');

    if (md.tipo) await escolherTipo(md.tipo);
    else say('   Escolha o tipo de obra à mão (sem correspondência automática).', 'warn');

    const per = dialogo().querySelector('#cy-journal-title');
    if (per && !per.value && md.periodico) preencher(per, md.periodico);

    const [ano, mes, dia] = (md.data || '').split('-');
    const vazio = (id) => /^(Year|Month|Day)?$/.test((dialogo().querySelector('#' + id).innerText || '').trim());
    if (ano && vazio('cy-start-date-year-sel')) await escolherSelect('cy-start-date-year-sel', ano);
    if (mes && vazio('cy-start-date-month-sel')) await escolherSelect('cy-start-date-month-sel', String(+mes));
    if (dia && vazio('cy-start-date-day-sel')) await escolherSelect('cy-start-date-day-sel', String(+dia));

    if (md.traduzido) {
      const mostrar = porTexto('button', /Show translated title/, dialogo());
      if (mostrar) { mostrar.click(); await sleep(300); }
      preencher(await waitFor(() => dialogo().querySelector('#cy-translated-title-content'), 3000), md.traduzido);
      await escolherSelect('language-of-title-input', md.langTraduzido);
      say(`   Título traduzido (${md.langTraduzido}) preenchido.`);
    }

    if (!cfg.salvarDireto) {
      say('   Pronto. Confira o formulário e clique em "Add this work to your ORCID record".', 'ok');
      return 'conferir';
    }
    dialogo().querySelector('#save-work-button').click();
    const fechou = await waitFor(() => !dialogo(), 10000);
    if (!fechou) throw new Error('O ORCID não fechou o diálogo ao salvar: confira se há campo com erro.');
    say('   Obra adicionada.', 'ok');
    await sleep(1200);
    return 'salvo';
  }

  // =================================================================
  // 5. PAINEL
  // =================================================================
  function el(tag, props = {}, kids = []) {
    const e = document.createElement(tag); Object.assign(e, props);
    kids.forEach((k) => e.appendChild(typeof k === 'string' ? document.createTextNode(k) : k)); return e;
  }
  function painel() {
    document.head.appendChild(el('style', { textContent: `
      #orcdoi{position:fixed;left:14px;bottom:14px;z-index:2147483646;width:330px;background:#0d0d0d;color:#f0f0f0;
        font:12px/1.45 system-ui,sans-serif;border:2px solid #A6CE39;border-radius:6px;padding:10px;box-shadow:0 6px 24px rgba(0,0,0,.5)}
      #orcdoi h4{margin:0 0 6px;font-size:13px;color:#A6CE39;text-transform:uppercase;letter-spacing:.05em;cursor:pointer}
      #orcdoi textarea{width:100%;box-sizing:border-box;height:58px;background:#000;color:#fff;border:1px solid #555;border-radius:4px;padding:4px;font-family:ui-monospace,monospace}
      #orcdoi select{width:100%;background:#000;color:#fff;border:1px solid #555;border-radius:4px;padding:3px;margin:4px 0}
      #orcdoi button{background:#A6CE39;color:#000;border:0;border-radius:4px;padding:6px 10px;margin-top:4px;font-weight:700;cursor:pointer}
      #orcdoi button:disabled{opacity:.4;cursor:default}
      #orcdoi label{display:block;color:#bbb;margin-top:4px}
      #orcdoi .log{max-height:170px;overflow:auto;background:#000;border:1px solid #333;border-radius:4px;padding:5px;margin-top:6px;font-family:ui-monospace,monospace;font-size:11px}
      #orcdoi .ok{color:#5dff9a}#orcdoi .err{color:#ff6b6b}#orcdoi .warn{color:#ffd166}
      #orcdoi.min > :not(h4){display:none}` }));
    const box = el('div', { id: 'orcdoi' });
    const h = el('h4', { textContent: 'ORCID · adicionar por DOI', title: 'Clique para minimizar' });
    h.onclick = () => box.classList.toggle('min');
    const ta = el('textarea', { placeholder: 'Um DOI por linha (ex.: 10.5281/zenodo.25044934)' });
    const lang = el('select');
    Object.values(ISO_NOME).forEach((n) => lang.appendChild(el('option', { value: n, textContent: `Título traduzido em: ${n}` })));
    lang.value = cfg.langTraduzido; lang.onchange = () => { cfg.langTraduzido = lang.value; saveCfg(); };
    const sd = el('input', { type: 'checkbox', checked: cfg.salvarDireto });
    sd.onchange = () => { cfg.salvarDireto = sd.checked; saveCfg(); };
    const log = el('div', { className: 'log' });
    const say = (m, k) => { const d = el('div', { textContent: m }); if (k) d.className = k; log.appendChild(d); log.scrollTop = log.scrollHeight; };
    const btn = el('button', { textContent: 'Adicionar' });
    btn.onclick = async () => {
      const dois = ta.value.split(/[\s,;]+/).filter(Boolean);
      if (!dois.length) return;
      if (dois.length > 1 && !cfg.salvarDireto) { say('Com mais de um DOI, marque "salvar direto" (sem conferir cada um).', 'warn'); return; }
      btn.disabled = true; log.innerHTML = '';
      for (const d of dois) {
        try { await adicionar(d, say); } catch (e) { say('   ' + e.message, 'err'); if (dialogo()) break; }
      }
      btn.disabled = false;
    };
    box.append(h, ta, lang, el('label', {}, [sd, ' salvar direto (sem conferir)']), btn, log);
    document.body.appendChild(box);
  }

  waitFor(() => document.querySelector('#cy-menu-add-works'), 30000).then((ok) => { if (ok) painel(); });
})();
