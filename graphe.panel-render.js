/**
 * Tiny panel-render helpers extracted from UI.renderPanel in graphe.html.
 * Scope intentionally limited to pure/local attribute formatting helpers.
 */
(function attachPanelRenderHelpers(globalObj) {
  function splitPanelAttributes(attrs = {}, escHtml, { quote = false, matchedPage = null } = {}) {
    const sourceLinks = [];
    const regularAttrs = [];

    for (const [k, v] of Object.entries(attrs)) {
      // Same reading policy as lecteur.html. Unchecked transcriptions and
      // conflicting locations are still available in the original dataset.
      if (quote && (['chapter', 'thesisLocation', 'evidenceStatus'].includes(k)
          || (k === 'quoteText' && !matchedPage))) continue;
      // Les propriétés GRC-20 peuvent notamment porter un nombre, 0 ou false.
      const val = String((v !== null && typeof v === 'object' ? v.value : v) ?? '');
      if (/^(sourcePage|pdfPage|page|pageRef|pdfQuote)$/i.test(k)) {
        const declared = val.match(/^\s*(?:p\.\s*)?(\d+)(?:\s*[-–](\d+))?/i);
        const pageNum = matchedPage ?? Number(declared?.[1]);
        const href = globalObj.GrapheCitations.pdfHref(pageNum);
        if (href) {
          const end = declared?.[2] && pageNum === Number(declared[1]) ? '–' + declared[2] : '';
          const hint = quote && !matchedPage ? 'Repère à vérifier · ' : '';
          sourceLinks.push(`<a class="panel-source-link" href="${href}" target="_blank" rel="noopener">📄 ${hint}p. ${pageNum}${end}</a>`);
        } else if (val.trim()) {
          sourceLinks.push(`<span class="panel-source-link" style="cursor:default">${escHtml(val)}</span>`);
        }
      } else {
        const isUrl = /^https?:\/\/[^\s]+$/i.test(val);
        regularAttrs.push({ k, val, isUrl });
      }
    }

    return { sourceLinks, regularAttrs };
  }

  function buildAttrsHtml(regularAttrs = [], escHtml) {
    if (!regularAttrs.length) return '';
    return `<details class="panel-details-block">
           <summary>Attributs (${regularAttrs.length})</summary>
           ${regularAttrs.map(({ k, val, isUrl }) => `
             <div class="attr-row-inline">
               <span class="attr-key-inline">${escHtml(k)}</span>
               <span class="attr-val-inline">${isUrl ? `<a href="${escHtml(val)}" target="_blank" rel="noopener">${escHtml(val)}</a>` : escHtml(val)}</span>
             </div>`).join('')}
         </details>`;
  }

  globalObj.GraphePanelRender = {
    splitPanelAttributes,
    buildAttrsHtml,
  };
})(window);
