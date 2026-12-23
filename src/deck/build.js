// Builds AI-cost-playbook.pptx. Run from the repo root: node src/deck/build.js
const pptxgen = require('pptxgenjs'), JSZip = require('jszip'), fs = require('fs');
const OUT = 'AI-cost-playbook.pptx';
const THEME = { name: 'AI cost playbook', dk1: '141A26', lt1: 'FFFFFF', dk2: '566072', lt2: 'F2F4F8',
  accent1: '3F5A14', accent2: 'E8590C', accent3: '2F3A4F', accent4: 'A3ADBD', accent5: 'EBF1DC', accent6: 'FDEADF', hlink: '3F5A14', folHlink: '566072' };
const p = new pptxgen(); p.layout = 'LAYOUT_WIDE'; p.title = 'The AI cost playbook'; p.author = 'Seyhun Akyürek'; p.company = ''; p.theme = { headFontFace: 'Arial', bodyFontFace: 'Arial' };
const C = p.SchemeColor, INK = C.text1, MUT = C.text2, BG = C.background1, SOFT = C.background2;
const AG = C.accent1, HU = C.accent2, SL = C.accent3, GR = C.accent4, AGS = C.accent5, HUS = C.accent6, S = p.shapes;

p.defineSlideMaster({ title: 'Cover', background: { color: AG }, objects: [
  { placeholder: { options: { name: 'title', type: 'title', x: .7, y: 1.5, w: 6.3, h: 2.6, fontSize: 48, bold: true, color: BG, align: 'left', valign: 'bottom', margin: 0 }, text: '' } },
  { placeholder: { options: { name: 'body', type: 'body', x: .7, y: 4.4, w: 5.4, h: 1.2, fontSize: 20, color: BG, align: 'left', valign: 'top', margin: 0 }, text: '' } }] });
p.defineSlideMaster({ title: 'Content', background: { color: BG }, slideNumber: { x: 12.13, y: 6.98, w: .6, h: .3, fontSize: 11, color: MUT, align: 'right' }, objects: [
  { placeholder: { options: { name: 'title', type: 'title', x: .6, y: .45, w: 12.13, h: 1, fontSize: 30, bold: true, color: INK, align: 'left', valign: 'top', margin: 0 }, text: '' } },
  { text: { text: 'The AI cost playbook', options: { x: .6, y: 6.98, w: 5, h: .3, fontSize: 11, color: MUT, margin: 0 } } }] });
p.defineSlideMaster({ title: 'Closing', background: { color: AG }, objects: [
  { placeholder: { options: { name: 'title', type: 'title', x: .7, y: .7, w: 11.9, h: 1.1, fontSize: 36, bold: true, color: BG, align: 'left', valign: 'top', margin: 0 }, text: '' } }] });

let sec = ''; const section = t => { sec = t; p.addSection({ title: t }); };
const slide = (title, notes, m = 'Content') => { const s = p.addSlide({ masterName: m, sectionTitle: sec }); s.addText(title, { placeholder: 'title' }); s.addNotes(notes); return s; };
const T = (s, t, x, y, w, h, o = {}) => s.addText(t, { isTextBox: true, x, y, w, h, fontSize: 16, color: INK, margin: 0, valign: 'top', align: 'left', ...o });
const box = (s, t, x, y, w, h, fill, line, o = {}) => s.addText(t, { shape: S.ROUNDED_RECTANGLE, rectRadius: .06, x, y, w, h, fill: { color: fill }, line: { color: line, width: 1.25 }, fontSize: 13, color: INK, align: 'center', valign: 'middle', margin: 4, ...o });
const seg = (s, x1, y1, x2, y2, arrow = true, color = MUT) => { // straight connector with the arrow at (x2, y2)
  const back = x2 < x1 || y2 < y1;
  s.addShape(S.LINE, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1), h: Math.abs(y2 - y1), line: { color, width: 1.5, ...(arrow ? (back ? { beginArrowType: 'triangle' } : { endArrowType: 'triangle' }) : {}) } }); };
