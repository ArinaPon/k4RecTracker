from k4FWCore import ApplicationMgr
from Configurables import EventDataSvc, TrackFitValidationConsumer
from Gaudi.Configuration import INFO

# ======================================================
# Instantiate the Consumer
# ======================================================
validation = TrackFitValidationConsumer(
    "TrackFitValidationConsumer",
    mcFile="/eos/user/a/aponomar/Tracking/bigSample/sim_1k_energy_range.root",
    fitFile="/eos/user/a/aponomar/Tracking/bigSample/output_fitter_1k_energy_range.root",
    outputFile="validation_raw_1k_energy_range.root",
    OutputLevel=INFO,
)

# Debug prints BEFORE running Gaudi
print(">>> Steering Debug:")
print("  mcFile =", validation.mcFile)
print("  fitFile =", validation.fitFile)
print("  outputFile =", validation.outputFile)
print("  TopAlg =", [validation])

# ======================================================
# Configure ApplicationMgr
# ======================================================
app = ApplicationMgr(
    TopAlg=[validation],
    EvtSel="NONE",      # no input EDM, our algorithm reads ROOT manually
    EvtMax=1,           # force 1 call to operator()()
    ExtSvc=[EventDataSvc()],
    OutputLevel=INFO,
)

# ======================================================
# Force Gaudi to *actually run* the event loop
# (this is the missing piece)
# ======================================================
from GaudiPython.Bindings import AppMgr

gaudi = AppMgr()
print(">>> Running event loop...")
gaudi.run(1)

print(">>> Done.")
