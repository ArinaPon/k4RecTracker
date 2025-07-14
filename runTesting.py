import os

from Gaudi.Configuration import INFO, WARNING, DEBUG

from Configurables import AuditorSvc, ChronoAuditor
from Configurables import EventDataSvc
from Configurables import HiveSlimEventLoopMgr, HiveWhiteBoard, AvalancheSchedulerSvc


################ parser
from k4FWCore.parseArgs import parser

parser.add_argument("--inputFile", default="testTrackFitter.root", help="InputFile")
parser.add_argument("--outputFile", default="test_output.root", help="OutputFile")
parser.add_argument("--Beta_init", default=100, help="Beta_init")
parser.add_argument("--Beta_final", default=10, help="Beta_final")
parser.add_argument("--Beta_steps", default=10, help="Beta_steps")
args = parser.parse_args()

################ input & output
from k4FWCore import IOSvc

io_svc = IOSvc("IOSvc")
io_svc.Input = args.inputFile
io_svc.Output = args.outputFile

# pattern recognition over digitized hits
from Configurables import testFunctional

GGTF = testFunctional(
    "testFunctional",
    
    tracks_input=["MCTracks"],
    MCParticles=["MCParticles"],
    MCparticleIndex=["MCParticleIndex"],
    # links_MCparticle_track_edm4hep=["links_MCparticle_track_edm4hep"],
    
    Fitted_tracks_electron=["Fitted_tracks_electron"],
    Fitted_tracks_positron=["Fitted_tracks_positron"],
    Fitted_tracks_muon=["Fitted_tracks_muon"],
    Fitted_tracks_antimuon=["Fitted_tracks_antimuon"],
    Fitted_tracks_pion=["Fitted_tracks_pion"],
    Fitted_tracks_antipion=["Fitted_tracks_antipion"],
    Fitted_tracks_kaon=["Fitted_tracks_kaon"],
    Fitted_tracks_antikaon=["Fitted_tracks_antikaon"],
    Fitted_tracks_proton=["Fitted_tracks_proton"],
    Fitted_tracks_antiproton=["Fitted_tracks_antiproton"],


    OutputLevel=DEBUG,
)

GGTF.Beta_init = args.Beta_init
GGTF.Beta_final = args.Beta_final
GGTF.Beta_steps = args.Beta_steps

# ################ Detector geometry
from Configurables import GeoSvc
geoservice = GeoSvc("GeoSvc")
print("Detector geometry file:", os.environ["K4GEO"]+"/FCCee/IDEA/compact/IDEA_o1_v03/IDEA_o1_v03.xml")
geoservice.detectors = [os.environ["K4GEO"]+"/FCCee/IDEA/compact/IDEA_o1_v03/IDEA_o1_v03.xml"]
geoservice.OutputLevel = INFO
geoservice.EnableGeant4Geo = False
    
################ Application
from k4FWCore import ApplicationMgr
chra = ChronoAuditor()
audsvc = AuditorSvc()
audsvc.Auditors = [chra]
ApplicationMgr(
    TopAlg=[GGTF],
    EvtSel="NONE",
    ExtSvc=[geoservice,EventDataSvc("EventDataSvc"), audsvc],
    StopOnSignal=True,
    EvtMax=100,
    OutputLevel=INFO,
)
    
    