const gate = (s, t, cx, cy, r = .27) => { s.addShape(S.DIAMOND, { x: cx - r, y: cy - r, w: 2 * r, h: 2 * r, fill: { color: HU }, line: { color: HU, width: .5 } }); T(s, t, cx - .4, cy - .15, .8, .3, { fontSize: 12, bold: true, color: BG, align: 'center', valign: 'middle' }); };
const src = (s, t) => T(s, t, .6, 6.5, 12.1, .36, { fontSize: 11, color: MUT, valign: 'bottom' });
const table = (s, rows, x, y, w, colW, o = {}) => {
  const { rowH = .5, fs: f = 14, right = false } = o, n = { type: 'none' };
  s.addTable(rows.map((r, i) => r.map((c, j) => { const cell = typeof c === 'object' ? c : { text: c };
    return { text: cell.text, options: { bold: i === 0 || j === 0, fontSize: f, color: INK, valign: 'middle', align: right && j ? 'right' : 'left', margin: [3, 8, 3, 0].map(v => v / 72),
      border: [n, n, { type: 'solid', pt: i === 0 ? 1.5 : .75, color: i === 0 ? THEME.dk1 : 'D5DAE3' }, n], ...cell.options } }; })), { x, y, w, colW, rowH }); };
const axis = { catAxisLabelFontFace: '+mn-lt', valAxisLabelFontFace: '+mn-lt', dataLabelFontFace: '+mn-lt', legendFontFace: '+mn-lt', catAxisLabelFontSize: 14, valAxisLabelFontSize: 12, dataLabelFontSize: 13,
  catAxisLabelColor: INK, valAxisLabelColor: MUT, dataLabelColor: INK, legendColor: INK, legendFontSize: 13, catGridLine: { style: 'none' }, valGridLine: { color: 'E3E7EE', size: .75 }, valAxisLineShow: false };
const bullets = (s, items, x, y, w, h, o = {}) => T(s, items.map((t, i) => ({ text: t, options: { bullet: { indent: 14 }, breakLine: i < items.length - 1, paraSpaceAfter: 7 } })), x, y, w, h, o);
const head = (s, t, x, y, w = 5) => T(s, t, x, y, w, .4, { fontSize: 18, bold: true });

// ---------------------------------------------------------------- shared diagrams and charts
const A = JSON.parse(fs.readFileSync('src/content/methods.json', 'utf8')), K = 12.13 / 674;
const KIND = { q: [SOFT, GR], p: [BG, GR], m: [BG, INK], r: [AGS, AG], d: [HUS, HU], s: [AG, AG, BG], a: [SL, SL, BG] };
const rich = t => t.split(/(<b>.*?<\/b>|<br>)/).filter(Boolean).reduce((o, v) => { if (v === '<br>') o.at(-1).options.breakLine = true; else o.push({ text: v.replace(/<\/?b>/g, ''), options: { bold: v.startsWith('<b>') } }); return o; }, []);
const route = (s, pts, x0, y0, k, color, width, arrow, both) => pts.slice(1).forEach(([x2, y2], i) => { const [x1, y1] = pts[i], back = x2 < x1 || y2 < y1, end = arrow && i === pts.length - 2, start = both && i === 0;
  s.addShape(S.LINE, { x: x0 + Math.min(x1, x2) * k, y: y0 + Math.min(y1, y2) * k, w: Math.abs(x2 - x1) * k, h: Math.abs(y2 - y1) * k, line: { color, width, ...((back ? end : start) ? { beginArrowType: 'triangle' } : {}), ...((back ? start : end) ? { endArrowType: 'triangle' } : {}) } }); });
const diagram = (s, a, y0) => {
  a.nodes.filter(n => n[4] === 'g').forEach(([x, y, w, h]) => s.addShape(S.ROUNDED_RECTANGLE, { rectRadius: .08, x: .6 + x * K, y: y0 + y * K, w: w * K, h: h * K, fill: { color: BG }, line: { color: GR, width: 1.25, dashType: 'dash' } }));
  a.edges.forEach(e => { const both = typeof e.at(-1) === 'string'; route(s, both ? e.slice(0, -1) : e, .6, y0, K, MUT, 1.5, true, both); });
  a.nodes.filter(n => n[4] !== 'g').forEach(([x, y, w, h, k, t]) => { const [f, l, c = INK] = KIND[k]; box(s, rich(t), .6 + x * K, y0 + y * K, w * K, h * K, f, l, { fontSize: 14, color: c }); });
  a.labels.forEach(([x, y, t]) => T(s, t, .6 + x * K, y0 + (y - 12) * K, t.length * .098 + .15, .28, { fontSize: 13, color: MUT, valign: 'middle' })); };
