import ROOT, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

f = ROOT.TFile.Open("Tracking/test/validation_raw_1k.root")
t = f.Get("validation")
B = 2.0  # Tesla

# --- Quick check: print a few fit quality values ---
print("Sample of chi2 and ndf values:")
for i, ev in enumerate(t):
    print(f"Event {i}: chi2={ev.chi2}, ndf={ev.ndf}")
    if i == 9:  # print just the first 10 events
        break

pt_true, pt_reco, chi2ndf, d0_res = [], [], [], []

for ev in t:
    if ev.mc_px == -999 or abs(ev.fit_omega) < 1e-9:
        continue
    pt_t = np.sqrt(ev.mc_px**2 + ev.mc_py**2)
    pt_r = 1.0 / (0.3 * B * abs(ev.fit_omega)* 1e-3)
    pt_true.append(pt_t)
    pt_reco.append(pt_r)
    if ev.ndf > 0:
        chi2ndf.append(ev.chi2 / ev.ndf)
    # approximate d0 truth as zero for single-gun central sample
    if abs(ev.fit_d0) < 1e3:
        d0_res.append(ev.fit_d0)

# --- Momentum resolution ---
delta_rel = (np.array(pt_reco) - np.array(pt_true)) / np.array(pt_true)
mean, sigma = np.mean(delta_rel), np.std(delta_rel)
plt.figure(figsize=(6,4))
plt.hist(delta_rel, bins=40, range=(-0.05,0.05), color="royalblue", alpha=0.8)
plt.axvline(mean, color="r", linestyle="--", label=f"μ={mean:.3e}, σ={sigma:.3e}")
plt.xlabel("(pT_reco − pT_true)/pT_true")
plt.ylabel("Entries")
plt.title("Momentum resolution at 5 GeV")
plt.legend(); plt.grid(); plt.tight_layout()
plt.savefig("resolution_fixed5GeV.png", dpi=150)

# --- d0 residuals ---
plt.figure(figsize=(6,4))
plt.hist(d0_res, bins=40, range=(-0.5,0.5), color="mediumseagreen", alpha=0.8)
plt.xlabel("fit_d0  [mm]")
plt.ylabel("Entries")
plt.title("Impact-parameter residuals (approx. true = 0)")
plt.grid(); plt.tight_layout()
plt.savefig("d0_residuals_fixed5GeV.png", dpi=150)

# --- chi2/ndf ---
plt.figure(figsize=(6,4))
plt.hist(chi2ndf, bins=40, range=(0,5), color="darkorange", alpha=0.8)
plt.xlabel("χ²/ndf")
plt.ylabel("Entries")
plt.title("Fit quality distribution")
plt.grid(); plt.tight_layout()
plt.savefig("chi2ndf_fixed5GeV.png", dpi=150)

print("✅ Saved:")
print(" - resolution_fixed5GeV.png")
print(" - d0_residuals_fixed5GeV.png")
print(" - chi2ndf_fixed5GeV.png")
