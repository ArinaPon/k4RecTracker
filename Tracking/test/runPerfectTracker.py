from Gaudi.Configuration import INFO
from Configurables import EventDataSvc, GeoSvc
from k4FWCore import IOSvc, ApplicationMgr
from k4FWCore.parseArgs import parser
from Configurables import PerfectTracker
import os

parser.add_argument(
    "--inputFile",
    default="/eos/user/a/aponomar/Tracking/bigSample/out_tracks_1k_energy_range.root"
)
parser.add_argument(
    "--outputFile",
    default="/eos/user/a/aponomar/Tracking/bigSample/out_perfect_1k_energy_range.root"
)
args = parser.parse_args()

# Input/output
io = IOSvc("IOSvc")
io.Input  = args.inputFile
io.Output = args.outputFile

# Geometry
geoservice = GeoSvc("GeoSvc")
geoservice.detectors = [
    os.path.join(os.environ["K4GEO"],
        "FCCee/IDEA/compact/IDEA_o1_v03/IDEA_o1_v03.xml")
]
geoservice.OutputLevel = INFO
geoservice.EnableGeant4Geo = False

perfect = PerfectTracker("PerfectTracker")
perfect.OutputLevel = INFO

ApplicationMgr(
    TopAlg=[perfect],
    EvtSel="NONE",
    EvtMax=-1,
    ExtSvc=[EventDataSvc(), geoservice],
    OutputLevel=INFO,
)
