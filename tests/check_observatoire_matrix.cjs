const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');

const root = path.resolve(process.argv[2] || path.join(__dirname, '..'));
const readProjection = filename => {
  const raw = fs.readFileSync(path.join(root, filename), 'utf8');
  return JSON.parse(raw.slice(raw.indexOf('{'), raw.lastIndexOf('}') + 1));
};
const d = readProjection('observatoire-recherche-data.js');
const g = readProjection('graphe-observatoire-index.js');
function loadCore(source) {
  // The site's JS uses CommonJS exports when run without the browser.
  const isolated = {exports: {}};
  new Function('module', 'exports', source)(isolated, isolated.exports);
  return isolated.exports;
}
const source = fs.readFileSync(path.join(root, 'observatoire-recherche.js'), 'utf8');
const core = loadCore(source);
const rows = core.normalizeData(d);
const sel = core.selected(rows);
const m = core.matrix(sel);
const domainKeys = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii'];
const missing = '__missing__';
assert.equal(rows.length, 213);
assert.equal(m.distinct, 213);
assert.equal(m.memberships, 178);
assert.equal(m.withoutDomain, 37);
assert.equal(m.multi, 2);
assert.equal(m.undated, 0);
assert.deepEqual(core.DOMAIN_KEYS, domainKeys);
assert.equal(core.DOMAINS.viii.label, 'Autres événements non couverts par les domaines précédents');

// Independent oracle: derive membership from emitted raw projection, never
// from the production category/normalizeData/selected/matrix functions.
// This also verifies selectors and normalization, including two memberships
// of a single event and the explicit empty-domain bucket.
const rawRows = d.rows.filter(r => r.event_inventory_eligible === true);
assert.equal(rawRows.length, 213);
assert.equal(new Set(rawRows.map(r => r.event_key)).size, 213);
for (const r of rawRows) {
  assert.match(r.date_start, /^\d{4}(?:-\d{2}(?:-\d{2})?)?$/);
  assert(Array.isArray(r.domains));
  assert(r.domains.every(k => domainKeys.includes(k)));
  assert.equal(new Set(r.domains).size, r.domains.length);
  assert.equal(typeof r.event_key, 'string');
  assert(r.event_key.length > 0);
}
const expectedYear = r => r.date_start.substring(0,4);
const expectedDomain = r => r.domains.length ? r.domains : [missing];
const expectedGroup = (r, axis) => axis === 'year' ? expectedYear(r) : (r[axis] || missing);
const ids = entries => entries.map(r => r.event_key).sort();
const domains = [...domainKeys, missing];
const axes = ['year', 'system', 'arena', 'nature', 'phase', 'act'];
function checkIndependentMatrix(implementation, projection=d, sourceRows=rawRows) {
  const normalized = implementation.normalizeData(projection);
  const selection = implementation.selected(normalized);
  assert.deepEqual(selection.map(r => r.id).sort(), ids(sourceRows), 'default selection');
  let covered = 0;
  let allCells = 0;
  for (const axis of axes) {
    const matrix = implementation.matrix(selection, axis, 'domain');
    const groups = [...new Set(sourceRows.map(r => expectedGroup(r, axis)))];
    assert.deepEqual([...matrix.x].sort(), groups.sort(), `${axis}: independent row groups`);
    assert.deepEqual(matrix.y, domains, `${axis}: fixed domains`);
    assert.equal(matrix.distinct, sourceRows.length);
    assert.equal(matrix.memberships, sourceRows.reduce((n,r) => n + r.domains.length, 0));
    assert.equal(matrix.withoutDomain, sourceRows.filter(r => !r.domains.length).length);
    assert.equal(matrix.multi, sourceRows.filter(r => r.domains.length > 1).length);
    let nonEmpty = 0;
    for (const x of groups) {
      const entries = sourceRows.filter(r => expectedGroup(r, axis) === x);
      assert.equal(matrix.rowTotals.get(x), entries.length, `${axis}: ${x} unique row total`);
      for (const y of domains) {
        const expected = ids(entries.filter(r => expectedDomain(r).includes(y)));
        const c = matrix.cells.get(JSON.stringify([x, y]));
        assert.equal(c?.n || 0, expected.length, `${axis}: ${x} × ${y} count`);
        assert.deepEqual(c?.eventKeys || [], expected, `${axis}: ${x} × ${y} IDs`);
        assert.deepEqual(implementation.selected(normalized, {cell: {[axis]: x, domain: y}}).map(r => r.id).sort(), expected, `${axis}: ${x} × ${y} selector`);
        if (expected.length) nonEmpty++;
        allCells++;
      }
    }
    assert.equal(matrix.cells.size, nonEmpty, `${axis}: no unexpected cells`);
    covered += nonEmpty;
    for (const y of domains) {
      assert.equal(matrix.colTotals.get(y) || 0, sourceRows.filter(r => expectedDomain(r).includes(y)).length, `${axis}: ${y} unique column total`);
    }
    assert.equal([...matrix.rowTotals.values()].reduce((a,b) => a+b, 0), sourceRows.length);
  }
  return {cells: covered, allCells};
}
const {cells, allCells} = checkIndependentMatrix(core);