const hex = { on: THEME.accent1, off: THEME.accent4 };
const barChart = (s, c, x, y, w, h, o = {}) => { const two = c.series.length > 1;
  s.addChart(p.charts.BAR, c.series.map((n, i) => ({ name: n, labels: c.labels, values: c.values[i] })), { x, y, w, h, barDir: 'bar', barGapWidthPct: 45, ...axis, chartColors: two ? [GR, AG] : c.labels.map((_, i) => c.hi.includes(i) ? hex.on : hex.off), catAxisOrientation: 'maxMin', valAxisHidden: true, valGridLine: { style: 'none' }, valAxisMinVal: 0, valAxisMaxVal: c.max, showValue: true, dataLabelPosition: 'outEnd', dataLabelFormatCode: `${c.pre ? `"${c.pre}"` : ''}${['#,##0', '0.0', '0.00'][c.dp ?? 1]}${c.unit ? `"${c.unit}"` : ''}`, showLegend: two, legendPos: 't', altText: c.title, ...o }); };

// Slide names, and the bill as methods are added one by one, straight from the calculator
const SHORT = a => ({ 8: 'Fine-tuning', 9: 'Own servers' })[a.n] || a.name;
const BILLS = JSON.parse(require('child_process').execFileSync('python3', ['-B', '-c', `import sys, json; sys.path.insert(0, 'src/example'); import cost
w, p = cost.load('src/example/workload.json'), cost.load('src/example/prices.json'); o = [3, 7, 2, 1, 4, 6]
print(json.dumps([round(cost.estimate(w, p, o[:i])['bill']) for i in range(7)]))`], { encoding: 'utf8' }));
if (BILLS.join() !== '12000,6024,5271,4221,3428,2743,1177') throw new Error('The calculator changed. Update the numbers on slides 4 and 16 to 18: ' + BILLS);

// ---------------------------------------------------------------- cover
section('Summary');
{ const s = slide('The AI cost playbook', 'You can often cut an AI bill by more than half. The hard part is doing it without paying more somewhere else, in wrong answers, repeated work and unhappy users. The nine small diagrams are the nine methods in this deck. Orange marks where the answers can get worse. The companion PDF has pseudocode, evidence, failure tables, a calculator example and sources.', 'Cover');
  s.addText('Nine ways to cut your AI bill, and what each one costs you in quality', { placeholder: 'body' });
  A.forEach((a, i) => { const k = 1.62 / 674, x0 = 7.15 + i % 3 * 1.95, y0 = 1.55 + Math.floor(i / 3) * 1.6, dy = (.5 - a.h * k) / 2;
    a.edges.forEach(e => route(s, e, x0, y0 + dy, k, BG, 1, false));
    a.nodes.forEach(([x, y, w, h, t]) => { const c = t === 'd' ? HU : 'ra'.includes(t) ? BG : AG; s.addShape(S.ROUNDED_RECTANGLE, { rectRadius: .02, x: x0 + x * k, y: y0 + dy + y * k, w: w * k, h: h * k, ...(t === 'g' ? {} : { fill: { color: c } }), line: { color: t === 'd' ? HU : BG, width: 1.25 } }); });
    T(s, SHORT(a), x0, y0 + .6, 1.9, .3, { fontSize: 12, bold: true, color: BG }); });
  T(s, 'December 2026', .7, 6.65, 4, .3, { fontSize: 14, color: BG }); }

{ const s = slide('There are only four ways to pay less', 'Work from left to right, because the later ones take longer and are harder to undo. The two green methods keep the same model and the same text, so no loss of quality is expected. The orange ones need an eval, which is a test of whether the answers are still good enough.');
  [['Use fewer tokens', 'Send and write less', [1, 2]], ['Reuse work', 'Do not pay twice', [3, 4]], ['Pay a lower price', 'Same job, cheaper rate', [5, 6, 7]], ['Own the model', 'Fixed costs, not per use', [8, 9]]].forEach(([q, b, L], i) => { const x = .6 + i * 3.11, W = 2.8;
    if (i < 3) seg(s, x + W, 2.1, x + 3.11, 2.1);
    box(s, [{ text: q, options: { bold: true, fontSize: 19, breakLine: true } }, { text: b, options: { fontSize: 14 } }], x, 1.6, W, 1, AG, AG, { color: BG });
    L.forEach((n, j) => { const o = n !== 3 && n !== 7; box(s, `${n}. ${SHORT(A[n - 1])}`, x + .15, 2.9 + j * .8, W - .3, .62, o ? HUS : AGS, o ? HU : AG, { fontSize: 16 }); }); });
  T(s, 'In the diagrams', .6, 6.08, 1.8, .34, { fontSize: 14, bold: true, valign: 'middle' });
  [['Where you save', 'r'], ['Where quality can drop', 'd'], ['AI model', 'm'], ['Ordinary code', 'p']].forEach(([t, k], i) => { const x = [2.7, 4.9, 7.7, 9.6][i]; s.addShape(S.ROUNDED_RECTANGLE, { rectRadius: .04, x, y: 6.15, w: .3, h: .2, fill: { color: KIND[k][0] }, line: { color: KIND[k][1], width: 1.25 } }); T(s, t, x + .42, 6.08, 2.2, .34, { fontSize: 14, valign: 'middle' }); }); }

