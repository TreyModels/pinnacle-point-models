"""Map every existing ledger claim to its available audit evidence and publication caveat."""
import csv,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
FAMILIES={
'RR':('Archived review replay + seed blocks + fresh pilot','Use earned payoffs; discovery, individual life histories and prestige scores remain modeled assumptions.'),
'P16':('Archived review replay + seed blocks + noise pilot','Formula and annual glimpse create much of the contrast; use descriptive sensitivity.'),
'P17':('Archived table reproduced + seed blocks','Conditional rejection in P17; the two P21 implementations differ in lore dynamics.'),
'P18':('Archived tables rendered + 1,920 fresh record simulations','Synthetic observation process; report effort and sampling priors explicitly.'),
'P19':('Archived table reproduced + seed blocks + saved-world replay','Story priority and fivefold transfer rate are assumptions; living rite claim fails.'),
'P20':('Archived 1,092-world table reproduced + P20b partial rerun','Fixed cycle lock and unequal visibility are decisive; hold historical numeracy mechanism.'),
'P21':('Two independently implemented archives reproduced + fresh seed grid + saved-world replay','Cue-identifying traces are effective under difficult search; floor, mark decay and blind trust matter.'),
'P21b':('Archived table reproduced + seed blocks; P21 fresh trace/decoy stress','Step between q=0 and .1 remains unresolved, and q_point=1 can trap search.'),
'P22':('Archived table reproduced + seed blocks + 24 fresh cells','Return interval, cue strength, autocorrelation, learning age and per-event risk determine payoff.'),
'E1':('Archived table reproduced + seed blocks + 6 fresh cells','Rehearsal/retention function and event-loss severity are assumed; model threshold only.'),
'E2':('Archived table reproduced + seed blocks + 2 saved-world replays','Clock advantage depends on drift/reading error and vanishes at a story ceiling.'),
'E3':('Archived table reproduced + seed blocks + 48 fresh opacity worlds + E3b/E3c extensions','Quantitative teaching lift is contextual; hidden branch count and feedback are assumptions.'),
'ST':('Both archival extraction variants compared + existing leave-Turbo-out + counts reproduced','No numerical, matched layer-to-distance data; transport and preservation remain confounded.'),
'EA':('Both extraction variants checked + preservation/reference-rate sensitivity','Early/late and spatial comparisons are comparator-dependent; missing excavation effort unresolved.'),
'BE':('Design proposal only','No behavioral study conducted; prospective test.')}
SPECIAL={
'RR-03':'High knowledge holdings can persist even at zero modeled food reward; do not identify carriers with a successful forecasting institution.',
'RR-09':'Added 1.5x ratio and discovery-rate pilot, zero food payoff despite numerous full-piece holders.',
'RR-10':'Per-person childhood window still unimplemented; retain only the conditional, fixed-window result.',
'RR-11':'Evolved-window null retains model caveat on band-level adult learning rate.',
'RR-12':'Exposure gate initially locks out shore visits; low exploratory exposure partly restores access. Original mobility contrast is conditional.',
'RR-13':'New exposure-gated residence and earned calendar checks put payoff near zero in tested settings.',
'RR-16':'Removing fission and shocking both food sources sharply reduces the apparent coast refuge; conditional only.',
'RR-17':'New shock follow-up shows zero to very small calendar contribution with discovery gating.',
'RR-18':'Recovery depends on fission and exploration; hold long-term recovery claim.',
'P18-09':'Dense joint effort gives 5.8% global-continuous and 12.5% patchy false-gap rates; original under-5% bar still unmet here.',
'P18-10':'Fresh balanced accuracy .56–.63 across four designs; original 80% goal still missed.',
'P20-01':'Original exact replay; partial realistic-drift test 1/11 stable and no-drift visible 11/11. Hold until full P20b.',
'P20-07':'Original parameter sweep omitted realistic menstrual drift and matched clock visibility; partial new failure requires qualification.',
'E3-01':'Published measurement used as external benchmark; no source-data reanalysis of teaching experiment in this audit.',
'E3-02':'Published measurement used as external benchmark; no source-data reanalysis of teaching experiment in this audit.',
'E3-03':'Published measurement used as external benchmark; no source-data reanalysis of teaching experiment in this audit.',
'E3-04':'Published measurement and chain trend are external benchmark rather than simulated result.',
'EA-04':'Apollo deficit survives at half or quarter effective effort versus late Diepkloof, but not half effort versus early Diepkloof.',
'EA-05':'Early Diepkloof deficit loses significance with half effective preservation; Klipdrift survives half but fails quarter.',
'EA-06':'No new post-HP fragment counts; unresolved.',
'EA-07':'Missing counts preclude test.',
'EA-08':'Spatial and onset differences survive selected comparators; preservation sensitivity weakens the blanket conclusion.',
'ST-05':'Literature gap in archived search; no new systematic growth-band literature search performed.',
'ST-06':'Future empirical validation; no data produced.',
'P17-12':'Novelty claim from earlier search; not independently reviewed for publication.'}
with (ROOT/'results/robustness/claim_audit.csv').open('w',newline='') as file:
    writer=csv.writer(file,lineterminator='\n'); writer.writerow(['claim_id','original_ledger_claim','audit_evidence','publication_caveat'])
    for line in (ROOT/'docs/paper/ledger.md').read_text().splitlines():
        if not re.match(r'^\| [A-Za-z0-9]+(?:-[A-Za-z0-9]+)+ \|',line): continue
        row=[x.strip() for x in line.strip('|').split('|')]; id,claim=row[:2]; family=id.split('-')[0]; evidence,note=FAMILIES[family]
        writer.writerow([id,claim,evidence,SPECIAL.get(id,note)])
