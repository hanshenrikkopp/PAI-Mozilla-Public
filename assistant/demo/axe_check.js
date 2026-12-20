const puppeteer = require('puppeteer-core'); const fs = require('fs');
const axe = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');
(async () => {
  const b = await puppeteer.launch({executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'], headless: 'new'});
  const p = await b.newPage(); await p.setBypassCSP(true);
  const reqs = []; p.on('request', r => { if (!r.url().startsWith('file:')) reqs.push(r.url()); });
  await p.goto('file://' + process.argv[2]);
  const results = {};
  for (const [name, setup] of [['initial', ''],
      ['D001 explained', "document.getElementById('example').value='D001';document.getElementById('example').onchange();document.getElementById('go').click();document.getElementById('show').click();"],
      ['D009 explained, high contrast, spacing, A+x3', "document.getElementById('example').value='D009';document.getElementById('example').onchange();document.getElementById('go').click();document.getElementById('show').click();document.getElementById('contrast').click();document.getElementById('spacing').click();for(let i=0;i<3;i++)document.getElementById('bigger').click();"]]) {
    if (setup) await p.evaluate(setup);
    await p.evaluate(axe);
    const r = await p.evaluate(() => axe.run(document, {runOnly: {type: 'tag', values: ['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']}}));
    results[name] = {violations: r.violations.map(v => ({id: v.id, impact: v.impact, nodes: v.nodes.length, help: v.help})), passes: r.passes.length, incomplete: r.incomplete.map(v => v.id)};
  }
  results.network_requests = reqs; results.axe_version = require('axe-core/package.json').version;
  console.log(JSON.stringify(results, null, 1)); await b.close();
})();
