import EventDir, IndentForm, YAMLForm
import yaml

categories = yaml.load (u'''
AADEBUG: cs.SE
AAIM: [cs.DS, cs.CE]
ACS: cs
ADG: [cs.CG, cs.AI]
ALENEX: [cs.DS, cs.SE]
ALGO: cs.DS
ALGORITMY: cs.CE
ALICE: cs.DS
ALT: cs.LG
AMS-Spring-Eastern: math
ANALCO: [cs.DS, cs.DM]
AofA: cs.DS
APPROX: cs.DS
ARACNE: [cs.DS, cs.NI]
ASCM: [cs.SC, cs.AI]
ASIAN: cs
ASM: cs.LO
ATMOS: [cs.DS, cs.NA]
AWOCA: [cs.DS, cs.DM]
BCTCS: [cs.LO, cs.CC, cs.DS]
BIFFF: art.movies
BRIDGES: art.science
C&O@40: [math.CO, math.OC]
CAAN: [cs.DS, cs.NI]
CanaDAM: [cs.DM, cs.DS]
CASC: [cs.SC, cs.CE]
CASPT: cs.NA
CATS: [cs.LO, cs.DS, cs.CC]
CBGI: cs.CE
CCA: cs.CC
CCG: [cs.CG, math.MG]
CCCG: [cs.CG, math.MG]
CGA: [cs.CG, cs.CE]
CGAL: [cs.CG, cs.MS]
CGames: cs.GT
CGC: cs.CG
CGDay: cs.CG
CGenetics: cs.CE
CGIM: cs.GR
CGTC: [math.CO, cs.DM, cs.DS]
CGTDG: [math.CO, math.MG]
CGW: cs.CG
CHI: cs.HC
CIAC: [cs.DS, cs.CC]
CiE: cs.LO
CIR: cs.IR
CIRM-DONET: math.CO
CISST: cs.GR
CO: cs.NA
COCOA: math.OC
COCOON: [cs.DS, cs.DM]
ComAl: cs.DS
CombinaTexas: math.CO
COMBINATORICS: math.CO
Complexity: cs.CC
CPM: cs.DS
CRYPTO: cs.CR
CSL: cs.LO
CT: [cs.DS, math.AT]
CTW: [math.CO, math.OC, cs.DM, cs.DS]
DAG: cs.CG
Dagstuhl: cs.GL
DCC: cs.IT
DCG: [cs.CG, math.MG]
DGCI: cs.CG
DGW: cs.DS
Diagrams: [science, art.drawing]
DIMACS Intrinsic: cs.CC
DIMACS Processing: cs.IR
DLT: cs.LO
DM: math.CO
DM-CCG: [math.CO, cs.DM]
DMTCS: [cs.LO, cs.DS, cs.DM, math.CO]
DNA: cs.CE
DutchCG: cs.CG
ECCO: cs.NA
EDM: math.CO
EGC: cs.CG
EQIS: quant-ph
Erdos: math.CO
ESA: cs.DS
EURO: [math.OC, cs.NA]
EuroCG: cs.CG
EuroComb: math.CO
EuroGraphics: cs.GR
FCRC: cs
FCT: [cs.DS, cs.CC]
Feynman: physics
FOCS: [cs.CC, cs.DS]
FPSAC: math.CO
FSTTCS: [cs.LO, cs.DS, cs.CC]
FUN: cs.DS
G4G: math, art.puzzles, art.magic
GameTheory: math.CO
GAS: art.glass
GD: [cs.CG, art.drawing]
GeoD: cs.CG
GEOM Uncertainty: cs.CG
GeomFest: math.MG
GI: cs.GR
GO: [math.OC, cs.NA]
GRACO: [math.CO, cs.DM, cs.DS]
GRAPP: cs.GR
GTD: math.CO
GTEC: cs.GT
HPOPT: [math.OC, cs.NA]
HUMA: math.HO
HYPERTEXT: cs.IR
ICALP: [cs.CC, cs.DS, cs.LO]
ICCAM: [cs.CE, math.NA]
ICCI: cs
ICCM: math
ICCS: cs.CE
ICDT: cs.DB
ICES: cs.CE
ICGT: math.CO
ICHC: cs.GL
ICIP: cs.CV
ICM: math
ICO: math.OC
ICORS: math.ST
ICTCS: [cs.LO, cs.DS, cs.CC]
IFIP TCS: [cs.LO, cs.DS, cs.CC]
IMACS: [cs.CE, math.NA]
IMR: [cs.CG, cs.CE]
INDOCRYPT: cs.CR
INFOCOM: [cs.NI, cs.IT]
INOC: [math.OC, cs.NA]
INTEGERS: math.CO
Intuitive Geometry: math.MG
IPCO: [math.OC, cs.NA]
ISAAC: cs.DS
ISAMA: art.science
ISMB: cs.CE
ISMP: math.OC
ISR: cs.RO
ISSAC: cs.SC
ITCC: cs.IT
IV: cs.HC
IWCIA: cs.CV
IWPEC: cs.DS
JCDCG: [cs.CG, math.MG]
JGA: cs.CG
JHSDMIA: [math.CO, cs.DM]
JIG: cs.CG
JIM: cs.DS
JMM: math
Klee-Grunbaum Festival of Geometry: cs.MG
KNOTS: cs.GT
KSIAM: cs.CE
KyotoCGGT: [cs.CG, math.MG]
LATA: cs.CC
LATIN: [cs.DS, cs.CC, cs.LO]
Lehmer: math.NT
LICS: cs.LO
LSD: [cs.DS, cs.IR]
Math: math
MathFest: math
MathInfo: [math.CO, cs.DM, cs.DS]
MFCS: [cs.DS, cs.CC, cs.LO]
MIGHTY: math.CO
MOPTA: [math.OC, cs.NA]
MOSAIC: art.science
NYPP: art.puzzles
ODSA: cs.DS
OLA: cs.DS
OP: [math.OC, cs.NA]
ORCA: art.origami
Ordal: [math.CO, cs.DS]
OSME: [cs.CG, art.origami]
OUSA: art.origami
PGT: [math.CO, math.PR]
PMS: math.OC
PODS: cs.DB
POPL: cs.PL
PSC: cs.DS
QIP: quant-ph
RA: cs.RO
RANDOM: cs.DS
RealWorld: cs.DS
RECOMB: cs.CE
RIAO: cs.IR
RoboCup: cs.RO
RTGS: math.MG
RWCA: cs.SC
SAIGTC: math.CO
SCC: cs
Search: [cs.DS, cs.IT]
SG: [cs.GR, cs.AI]
Sharir Fest: cs.CG
SIAM AM: math
SIBGRAPI: [cs.GR, cs.CV]
SIGGRAPH: cs.GR
SIROCCO: [cs.DS, cs.NI]
SM: cs.CG
SoCG: [cs.CG, math.MG]
SOCGMA: [cs.CG, cs.CE]
SODA: cs.DS
Southeast Origami Festival: art.origami
SPAA: [cs.DS, cs.DC]
SPIRE: [cs.DS, cs.IR]
SPM: [cs.CG, cs.CE]
STACS: [cs.DS, cs.CC, cs.LO]
StatMech: [cond-mat.stat-mech, math.CO]
STOC: [cs.CC, cs.DS]
SWAT: cs.DS
Symmetry: [art.drawing, math.MG]
TACS: [cs.CC, cs.DS]
TAI: [cs.IT, cs.DS]
TAMC: [cs.CC, cs.DS]
TCC: cs.CR
TOOLS USA: cs.SE
TPR: cs.PL
Twente: [math.CO, math.OC, cs.DM]
UC: cs
UMC: cs
VD: [cs.CG, cs.CE]
VISAPP: cs.CV
WAAAPL: cs.PL
WABI: [cs.DS, cs.CE]
WADS: cs.DS
WAE: [cs.DS, cs.SE]
WAFR: [cs.DS, cs.RO]
WAOA: cs.DS
WCGTC: [cs.DM, cs.DS, math.CO]
WDAS: [cs.DS, cs.DC]
WEA: [cs.DS, cs.SE]
WG: [cs.DM, math.CO]
WINE: [cs.IN, cs.GT]
WPC: cs.DS
WSCG: [cs.GR, cs.CV]
WWW: cs.IN
''')

events = IndentForm.indent_parse_file (IndentForm.default_indent_filename)
events = YAMLForm.convert_eventlist (events)

for event in events:
  acronym = event.acronym_base ()
  cats = categories[acronym]
  event['category'] = cats
  #if not isinstance (cats, list): cats = [cats]
  #event['acronym'] = cats[0] + '/' + event['acronym']
  if 'topic' in event: del event['topic']

yaml_filename = IndentForm.default_indent_filename + '.yaml'
f = open (yaml_filename, 'w')
YAMLForm.format_eventlist (events, f)
f.close ()

dir = EventDir.EventDir (EventDir.default_dir)
dir.populate_from_eventlist (events)
dir.close ()

def show_topics ():
  topiccount = {}
  for e in events:
    topics = e.get ('topic', [])
    if not isinstance (topics, list): topics = [topics]
    for topic in topics:
      topiccount[topic] = topiccount.get (topic, 0) + 1
  for x,y in sorted (topiccount.items ()):
    print '%20s - %d' % (x,y)
#show_topics()
