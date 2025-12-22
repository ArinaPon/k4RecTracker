from k4FWCore import ApplicationMgr
from Configurables import EventDataSvc, TrackFitValidationConsumer
from Gaudi.Configuration import INFO

validation = TrackFitValidationConsumer(
    "TrackFitValidationConsumer",
#mcFile="/var/tmp/aponomar/sim_1k_energy_range.root",
#fitFile="/var/tmp/aponomar/output_fitter_1k_energy_range.root",

 mcFile="/eos/user/a/aponomar/Tracking/bigSample/sim_1k_energy_range.root",
 fitFile="/eos/user/a/aponomar/Tracking/bigSample/output_fitter_1k_energy_range.root",
    outputFile="validation_raw_1k_energy_range.root",
    OutputLevel=INFO,
)

ApplicationMgr(
    TopAlg=[validation],
    EvtSel="NONE",
    EvtMax=1000,
    ExtSvc=[EventDataSvc()],
    StopOnSignal=True,
)
