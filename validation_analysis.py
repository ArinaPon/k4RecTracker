#!/usr/bin/env python3
import uproot
import numpy as np
import matplotlib.pyplot as plt
import os

input_file = "/eos/user/a/aponomar/Tracking/bigSample/validation_raw_1k.root"
output_dir = "plots_validation"
os.makedirs(output_dir, exist_ok=True)

print(f"Opening file: {input_file}")
with uproot.open(input_file) as f:
    tree = f["validation"]

    # --- MC ---
    mc_px = tree["mc_px"].array(library="np")
    mc_py = tree["mc_py"].array(library="np")
    mc_pz = tree["mc_pz"].array(library="np")

    # --- Reco (helix) ---
    fit_phi = tree["fit_phi"].array(library="np")
    fit_omega = tree["fit_omega"].array(library="np")
    fit_tanLambda = tree["fit_tanLambda"].array(library="np")
    chi2 = tree["chi2"].array(library="np")
    ndf = tree["ndf"].array(library="np")

# ---------------- MC derived ----------------
mc_p = np.sqrt(mc_px**2 + mc_py**2 + mc_pz**2)
mc_pt = np.sqrt(mc_px**2 + mc_py**2)
mc_theta = np.degrees(np.arccos(mc_pz / mc_p))
mc_phi = np.degrees(np.arctan2(mc_py, mc_px))

# ---------------- Reco derived ----------------
fit_pT = np.where(np.abs(fit_omega) > 1e-6, np.abs(1.0 / fit_omega), np.nan)
fit_theta = np.degrees(np.arctan(1.0 / fit_tanLambda))
fit_phi_deg = np.degrees(fit_phi)
fit_pz = np.where(np.tan(np.radians(fit_theta)) != 0,
                  fit_pT / np.tan(np.radians(fit_theta)), np.nan)
fit_p = np.sqrt(fit_pT**2 + fit_pz**2)

# --- remove NaN / inf / unphysical ---
mask = (
    np.isfinite(fit_p) &
    np.isfinite(fit_pT) &
    np.isfinite(fit_theta) &
    (fit_p < 100) & (fit_pT < 100)
)
fit_p, fit_pT, fit_theta, fit_phi_deg, chi2, ndf = (
    arr[mask] for arr in (fit_p, fit_pT, fit_theta, fit_phi_deg, chi2, ndf)
)

# --- align lengths ---
n = min(len(fit_p), len(mc_p))
fit_p, fit_pT, fit_theta, fit_phi_deg = (
    a[:n] for a in (fit_p, fit_pT, fit_theta, fit_phi_deg)
)
mc_p, mc_pt, mc_theta, mc_phi = (
    a[:n] for a in (mc_p, mc_pt, mc_theta, mc_phi)
)

# ---------------- Residuals ----------------
dp = fit_p - mc_p
dphi = fit_phi_deg - mc_phi
dtheta = fit_theta - mc_theta

# ---------------- Helper ----------------
def safe_hist(data, bins=50, range=None):
    data = np.asarray(data)
    data = data[np.isfinite(data)]
    if len(data) == 0:
        return None
    low, high = np.nanpercentile(data, [1, 99])
    return plt.hist(data, bins=bins, range=range or (low, high))

def plot_comparison(mc, reco, xlabel, title, fname):
    mc = mc[np.isfinite(mc)]
    reco = reco[np.isfinite(reco)]
    if len(mc) == 0 or len(reco) == 0:
        print(f"⚠️ Skipping {fname}: no valid data.")
        return
    plt.figure(figsize=(6,4))
    safe_hist(mc, bins=50)
    safe_hist(reco, bins=50)
    plt.xlabel(xlabel)
    plt.ylabel("Entries")
    plt.title(title)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, fname))
    plt.close()

# ---------------- Plots ----------------
plot_comparison(mc_p, fit_p, "|p| [GeV]", "Total Momentum", "p_total.png")
plot_comparison(mc_pt, fit_pT, "pT [GeV]", "Transverse Momentum", "pT.png")
plot_comparison(mc_theta, fit_theta, "θ [deg]", "Polar Angle", "theta.png")
plot_comparison(mc_phi, fit_phi_deg, "φ [deg]", "Azimuthal Angle", "phi.png")

for data, label, fname in zip(
    [dp, dtheta, dphi],
    ["Δp [GeV]", "Δθ [deg]", "Δφ [deg]"],
    ["residual_p.png", "residual_theta.png", "residual_phi.png"],
):
    valid = data[np.isfinite(data)]
    if len(valid) == 0:
        continue
    plt.figure(figsize=(6,4))
    safe_hist(valid, bins=60)
    plt.xlabel(label)
    plt.ylabel("Entries")
    plt.title(f"{label} Residuals (Reco - MC)")
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, fname))
    plt.close()

if np.any(ndf > 0):
    plt.figure(figsize=(6,4))
    safe_hist(chi2[ndf>0]/ndf[ndf>0])
    plt.xlabel("χ² / NDF")
    plt.ylabel("Entries")
    plt.title("Fit Quality Distribution")
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "chi2_ndf.png"))
    plt.close()

print(f"\n✅ All plots saved in: {output_dir}/")
