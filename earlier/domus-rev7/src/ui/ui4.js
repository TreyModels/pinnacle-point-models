/* ---------- notes ---------- */
function buildNotes() {
  $('#notes').innerHTML = `
  <div><h2>What one year looks like</h2>
  <p>One tick is one year. By default twelve bands sit on a small map, joined by nearby ties that are often in use and long ties that are used less. Every year, in this order:</p>
  <ol>
    <li>The climate moves. Food around each band swings, and the climate regime flips now and then. A flip cuts the value of practices tuned to the old regime to a fifth.</li>
    <li>Each band sorts the practices it can reach: carried by someone in the band, carried in a partner band that is in contact this year, or held as a trace at the site.</li>
    <li>Adults, elders and children who are not yet fully released produce food. Skilled people produce more, with diminishing returns. Output per person falls as a band gets crowded.</li>
    <li>Food is shared by need. A shortfall raises mortality, most of all for infants.</li>
    <li>Surplus is split. Cooperative provisioning sets how much of it can be pooled for other people's children, and the development share sets how much of the pooled part frees children from foraging. Everything else pays for births.</li>
    <li>Children and adolescents spend their free time learning. Adolescents put part of it into exploring. Adults do a little of both. A learner picks among reachable practices, weighting by value per unit of learning cost, with a pull toward common ones. Learning has to be finished, and a failed attempt wastes the time.</li>
    <li>Exploring can produce a new practice. It is either fresh and cheap, or an improvement built from two things the explorer knows. Improvements cost more to learn and are worth more. A learner who already knows a parent pays only for the difference.</li>
    <li>Young women move between bands that are in contact and carry what they know. A crowded band sends settlers to an empty neighbor.</li>
    <li>Carriers leave traces at their site, in proportion to how material each practice is. Traces fade. A practice is lost when nobody carries it and no trace remains.</li>
  </ol></div>

  <div><h2>Paper term to model variable</h2>
  <table>
    <thead><tr><th>In the paper</th><th>In the model</th></tr></thead>
    <tbody>
    <tr><td>Release</td><td>Cooperative provisioning, development share, dependency window and exploring share. Together they set slack, the share of a child's foraging time that is freed for learning and exploring.</td></tr>
    <tr><td>Developmental carrying capacity (§4)</td><td>Resources a population can sustain per learner across development. The page shows development resources per learner (pooled food per dependent per year) and learning budget per child (free learning units per year times years of dependency). The share of surplus sent to development is a lever that sets this budget; it is not the budget itself.</td></tr>
    <tr><td>Upkeep crowding out exploration (§11)</td><td>An adolescent's exploring share is cut in proportion to the cost-weighted share of the band's common practices (known by at least half its adults) that the adolescent has not yet mastered, scaled by the upkeep slider.</td></tr>
    <tr><td>Accessible, interpretable records (§11)</td><td>Stored traces can be relearned at an efficiency set by the stored-traces-usable slider, and a traced practice is not treated as unknown by the conformity pull.</td></tr>
    <tr><td>Exploratory slack (§6)</td><td>Adolescent slack times the exploring share sets the yearly chance of a new practice. Adults explore at a small fixed rate.</td></tr>
    <tr><td>Capture (§3)</td><td>The share of practices whose originator died between 30 and 430 years ago that were still alive 30 years after that death. This is the paper's definition, measured on the run.</td></tr>
    <tr><td>Copying fidelity, carriers, reach, teaching, storage (§3, §5)</td><td>Copy fidelity is the chance a finished attempt works. Carriers are counted per band. Reach is the yearly use of ties. Teaching speeds learning from a carrier in the same band. Storage is the chance per year that a carried practice leaves a trace.</td></tr>
    <tr><td>The substrate is a product of earlier cycles (§3)</td><td>Practices of three kinds, teaching, storage and exchange, raise those capacities in the band that retains them. The strength of this loop is the slider called culture builds its own capture tools.</td></tr>
    <tr><td>Installation and scaffolding (§3)</td><td>Skill acquired by a learner stays with the learner. Stored traces and teaching act as scaffolds. The outputs do not separate the two.</td></tr>
    <tr><td>Fire (§7)</td><td>A cooking bonus to output and extra fireside hours that speed learning and keep long ties in use. The model has no narrative variable.</td></tr>
    <tr><td>Refugia and climate (§2, §8)</td><td>Bands differ in richness. Variability sets the size of food swings and the flip rate of the climate regime.</td></tr>
    <tr><td>Genetic accommodation (§10)</td><td>A reduced form. The dependency window and copy fidelity drift toward higher values over about 600 years, in proportion to the repertoire adults carry. There is no inheritance of individual traits.</td></tr>
    <tr><td>The threshold model (§11)</td><td>There is no equation in the code. The stock of practices, the loss rate and the survival of new variants all come from what individuals do, and the Experiments tab tests what follows.</td></tr>
    </tbody></table></div>

  <div><h2>Measures</h2>
  <p><b>Skill capital</b> is the mean, over adults, of the summed boost of the practices they know. An improvement replaces the value of its parents in a person who knows both. <b>Ratchet depth</b> is the longest chain of improvements still in use. <b>Practices in use</b> counts everything carried or stored, including shallow ones. <b>Learning budget per child</b> multiplies free learning units per year by the years of dependency. Numbers are illustrative and are not fitted to any data.</p></div>

  <div><h2>What the model leaves out</h2>
  <p>Language as a system, and large-scale cooperation among unrelated adults (the part of the argument Turchin's multilevel selection covers). Sex differences in adolescence. Real Pleistocene population sizes, dates and durations, since a year here is a stand-in for a generation-scale step. Neanderthal genomics. The content of symbolic practices. Skill decay within a lifetime. Inheritance of individual traits, so selection appears only through the accommodation drift. The Small networks scenario is a stress test of the network argument and does not claim to represent Neanderthals, where the evidence is contested.</p></div>`;
}

/* ---------- boot ---------- */
function initTabs() {
  const tabs = $$('.tab');
  const show = (id) => {
    tabs.forEach(t => t.setAttribute('aria-selected', t.id === 'tab-' + id ? 'true' : 'false'));
    $$('.pane').forEach(p => p.hidden = p.id !== 'pane-' + id);
    if (id === 'sim' && model) { refresh(); }
    if (id !== 'sim') { running = false; setPlay(); }
    history.replaceState(null, '', '#' + id);
  };
  tabs.forEach(t => t.addEventListener('click', () => show(t.id.slice(4))));
  tabs.forEach((t, i) => t.addEventListener('keydown', (e) => { if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { const n = tabs[(i + (e.key === 'ArrowRight' ? 1 : tabs.length - 1)) % tabs.length]; n.focus(); n.click(); } }));
  const h = (location.hash || '').slice(1); if (['exp', 'notes'].includes(h)) show(h);
}
function redrawAll() { ALL_CHARTS.forEach(c => c.draw()); if (model && !$('#pane-sim').hidden) drawMap(); }
function boot() {
  buildControls(); initCharts(); initMapUI(); initSimUI(); buildExpCards(); buildNotes(); initTabs();
  $('#runAll').addEventListener('click', runAll);
  startModel(500);
  running = true; setPlay();
  requestAnimationFrame(frame);
  try { matchMedia('(prefers-color-scheme: dark)').addEventListener('change', redrawAll); } catch (e) { /* older browsers */ }
  new MutationObserver(redrawAll).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(redrawAll);
}
boot();
