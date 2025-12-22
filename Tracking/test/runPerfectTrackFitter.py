import os

from Gaudi.Configuration import INFO, DEBUG
from Configurables import AuditorSvc, ChronoAuditor
from Configurables import EventDataSvc
from k4FWCore.parseArgs import parser

# -----------------------------------------------------------
# Arguments
# -----------------------------------------------------------
parser.add_argument("--inputFile",  default="out_perfect_1k.root", help="Input file with PerfectTracks")
parser.add_argument("--outputFile", default="testFitter_perfect.root", help="Fitter output file")
parser.add_argument("--Beta_init",  default=100)
parser.add_argument("--Beta_final", default=0.1)
parser.add_argument("--Beta_steps", default=10)
args = parser.parse_args()

# -----------------------------------------------------------
# IO
# -----------------------------------------------------------
from k4FWCore import IOSvc
io_svc = IOSvc("IOSvc")
io_svc.Input  = args.inputFile
io_svc.Output = args.outputFile

# -----------------------------------------------------------
# Fitter
# -----------------------------------------------------------
from Configurables import GenfitTrackFitter

trackFitter = GenfitTrackFitter(
    "GenfitTrackFitter",

    # ⬇⬇⬇ IMPORTANT: use PerfectTracks ⬇⬇⬇
    tracks_input=["PerfectTracks"],

    Fitted_tracks_electron=["Fitted_tracks_electron"],
    Fitted_tracks_muon=["Fitted_tracks_muon"],
    Fitted_tracks_pion=["Fitted_tracks_pion"],
    Fitted_tracks_kaon=["Fitted_tracks_kaon"],
    Fitted_tracks_proton=["Fitted_tracks_proton"],

    OutputLevel=DEBUG,
)

trackFitter.Beta_init  = args.Beta_init
trackFitter.Beta_final = args.Beta_final
trackFitter.Beta_steps = args.Beta_steps
trackFitter.debug_lvl  = 0

# -----------------------------------------------------------
# Geometry
# -----------------------------------------------------------
from Configurables import GeoSvc
geoservice = GeoSvc("GeoSvc")
geoservice.detectors = [
    os.environ["K4GEO"] + "/FCCee/IDEA/compact/IDEA_o1_v03/IDEA_o1_v03.xml"
]
geoservice.OutputLevel = INFO
geoservice.EnableGeant4Geo = False

# -----------------------------------------------------------
# Application
# -----------------------------------------------------------
from k4FWCore import ApplicationMgr

chra = ChronoAuditor()
audsvc = AuditorSvc()
audsvc.Auditors = [chra]

ApplicationMgr(
    TopAlg=[trackFitter],
    EvtSel="NONE",
    ExtSvc=[geoservice, EventDataSvc("EventDataSvc"), audsvc],
    StopOnSignal=True,
    EvtMax=-1,
    OutputLevel=INFO,
)