// Frozen reference landmarks in the v3-6 reviewed selection, checked separately
// from the automatic oracle so a changed input cannot silently hide regressions.
assert.deepEqual(m.x, ['2008','2009','2010','2011','2012','2013','2014','2015','2016','2017','2018','2019','2020']);
assert.deepEqual(m.x.map(y => m.rowTotals.get(y)), [3,7,24,20,25,32,29,20,16,17,11,8,1]);
assert.deepEqual(m.cells.get(JSON.stringify(['2015','i'])).eventKeys, ['E058','E059','F061']);
assert.deepEqual(m.cells.get(JSON.stringify(['2015','viii'])).eventKeys, ['E059','F047','F048','F051']);
assert.deepEqual(m.cells.get(JSON.stringify(['2015',missing])).eventKeys, ['G033','G035','G138']);
assert.equal(m.cells.get(JSON.stringify(['2008','i'])), undefined);
assert(m.cells.get(JSON.stringify(['2016','vii'])).eventKeys.includes('E063'));

// Cross-year intervals belong to their START year; this synthetic case makes
// the policy testable even if a future version has only intra-year intervals.
const fixture = {domains: d.domains, rows:[
  {...rawRows[0], event_key:'TEST-interval', date_start:'2016-12-20', date_end:'2017-01-03', domains:['vi','vii']},
  {...rawRows[0], event_key:'TEST-end', date_start:'2017-01-03', date_end:null, domains:[]},
]};
checkIndependentMatrix(core, fixture, fixture.rows);
const fixtureSelection = core.selected(core.normalizeData(fixture));
const fixtureMatrix = core.matrix(fixtureSelection);
assert.equal(fixtureMatrix.rowTotals.get('2016'),1);
assert.equal(fixtureMatrix.rowTotals.get('2017'),1);
assert.deepEqual(fixtureMatrix.cells.get(JSON.stringify(['2016','vi'])).eventKeys,['TEST-interval']);
assert.equal(fixtureMatrix.cells.get(JSON.stringify(['2017','vi'])),undefined);

for (const r of rows.filter(r => r.graph_route)) {
  const gid = r.graph_route.split('=')[1];
  assert.equal(g.observatoireRouteEvents[gid].event_id, r.id);
}
assert.equal(rows.filter(r => r.graph_route).length,80);
for (const [k,dom] of [['E059',['i','viii']],['E058',['i','iv']],['G042',['vi']],['G069',['vi']]]) {
  assert.deepEqual(rows.find(r => r.id===k).domains,dom);
}
assert.equal(rows.find(r => r.id==='E059').date_start,'2015-01-20');
assert.equal(rows.find(r => r.id==='E014').date_start,'2010-06-11');
assert.equal(rows.find(r => r.id==='E029').date_start,'2011-06-19');
assert.equal(core.dateRange(rows.find(r => r.id==='E063')),'Du 30 avril 2016 au 28 mai 2016');
assert.equal(core.referencePlan(rows.find(r => r.id==='G069')).pages[0].pdf,402);
for (const id of ['F062','G061','G110','F049','G070','G151','F052']) assert(!rows.some(r => r.id===id));
assert.equal(core.safeExternal('javascript:alert(1)'),null);
assert.equal(core.safeExternal('https://user:pass@example.org'),null);
assert.equal(core.graphRoute('javascript:alert(1)'),null);
assert.equal(core.graphRoute('graphe-observatoire.html?node=test&foo=evil'),null);
console.log(JSON.stringify({rows:213,memberships:178,cells,allCells,exactRoutes:80}));
