import os
from Gaudi.Configuration import INFO
from Configurables import EventDataSvc
from k4FWCore import ApplicationMgr, IOSvc
from Configurables import TrackFitPerformance

# ------------------------------------------------------------
# Input file
# ------------------------------------------------------------
input_file = "/eos/user/a/aponomar/Tracking/bigSample/output_fitter_1k.root"

svc = IOSvc("IOSvc")
svc.Input = input_file

# ------------------------------------------------------------
# Configure the consumer
# ------------------------------------------------------------
perf = TrackFitPerformance(
    "TrackFitPerformance",

    MCParticles = ["MCParticle"],

    SiliconHitsLinks = [
        "VTXBSimDigiLinks",
        "VTXDSimDigiLinks",
        "SiWrBSimDigiLinks",
        "SiWrDSimDigiLinks",
    ],

    DriftChamberHitsLinks = [
        "DCH_DigiSimAssociationCollection"
    ],

    RecoTracks = ["Fitted_tracks_pion"],

    outputFile = "output_perf.root",   # <-- LOWERCASE !!!
    OutputLevel = INFO,
)

# ------------------------------------------------------------
# ApplicationMgr
# ------------------------------------------------------------
ApplicationMgr(
    TopAlg=[perf],
    EvtSel="NONE",
    EvtMax=-1,
    ExtSvc=[EventDataSvc("EventDataSvc"), svc],
    OutputLevel=INFO,
)
