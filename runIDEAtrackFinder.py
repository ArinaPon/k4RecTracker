import os

from Gaudi.Configuration import INFO, WARNING, DEBUG

from Configurables import AuditorSvc, ChronoAuditor
from Configurables import EventDataSvc
from Configurables import HiveSlimEventLoopMgr, HiveWhiteBoard, AvalancheSchedulerSvc


################ parser
from k4FWCore.parseArgs import parser

parser.add_argument("--inputFile", default="output_digi.root", help="InputFile")
parser.add_argument("--outputFile", default="output_fitter.root", help="OutputFile")
args = parser.parse_args()

################ input & output
from k4FWCore import IOSvc

io_svc = IOSvc("IOSvc")
io_svc.Input = args.inputFile
io_svc.Output = args.outputFile

# pattern recognition over digitized hits
from Configurables import IDEATracksFromGenParticles

GGTF = IDEATracksFromGenParticles(
    "IDEATracksFromGenParticles",
    
    mcParticles=["MCParticles"],
    DC_links = ["DCH_DigiSimAssociationCollection"],
    VTXD_links=["VTXDSimDigiLinks"],
    VTXB_links=["VTXBSimDigiLinks"],
    wrapperB_links=["SiWrBSimDigiLinks"],
    wrapperD_links=["SiWrDSimDigiLinks"],
    
    MCParticleIndex=["MCParticleIndex"],
    MCTracks=["MCTracks"],
    
    OutputLevel=DEBUG,
)


# ################ Detector geometry
from Configurables import GeoSvc
geoservice = GeoSvc("GeoSvc")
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
    EvtMax=-1,
    OutputLevel=INFO,
)
    
    