// ---------------------------------------------------------------- choose
section('Choose');
{ const s = slide('Start from where the money goes', 'Find your situation in the left column. The right column is the thing to watch. Before any of these, ask whether the step needs a model at all. A rule, a search or a form can be free.');
  table(s, [['What you see in your bill', 'Try first', 'Watch for'], ['The same long instructions in every request', '3. Prompt caching', 'Something at the top that changes'], ['Prompts full of old rules and documents', '1. Shorter prompts', 'A cut fact that mattered'], ['Long answers that people skim', '2. Shorter answers', 'Hard questions that need reasoning'], ['Many people asking the same thing', '4. Answer caching', 'Similar questions, different answers'], ['Reports or labels that nobody waits for', '7. Batching', 'Results that arrive late, or not at all'], ['A large model doing simple work', '5. Smaller models', 'Hard cases hidden by a good average'], ['Easy and hard requests mixed together', '6. Routing', 'A router that loses to one good model'], ['One narrow task with most of the traffic', '8. Fine-tuning', 'Upkeep, and new models that catch up'], ['Heavy traffic, day and night', '9. Own servers', 'Idle hours and staff time']], .6, 1.4, 12.13, [5, 2.9, 4.23], { rowH: .51, fs: 16 }); }

{ const s = slide('Find the biggest line in the bill before you cut', 'This is an invented help assistant with 300,000 requests a month on Claude Opus 5.6 at list prices. Each request has 6,000 fixed tokens, 1,500 variable tokens and 500 output tokens. 60 percent of the bill is the same text sent again and again. Shortening the answers would miss the point. For agents, look at the most expensive runs: in one Anthropic test of 20 research problems, two used 43 percent of the money.');
  T(s, 'Monthly bill of an invented help assistant, $12,000 in total', .6, 1.45, 7.2, .4, { color: MUT });
  barChart(s, { title: 'Monthly bill by part, in dollars', labels: ['Instructions, tools', 'Question, documents', 'Answers'], series: ['Dollars'], values: [[7200, 1800, 3000]], hi: [0], unit: '', pre: '$', dp: 0, max: 9000 }, .5, 1.9, 7.4, 2.9, { layout: { x: .29, y: .03, w: .66, h: .94 } });
  T(s, '60% is the same text, sent 300,000 times', .6, 5.0, 7.2, .4, { fontSize: 20, bold: true, color: AG }); T(s, 'Shorter answers would miss the point. Caching would not.', .6, 5.45, 7.2, .4, { color: MUT });
  head(s, 'Record for every request', 8.3, 1.5, 4.4); bullets(s, ['The feature and the customer', 'Tokens in, cached and out', 'The model and its reasoning setting', 'Steps and retries', 'Whether the task was solved'], 8.3, 1.98, 4.4, 2.3);
  head(s, 'For agents', 8.3, 4.5, 4.4); T(s, 'Look at the most expensive runs. In one test of 20 problems, two used 43% of the money.', 8.3, 4.95, 4.4, 1.1);
  src(s, 'Calculated by this playbook at the list prices of Claude Opus 5.6, December 2026. Agent figure: Anthropic, 2026.'); }

