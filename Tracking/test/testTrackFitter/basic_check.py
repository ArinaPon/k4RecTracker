import uproot
import awkward as ak
import matplotlib.pyplot as plt

# Open fitter output
file_name = "testFitter.root"
f = uproot.open(file_name)
print("Keys in file:", f.keys())

# Load the events tree
tree = f["events"]

# Example: check fitted pion tracks
tracks = tree["Fitted_tracks_pion/Fitted_tracks_pion.chi2"].array()
ndf = tree["Fitted_tracks_pion/Fitted_tracks_pion.ndf"].array()
px = tree["Fitted_tracks_pion/Fitted_tracks_pion.tracks_begin.momentum.x"].array()
py = tree["Fitted_tracks_pion/Fitted_tracks_pion.tracks_begin.momentum.y"].array()
pz = tree["Fitted_tracks_pion/Fitted_tracks_pion.tracks_begin.momentum.z"].array()

# Derived quantities
chi2ndf = ak.to_numpy(tracks) / ak.to_numpy(ndf)
pt = (ak.to_numpy(px)**2 + ak.to_numpy(py)**2)**0.5
p = (ak.to_numpy(px)**2 + ak.to_numpy(py)**2 + ak.to_numpy(pz)**2)**0.5

# 1. Number of tracks per event
n_tracks = ak.num(px, axis=1)

plt.figure()
plt.hist(n_tracks, bins=50, histtype="step", color="black")
plt.xlabel("Number of fitted pion tracks per event")
plt.ylabel("Events")
plt.title("Tracks per event")
plt.savefig("fitter_ntracks.png", dpi=200)

# 2. Chi2/ndf distribution
plt.figure()
plt.hist(chi2ndf, bins=100, range=(0,10), histtype="step", color="blue")
plt.xlabel("χ² / ndf")
plt.ylabel("Tracks")
plt.title("Fit quality")
plt.savefig("fitter_chi2ndf.png", dpi=200)

# 3. Momentum distributions
plt.figure()
plt.hist(pt, bins=100, histtype="step", color="red", label="pT")
plt.hist(p, bins=100, histtype="step", color="green", label="p")
plt.xlabel("Momentum [GeV]")
plt.ylabel("Tracks")
plt.legend()
plt.title("Fitted momentum")
plt.savefig("fitter_momentum.png", dpi=200)

print("Plots saved: fitter_ntracks.png, fitter_chi2ndf.png, fitter_momentum.png")
