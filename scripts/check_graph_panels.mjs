// Reproduce the v115 regression that made 200 entity panels fail on non-strings.
// No browser or package installation is needed for these pure rendering helpers.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { STORY_PRESETS } from '../story-presets.mjs';

globalThis.window = {};
for (const part of ['helpers', 'state', 'citations', 'panel-render', 'ui-panel', 'story-helpers']) {
  await import('../graphe.' + part + '.js');
}
const { createGrapheState, GrapheHelpers: { escHtml }, GraphePanelRender,
  createGrapheUiPanel, GrapheCitations, GrapheStoryHelpers } = window;
const read = (file) => JSON.parse(readFileSync(new URL('../' + file, import.meta.url), 'utf8'));
const State = createGrapheState();
State.load(read('grc20-these-mael-rolland-v117.json'));
const { buildPanelBodyHtml } = createGrapheUiPanel({ State, GraphePanelRender, escHtml, TYPE_COLORS: {} });
const { regularAttrs } = GraphePanelRender.splitPanelAttributes({
  n: { value: 0 }, b: { value: false }, empty: null, empty2: { value: null },
}, escHtml);
assert.deepEqual(regularAttrs.map(x => x.val), ['0', 'false', '', '']);

let links = 0;
for (const entity of State.data.entities) {
  const html = buildPanelBodyHtml(entity.id);
  assert.ok(html.includes('panel-desc'), entity.name);
  if (State.getEntityTypeName(entity) === 'SourceQuote') {
    assert.equal(html.includes('>quoteText</span>'), !!GrapheCitations.printedPage(entity.id));
  }
  for (const match of html.matchAll(/class="panel-source-link" href="([^"]*)" [^>]+>[^<]*?p\. (\d+)/g)) {
    const page = Number(match[2]);
    assert.ok(page > 0 && page <= 454);
    assert.equal(match[1], 'assets/pdf/ROLLAND_Mael_These_Complete.pdf#page=' + (page + 1));
    links++;
  }
}
assert.equal(links, 590);
const anchors = read('narrative-anchors.json').anchors;
for (const a of anchors) {
  assert.equal(a.quoteText, State.maps.entities[a.sourceQuoteId].attributes.quoteText.value);
}
const located = anchors.filter(a => GrapheCitations.printedPage(a.sourceQuoteId));
assert.equal(located.length, 57);
assert.equal(GrapheCitations.printedPage(anchors.find(a => a.id === 'anchor-fb610652').sourceQuoteId), 335);
assert.equal(GrapheCitations.printedPage(anchors.find(a => a.id === 'anchor-7c595e5b').sourceQuoteId), null);
const steps = STORY_PRESETS.stories.flatMap(story => story.steps);
for (const step of steps) {
  const { title, body } = GrapheStoryHelpers.readingCopy(step);
  assert.ok(title && body);
  assert.doesNotMatch(title + ' ' + body, /récit doit|doit être montré|doit apparaître|étape doit/i);
}
console.log(State.data.entities.length, 'panels,', links, 'PDF links,', located.length, 'located anchors,', steps.length, 'story steps.');