// ---------------------------------------------------------------- the nine
section('The nine methods');
A.forEach(a => { const s = slide(a.title, a.notes);
  T(s, `${a.n} of 9  ·  ${a.name}  ·  ${a.where}`, .6, .16, 8, .26, { fontSize: 12, bold: true, color: AG });
  diagram(s, a, 1.35 + (3.35 - a.h * K) / 2);
  head(s, 'Worth it when', .6, 4.95, 4); bullets(s, a.use, .6, 5.36, 4.05, 1.1, { fontSize: 14 });
  head(s, 'Not worth it when', 4.75, 4.95, 4); bullets(s, a.avoid, 4.75, 5.36, 3.85, 1.1, { fontSize: 14 });
  T(s, a.stat, 8.75, 4.86, 4, .55, { fontSize: 28, bold: true, color: AG, valign: 'middle' }); T(s, a.statText, 8.75, 5.45, 3.98, .95, { fontSize: 14 });
  src(s, 'Source: ' + a.short); });

// ---------------------------------------------------------------- compare
section('Compare and check');
{ const s = slide('Start where the saving is high and the risk is low', 'Compare the risk column with the saving column. Prompt caching and batching come first because the model and the text stay the same. The ratings are this playbook’s, not measurements.');
  table(s, [['', 'Possible saving', 'Time to try it', 'Risk to quality', 'Best for', 'Main weakness'], ...A.map(a => [`${a.n}. ${SHORT(a)}`, a.calls, a.speed, a.index, a.best, a.weak])], .6, 1.4, 12.13, [2.1, 1.95, 1.5, 1.5, 2.6, 2.48], { rowH: .51, fs: 12.5 });
  src(s, 'Typical cases, rated by this playbook. Not measurements.'); }

{ const s = slide('A lower bill can hide a higher cost', 'These are the usual ways a saving turns out not to be one. The status line result, the length limit result and the price step are Anthropic’s own figures for its own models. The reasoning result is for a 2024 model, without examples in the prompt. The router figure is performance relative to the best single model. Also watch the number of tasks: if the bill and the solved tasks both fall by 30 percent, you saved nothing.');
  table(s, [['What goes wrong', 'What was found', 'Quick test'], ['The cache never works', 'A status line at the top made every request save everything again', 'Are cached tokens above zero?'], ['Answers are cut off', 'A higher length limit raised solved tasks from 58% to 76%', 'Count answers that hit the limit'], ['Reasoning is squeezed out', 'Very short reasoning cut a math score from 90% to 66%', 'Score hard questions separately'], ['The router loses', 'One did 24.7% worse than the best single model', 'Compare with one good model'], ['The servers wait', 'Tokens cost 24 times more at 1 request a second', 'Divide by the tasks solved'], ['A price step is crossed', 'Haiku 5.5 costs 5 times more above 100,000 tokens', 'Look for very long requests']], .6, 1.4, 12.13, [3.1, 5.7, 3.33], { rowH: .66, fs: 15 });
  src(s, 'Sources: Anthropic, 2026, on its own models. Xu and others, 2025. Li and others, 2026. Patil, 2026.'); }

{ const s = slide('Two points of quality can cost more than you save', 'In the invented example, a smaller model saves $6,000 a month on 300,000 requests. The bars show how far the share of solved tasks may fall before failures eat that saving. The formula is 100 times the monthly saving, divided by requests times the cost of a failure. The Anthropic comparison counts tokens only, on part of SWE-bench Pro: twice the token price came to about 7 percent more per solved task.');
  T(s, 'Points of quality you can lose before a $6,000 saving is gone, by the cost of one failure', .6, 1.45, 7.2, .6, { color: MUT });
  barChart(s, { title: 'Points you can lose, by the cost of one failure', labels: ['5 cents', '25 cents', '$1', '$5', '$20'], series: ['Points'], values: [[40, 8, 2, .4, .1]], hi: [2], unit: '', dp: 1, max: 47 }, .5, 2.1, 7.4, 4.15, { layout: { x: .15, y: .03, w: .78, h: .94 } });
  head(s, 'Count all of the cost', 8.3, 1.5, 4.4); T(s, 'The AI bill, plus the failed tasks times what a failure costs you', 8.3, 1.95, 4.4, .8, { color: MUT });
  head(s, 'A pricier token can be a fair deal', 8.3, 2.95, 4.4); T(s, 'Opus 5.5 costs twice as much per token as Sonnet 5.5. At low effort it cost only 7% more per solved coding task.', 8.3, 3.4, 4.4, 1.1, { color: MUT });
  head(s, 'To find your number', 8.3, 4.65, 4.4); bullets(s, ['Follow ten failures', 'Use a low and a high guess', 'Never average serious mistakes'], 8.3, 5.1, 4.4, 1.2);
  src(s, 'Bars calculated by this playbook: 300,000 requests a month. Model comparison: Anthropic, 2026, testing its own models.'); }

