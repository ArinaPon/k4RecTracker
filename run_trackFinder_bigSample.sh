#!/bin/bash
set -e  # Stop if anything fails

# --- Detector geometry ---
XML_FILE=$K4GEO/FCCee/IDEA/compact/IDEA_o1_v03/IDEA_o1_v03.xml

# --- Model for the GNN Finder ---
MODEL_PATH=build/Tracking/test/inputFiles/SimpleGatrIDEAv3o1.onnx

# --- Input (simulation) and output (finder) files ---
EOS_BASE=root://eosuser.cern.ch//eos/user/a/aponomar/Tracking/bigSample
EOS_IN=${EOS_BASE}/sim_1k_energy_range.root
EOS_OUT=${EOS_BASE}/out_tracks_1k_energy_range.root

# --- Local working directory ---
TMPDIR=/var/tmp/$USER/k4finder_bigSample
mkdir -p $TMPDIR

LOCAL_IN=${TMPDIR}/sim_1k_energy_range.root
LOCAL_OUT=${TMPDIR}/out_tracks_1k_energy_range.root

# --- Finder parameters ---
TBETA=0.6
TD=0.3

# --- Steering file for the finder ---
FINDER_FILE=Tracking/test/testTrackFinder/runTestTrackFinder.py

# --- Prepare environment ---
echo ">>> Copying input simulation file from EOS..."
xrdcp -f ${EOS_IN} ${LOCAL_IN}

# --- Run Track Finder ---
echo ">>> Running Track Finder..."
k4run ${FINDER_FILE} \
  --inputFile ${LOCAL_IN} \
  --outputFile ${LOCAL_OUT} \
  --modelPath ${MODEL_PATH} \
  --tbeta ${TBETA} \
  --td ${TD}

# --- Copy result back to EOS ---
if [ -f "${LOCAL_OUT}" ]; then
    echo ">>> Copying Track Finder output to EOS..."
    xrdcp -f ${LOCAL_OUT} ${EOS_OUT}
    if [ $? -eq 0 ]; then
        echo ">>> Copy successful: ${EOS_OUT}"
        rm -f ${LOCAL_OUT} ${LOCAL_IN}
    else
        echo "!!! Copy to EOS failed. Local files kept in ${TMPDIR}"
    fi
else
    echo "!!! ERROR: Track Finder did not produce ${LOCAL_OUT}"
    exit 1
fi

echo ">>> Track Finder completed successfully!"
