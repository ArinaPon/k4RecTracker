import uproot, awkward as ak, numpy as np, matplotlib.pyplot as plt

f = uproot.open("testFitter_clean.root")
t = f["events"]

chi2   = t["Fitted_tracks_pion/Fitted_tracks_pion.chi2"].array()
ndf    = t["Fitted_tracks_pion/Fitted_tracks_pion.ndf"].array()
loc    = t["_Fitted_tracks_pion_trackStates/_Fitted_tracks_pion_trackStates.location"].array()
D0     = t["_Fitted_tracks_pion_trackStates/_Fitted_tracks_pion_trackStates.D0"].array()
Z0     = t["_Fitted_tracks_pion_trackStates/_Fitted_tracks_pion_trackStates.Z0"].array()
omega  = t["_Fitted_tracks_pion_trackStates/_Fitted_tracks_pion_trackStates.omega"].array()
tanLam = t["_Fitted_tracks_pion_trackStates/_Fitted_tracks_pion_trackStates.tanLambda"].array()
phi    = t["_Fitted_tracks_pion_trackStates/_Fitted_tracks_pion_trackStates.phi"].array()

# choose one state per track: e.g. "perigee"-like if available (often the smallest |location|)
# fallback: first state
def pick_state(arr):
    # arr is jagged (per track); pick the first entry for now (simple & robust)
    return ak.firsts(arr)

chi2ndf = ak.to_numpy(ak.firsts(chi2) / ak.firsts(ndf + 1e-12))
D0_1    = ak.to_numpy(pick_state(D0))
Z0_1    = ak.to_numpy(pick_state(Z0))
om_1    = ak.to_numpy(pick_state(omega))
tl_1    = ak.to_numpy(pick_state(tanLam))
phi_1   = ak.to_numpy(pick_state(phi))

plt.hist(chi2ndf, bins=60, histtype="step"); plt.xlabel("chi2/ndf"); plt.ylabel("tracks")
plt.savefig("chi2ndf.png", dpi=150); plt.clf()

plt.hist(D0_1, bins=60, histtype="step"); plt.xlabel("D0 [mm]"); plt.ylabel("tracks")
plt.savefig("D0.png", dpi=150); plt.clf()

plt.hist(Z0_1, bins=60, histtype="step"); plt.xlabel("Z0 [mm]"); plt.ylabel("tracks")
plt.savefig("Z0.png", dpi=150); plt.clf()

plt.hist(om_1, bins=60, histtype="step"); plt.xlabel("omega [1/mm]"); plt.ylabel("tracks")
plt.savefig("omega.png", dpi=150); plt.clf()

plt.hist(tl_1, bins=60, histtype="step"); plt.xlabel("tanLambda"); plt.ylabel("tracks")
plt.savefig("tanLambda.png", dpi=150); plt.clf()

plt.hist(phi_1, bins=60, histtype="step"); plt.xlabel("phi [rad]"); plt.ylabel("tracks")
plt.savefig("phi.png", dpi=150); plt.clf()