{ const s = slide('Savings overlap, so they never add up', 'Each method works on what the others have left over. Added up, these six savings would come to 170 percent, which is impossible. Together they save 90 percent. Shorter text means both prompts and answers. The first four need no change of model and already save 71 percent. The order changes the size of each step, but not the end result.');
  T(s, 'Monthly bill as methods are added one by one, invented example', .6, 1.45, 7.6, .4, { color: MUT });
  barChart(s, { title: 'Monthly bill as methods are added, in dollars', labels: ['Today', 'Prompt caching', '+ Batching', '+ Shorter text', '+ Answer caching', '+ Routing'], series: ['Dollars'], values: [BILLS.filter((_, i) => i !== 3)], hi: [1, 2, 3, 4, 5], unit: '', pre: '$', dp: 0, max: 14000 }, .5, 1.85, 7.6, 4.4, { layout: { x: .26, y: .03, w: .69, h: .94 } });
  T(s, '170%', 8.5, 1.45, 2, .6, { fontSize: 34, bold: true, color: MUT }); T(s, 'if you add the six savings', 8.5, 2.05, 4.2, .35, { color: MUT });
  T(s, '90%', 8.5, 2.6, 2, .6, { fontSize: 34, bold: true, color: AG }); T(s, 'what they really save together', 8.5, 3.2, 4.2, .35, { color: MUT });
  head(s, 'Work well together', 8.5, 3.9, 4.2); bullets(s, ['Prompt caching + batching', 'Smaller model + repeat on failure'], 8.5, 4.32, 4.2, .75);
  head(s, 'Get in each other’s way', 8.5, 5.15, 4.2); bullets(s, ['Routing + prompt caching', 'Own servers + answer caching'], 8.5, 5.57, 4.2, .75);
  src(s, 'Calculated by this playbook. The workload is invented and the token prices are real, from December 2026.'); }

{ const s = slide('Worked example: the lowest bill is not the lowest cost', 'This calculator is in the repository, and it runs offline with Python. The traffic, the quality losses and the cost of a failure are invented. Only the token prices are real. The smaller model halves the bill, but three points of quality cost more than that. All six methods together give the lowest bill, and still lose to the four that keep the same model. Replace every number with your own before you decide anything.');
  table(s, [['300,000 requests, $1 for each failure', 'AI bill', 'Saved', 'Solved', 'Total cost'], ['Today', '$12,000', '', '90.0%', ''], ['Smaller model', '$6,000', '50%', '87.0%', '+$3,000'], ['Own servers', '$7,580', '37%', '86.0%', '+$7,580'], ['Prompt caching', '$6,024', '50%', '90.0%', '−$5,976'], ['Six methods, with routing', '$1,177', '90%', '88.4%', '−$6,023'], [{ text: 'Four methods, same model', options: { color: AG } }, ...['$3,428', '71%', '90.0%', '−$8,572'].map(t => ({ text: t, options: { bold: true, color: AG } }))]], .6, 1.5, 7.9, [3.7, 1.05, .95, 1, 1.2], { rowH: .6, fs: 15, right: true });
  T(s, '−$8,572', 9, 1.5, 3.7, .7, { fontSize: 38, bold: true, color: AG }); T(s, 'a month, from caching, batching, shorter prompts and shorter answers', 9, 2.3, 3.7, .9, { color: MUT });
  head(s, 'Why the lowest bill loses', 9, 3.6, 3.7); T(s, 'It saves $2,251 more, but solves 1.6 points fewer tasks. Those failures cost $4,800.', 9, 4.05, 3.7, 1.1, { color: MUT });
  T(s, 'python3 src/example/cost.py', 9, 5.45, 3.75, .35, { fontSize: 14, bold: true, fontFace: 'Courier New' });
  src(s, 'Invented traffic, quality losses and failure cost. Real list prices from 23 December 2026. Total cost: change in the bill plus failures.'); }

