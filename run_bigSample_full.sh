#!/bin/bash
# ============================================================
#  Full tracking pipeline for 1000 pi+ events, writing to EOS
#  Temporary files stored in /tmp/$USER (safe, not in AFS quota)
# ============================================================



# --- Define constants ---
XML_FILE=$K4GEO/FCCee/IDEA/compact/IDEA_o1_v03/IDEA_o1_v03.xml
MODEL_PATH=/afs/cern.ch/user/a/aponomar/k4RecTracker/build/Tracking/test/inputFiles/SimpleGatrIDEAv3o1.onnx
EOS_BASE=root://eosuser.cern.ch//eos/user/a/aponomar/Tracking/bigSample
TMPDIR=/var/tmp/$USER/k4sim_bigSample
STEERING_FILE=Tracking/test/testTrackFinder/SteeringFile_IDEA_o1_v03.py
N_EVENTS=1000
TBETA=0.6
TD=0.3
SEED=42

# --- Prepare environment ---
mkdir -p $TMPDIR
xrdfs root://eosuser.cern.ch mkdir -p /eos/user/a/aponomar/Tracking/bigSample

if [ ! -f "$STEERING_FILE" ]; then
    echo "Downloading steering file..."
    curl -o $STEERING_FILE https://raw.githubusercontent.com/key4hep/k4geo/master/example/SteeringFile_IDEA_o1_v03.py
fi

# ============================================================
# Step 1. Simulation
# ============================================================
echo ">>> Running simulation (1000 events)..."
ddsim \
  --steeringFile $STEERING_FILE \
  --compactFile $XML_FILE \
  -G --gun.particle pi+ --gun.energy 5*GeV \
  --gun.thetaMin 60*deg --gun.thetaMax 60*deg \
  --gun.distribution uniform \
  --random.seed $SEED \
  --numberOfEvents $N_EVENTS \
  --outputFile ${TMPDIR}/sim_1k.root

echo ">>> Copying simulation output to EOS..."
xrdcp -f ${TMPDIR}/sim_1k.root ${EOS_BASE}/sim_1k.root
rm -f ${TMPDIR}/sim_1k.root

# ============================================================
# Step 2. Track Finder
# ============================================================
echo ">>> Running track finder..."
k4run Tracking/test/testTrackFinder/runTestTrackFinder.py \
  --inputFile  ${EOS_BASE}/sim_1k.root \
  --outputFile ${EOS_BASE}/out_tracks_1k.root \
  --modelPath  $MODEL_PATH \
  --tbeta $TBETA --td $TD

# ============================================================
# Step 3. Track Fitter
# ============================================================
echo ">>> Running track fitter..."
k4run Tracking/test/testTrackFitter/runTestTrackFitter.py \
  --inputFile  ${EOS_BASE}/out_tracks_1k.root \
  --outputFile ${EOS_BASE}/output_fitter_1k.root

# ============================================================
#  Done
# ============================================================
echo ">>> All done!"
echo "Outputs written to: ${EOS_BASE}"
echo ">>> Listing EOS folder:"
xrdfs root://eosuser.cern.ch ls /eos/user/a/aponomar/Tracking/bigSample

# Clean temporary directory
rm -rf $TMPDIR
