import os

from Gaudi.Configuration import INFO, WARNING, DEBUG

from Configurables import AuditorSvc, ChronoAuditor
from Configurables import EventDataSvc
from Configurables import HiveSlimEventLoopMgr, HiveWhiteBoard, AvalancheSchedulerSvc


################ parser
from k4FWCore.parseArgs import parser

parser.add_argument("--inputFile", default="output_fitter.root", help="InputFile")
parser.add_argument("--outputFile", default="testTrackFitter.root", help="OutputFile")
args = parser.parse_args()

################ input & output
from k4FWCore import IOSvc

io_svc = IOSvc("IOSvc")
io_svc.Input = args.inputFile
io_svc.Output = args.outputFile

# pattern recognition over digitized hits
from Configurables import TrackFitter_Genfit

GGTF = TrackFitter_Genfit(
    "TrackFitter_Genfit",
    
    tracks_input=["MCTracks"],
    MCParticles=["MCParticles"],
    MCparticleIndex=["MCParticleIndex"],
    # links_MCparticle_track_edm4hep=["links_MCparticle_track_edm4hep"],
    
    Fitted_tracks=["Fitted_tracks"],
    OutputLevel=DEBUG,
)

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
    
    