{ const s = slide('Three things to do this week', 'These steps need no new tools. When a new model or price list arrives, start again. Something you built to save money last year may now cost more than the simple solution.', 'Closing');
  [['Split the bill', 'By feature, and by tokens in, cached and out. Find the biggest line'], ['Turn on caching', 'Move what changes to the end of the prompt. Check that cached tokens are above zero'], ['Price one failure', 'Follow ten of them. Then you know how many points of quality you can afford to lose']].forEach(([a, b], i) => { const x = .7 + i * 4.05; s.addShape(S.ROUNDED_RECTANGLE, { rectRadius: .06, x, y: 2.1, w: 3.75, h: 3.1, fill: { color: BG }, line: { color: BG, width: .5 } }); s.addText(String(i + 1), { shape: S.ROUNDED_RECTANGLE, rectRadius: .08, x: x + .3, y: 2.4, w: .55, h: .55, fill: { color: HU }, line: { color: HU, width: .5 }, fontSize: 16, bold: true, color: BG, align: 'center', valign: 'middle', margin: 0 }); T(s, a, x + .3, 3.2, 3.2, .4, { fontSize: 20, bold: true }); T(s, b, x + .3, 3.72, 3.15, 1.3, { fontSize: 16, color: MUT }); });
  T(s, 'Pseudocode, failure tables, checklist and all sources: AI-cost-playbook.pdf', .7, 6.15, 11.9, .4, { fontSize: 16, color: BG }); }

