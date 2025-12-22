#!/bin/bash
set -e  # Stop if anything fails

# --- Detector geometry ---
XML_FILE=$K4GEO/FCCee/IDEA/compact/IDEA_o1_v03/IDEA_o1_v03.xml

# --- Model path (not used here but kept for consistency) ---
MODEL_PATH=build/Tracking/test/inputFiles/SimpleGatrIDEAv3o1.onnx

# --- EOS destination ---
EOS_BASE=root://eosuser.cern.ch//eos/user/a/aponomar/Tracking/bigSample
EOS_FILE=${EOS_BASE}/sim_1k_energy_range.root

# --- Local temporary storage ---
TMPDIR=/var/tmp/$USER/k4sim_bigSample
mkdir -p $TMPDIR
LOCAL_FILE=${TMPDIR}/sim_1k_energy_range.root

# --- Simulation parameters ---
N_EVENTS=1000
SEED=42
THETA_MIN=60*deg
THETA_MAX=60*deg

# --- Steering file ---
STEERING_FILE=Tracking/test/testTrackFinder/SteeringFile_IDEA_o1_v03.py
if [ ! -f "$STEERING_FILE" ]; then
    echo ">>> Downloading steering file..."
    curl -L -o $STEERING_FILE https://raw.githubusercontent.com/key4hep/k4geo/master/example/SteeringFile_IDEA_o1_v03.py
fi

# --- Run simulation ---
echo ">>> Running DDSim for ${N_EVENTS} events..."
ddsim \
  --steeringFile $STEERING_FILE \
  --compactFile $XML_FILE \
  -G --gun.particle pi+ \
  --gun.momentumMin "1*GeV" \
  --gun.momentumMax "10*GeV" \
  --gun.distribution uniform \
  --gun.thetaMin $THETA_MIN --gun.thetaMax $THETA_MAX \
  --random.seed $SEED \
  --numberOfEvents $N_EVENTS \
  --outputFile ${LOCAL_FILE}

# --- Copy to EOS immediately ---
if [ -f "${LOCAL_FILE}" ]; then
    echo ">>> Simulation finished. Copying to EOS..."
    xrdcp -f ${LOCAL_FILE} ${EOS_FILE}
    if [ $? -eq 0 ]; then
        echo ">>> Copy successful: ${EOS_FILE}"
        echo ">>> Removing local copy to free space..."
        rm -f ${LOCAL_FILE}
    else
        echo "!!! Copy to EOS failed. Local file kept at ${LOCAL_FILE}"
    fi
else
    echo "!!! ERROR: DDSim did not produce ${LOCAL_FILE}"
    exit 1
fi
