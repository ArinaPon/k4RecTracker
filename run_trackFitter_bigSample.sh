#!/bin/bash
set -e  # Stop on any error

# --- Detector geometry (needed for Gaudi configuration) ---
XML_FILE=$K4GEO/FCCee/IDEA/compact/IDEA_o1_v03/IDEA_o1_v03.xml

# --- Input / Output paths ---
EOS_BASE=root://eosuser.cern.ch//eos/user/a/aponomar/Tracking/bigSample
EOS_IN=${EOS_BASE}/out_tracks_1k_energy_range.root
EOS_OUT=${EOS_BASE}/output_fitter_1k_energy_range.root

# --- Local temporary area ---
TMPDIR=/var/tmp/$USER/k4fitter_bigSample
mkdir -p $TMPDIR

LOCAL_IN=${TMPDIR}/out_tracks_1k_energy_range.root
LOCAL_OUT=${TMPDIR}/output_fitter_1k_energy_range.root

# --- Fitter steering file ---
FITTER_FILE=Tracking/test/testTrackFitter/runTestTrackFitter.py

# --- Optional: Fitter parameters (as in your config) ---
BETA_INIT=100
BETA_FINAL=0.1
BETA_STEPS=10

# --- Prepare environment ---
echo ">>> Copying Track Finder output from EOS..."
xrdcp -f ${EOS_IN} ${LOCAL_IN}

# --- Run Track Fitter ---
echo ">>> Running Track Fitter on 1000 events..."
k4run ${FITTER_FILE} \
  --inputFile ${LOCAL_IN} \
  --outputFile ${LOCAL_OUT} \
  --Beta_init ${BETA_INIT} \
  --Beta_final ${BETA_FINAL} \
  --Beta_steps ${BETA_STEPS}

# --- Copy result back to EOS ---
if [ -f "${LOCAL_OUT}" ]; then
    echo ">>> Copying Track Fitter output to EOS..."
    xrdcp -f ${LOCAL_OUT} ${EOS_OUT}
    if [ $? -eq 0 ]; then
        echo ">>> Copy successful: ${EOS_OUT}"
        echo ">>> Cleaning up local files..."
        rm -f ${LOCAL_IN} ${LOCAL_OUT}
    else
        echo "!!! Copy to EOS failed. Local files kept in ${TMPDIR}"
    fi
else
    echo "!!! ERROR: Track Fitter did not produce ${LOCAL_OUT}"
    exit 1
fi

echo ">>> Track Fitter completed successfully!"