{ const s = slide('Sources', 'Many of these studies tested models that have since been replaced, and they use different tests, so do not compare numbers across slides. Anthropic and OpenAI sell AI models. The PDF lists all 17 sources.');
  const D = 'https://platform.claude.com/docs/en/', L = [['Jiang and others, 2023 (shorter prompts)', '2310.05736'], ['Xu and others, 2025 (short reasoning)', '2502.18600'], ['Anthropic, 2026 (cost and intelligence)', D + 'about-claude/models/optimizing-for-cost-and-intelligence'], ['Lumer and others, 2026 (prompt caching)', '2601.06007'], ['Regmi and Pun, 2024 (answer caching)', '2411.05276'], ['Anthropic (prices, 23 December 2026)', D + 'about-claude/pricing'], ['Ong and others, 2025 (routing)', '2406.18665'], ['Li and others, 2026 (routers compared)', '2601.07206'], ['OpenAI (batching)', 'https://developers.openai.com/api/docs/guides/batch'], ['Anthropic (batching)', D + 'build-with-claude/batch-processing'], ['Zhao and others, 2024 (fine-tuning)', '2405.00732'], ['Patil, 2026 (own servers)', '2606.11690'], ['Pan and others, 2025 (own hardware)', '2509.18101'], ['Kapoor and others, 2024 (agent costs)', '2407.01502']];
  L.forEach(([t, u], i) => { const url = u.startsWith('http') ? u : 'https://arxiv.org/abs/' + u; T(s, [{ text: t, options: { bold: true, breakLine: true } }, { text: url.replace(/https:\/\/(www\.)?/, '').replace(/platform\.claude\.com\/docs\/en\/.*\//, 'platform.claude.com/…/').replace(/\/$/, ''), options: { hyperlink: { url }, color: AG } }], .6 + Math.floor(i / 7) * 6.2, 1.35 + i % 7 * .61, 5.95, .52, { fontSize: 13 }); });
  T(s, [{ text: 'The grouping, ratings, thresholds and order of steps are this playbook’s recommendations, not findings from these sources.', options: { breakLine: true } }, { text: 'This is an independent project, not affiliated with, sponsored by or endorsed by any organization or project named in it.', options: { bold: true } }], .6, 5.95, 12.1, .7, { fontSize: 13, color: MUT }); }

// ---------------------------------------------------------------- write
async function workbook(chartXml) {
  const pts = (x, tag) => [...((x.match(new RegExp(`<c:${tag}>[\\s\\S]*?</c:${tag}>`)) || [''])[0]).matchAll(/<c:pt idx="\d+">\s*<c:v>([^<]*)<\/c:v>/g)].map(m => m[1]);
  const series = chartXml.match(/<c:ser>[\s\S]*?<\/c:ser>/g), cats = pts(series[0], 'cat'), vals = series.map(x => pts(x, 'val'));
  const str = (ref, t) => `<c r="${ref}" t="inlineStr"><is><t>${t}</t></is></c>`, col = i => String.fromCharCode(66 + i);
  const rows = [str('A1', 'Category') + series.map((x, i) => str(col(i) + 1, pts(x, 'tx')[0])).join(''), ...cats.map((c, r) => str('A' + (r + 2), c) + vals.map((v, i) => `<c r="${col(i)}${r + 2}"><v>${v[r]}</v></c>`).join(''))];
  const H = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>', M = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main', R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships', PR = 'http://schemas.openxmlformats.org/package/2006', CT = 'application/vnd.openxmlformats-officedocument.spreadsheetml', o = { createFolders: false }, w = new JSZip();
  w.file('[Content_Types].xml', `${H}<Types xmlns="${PR}/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="${CT}.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="${CT}.worksheet+xml"/><Override PartName="/xl/styles.xml" ContentType="${CT}.styles+xml"/></Types>`, o);
  w.file('_rels/.rels', `${H}<Relationships xmlns="${PR}/relationships"><Relationship Id="rId1" Type="${R}/officeDocument" Target="xl/workbook.xml"/></Relationships>`, o);
  w.file('xl/workbook.xml', `${H}<workbook xmlns="${M}" xmlns:r="${R}"><sheets><sheet name="Sheet1" sheetId="1" r:id="rId1"/></sheets></workbook>`, o);
  w.file('xl/_rels/workbook.xml.rels', `${H}<Relationships xmlns="${PR}/relationships"><Relationship Id="rId1" Type="${R}/worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Type="${R}/styles" Target="styles.xml"/></Relationships>`, o);
  w.file('xl/styles.xml', `${H}<styleSheet xmlns="${M}"><fonts count="1"><font><sz val="11"/><name val="Arial"/></font></fonts><fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills><borders count="1"><border/></borders><cellStyleXfs count="1"><xf/></cellStyleXfs><cellXfs count="1"><xf xfId="0"/></cellXfs></styleSheet>`, o);
  w.file('xl/worksheets/sheet1.xml', `${H}<worksheet xmlns="${M}"><sheetData>${rows.map((r, i) => `<row r="${i + 1}">${r}</row>`).join('')}</sheetData></worksheet>`, o);
  return w.generateAsync({ type: 'nodebuffer', compression: 'DEFLATE' });
}

(async () => {
  await p.writeFile({ fileName: OUT });
  const z = await JSZip.loadAsync(fs.readFileSync(OUT)); // pptxgenjs cannot write theme colors, so set them here
  for (const f of Object.keys(z.files).filter(f => /^ppt\/theme\/theme\d+\.xml$/.test(f))) {
    let x = await z.file(f).async('string'); const { name, ...cols } = THEME;
    x = x.replace(/<a:clrScheme[\s\S]*?<\/a:clrScheme>/, `<a:clrScheme name="${name}">` + ['dk1', 'lt1', 'dk2', 'lt2', 'accent1', 'accent2', 'accent3', 'accent4', 'accent5', 'accent6', 'hlink', 'folHlink'].map(k => `<a:${k}><a:srgbClr val="${cols[k]}"/></a:${k}>`).join('') + '</a:clrScheme>');
    z.file(f, x); }
  const dropFolders = zip => Object.keys(zip.files).filter(f => zip.files[f].dir).forEach(f => { delete zip.files[f]; });
  // pptxgenjs points bar and line charts at a third axis that it never declares
  for (const f of Object.keys(z.files).filter(f => /^ppt\/charts\/chart\d+\.xml$/.test(f))) {
    const x = await z.file(f).async('string'), known = new Set([...x.matchAll(/<c:(?:cat|val|ser|date)Ax>\s*<c:axId val="(\d+)"/g)].map(m => m[1]));
    // Keynote rejects the workbook pptxgenjs embeds and then draws no chart, so write a minimal one from the same data
    const rel = await z.file(f.replace('charts/', 'charts/_rels/') + '.rels').async('string');
    z.file('ppt/embeddings/' + rel.match(/embeddings\/([^"]+\.xlsx)/)[1], await workbook(x));
    z.file(f, x.replace(/<c:axId val="(\d+)"\/>/g, (m, id) => known.has(id) ? m : '')); }
  // pptxgenjs can give two shapes on a slide the same id
  for (const f of Object.keys(z.files).filter(f => /^ppt\/slides\/slide\d+\.xml$/.test(f))) {
    let n = 0; z.file(f, (await z.file(f).async('string')).replace(/(<p:cNvPr id=")\d+"/g, (m, a) => `${a}${++n}"`)); }
  dropFolders(z);
  fs.writeFileSync(OUT, await z.generateAsync({ type: 'nodebuffer', compression: 'DEFLATE' })); console.log('wrote', OUT);
})();
