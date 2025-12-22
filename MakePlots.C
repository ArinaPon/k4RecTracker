#include <TFile.h>
#include <TTree.h>
#include <TH1F.h>
#include <TCanvas.h>
#include <TLegend.h>
#include <TMath.h>
#include <iostream>
#include <vector>

void MakePlots() {

  // ============================================================
  // File paths
  // ============================================================
  const char* recoFileName =
    "/eos/user/a/aponomar/Tracking/bigSample/output_fitter_1k.root";
  const char* perfectFileName =
    "/eos/user/a/aponomar/Tracking/bigSample/testFitter_perfect.root";

  // ============================================================
  // Open files and trees
  // ============================================================
  TFile* fReco = TFile::Open(recoFileName);
  TFile* fPerf = TFile::Open(perfectFileName);

  if (!fReco || !fPerf) {
    std::cerr << "ERROR: cannot open input files\n";
    return;
  }

  TTree* tReco = (TTree*)fReco->Get("events");
  TTree* tPerf = (TTree*)fPerf->Get("events");

  if (!tReco || !tPerf) {
    std::cerr << "ERROR: cannot find events tree\n";
    return;
  }

  // ============================================================
  // Branches — MC
  // ============================================================
  std::vector<int>*    mcPDG = nullptr;
  std::vector<double>* mcPx  = nullptr;
  std::vector<double>* mcPy  = nullptr;

  tReco->SetBranchAddress("MCParticles.PDG", &mcPDG);
  tReco->SetBranchAddress("MCParticles.momentum.x", &mcPx);
  tReco->SetBranchAddress("MCParticles.momentum.y", &mcPy);

  // ============================================================
  // Branches — reco fitted pion trackStates
  // ============================================================
  std::vector<float>* omegaReco = nullptr;
  std::vector<float>* d0Reco    = nullptr;

  tReco->SetBranchAddress(
    "_Fitted_tracks_pion_trackStates.omega", &omegaReco);
  tReco->SetBranchAddress(
    "_Fitted_tracks_pion_trackStates.D0", &d0Reco);

  // ============================================================
  // Branches — perfect fitted trackStates
  // ============================================================
  std::vector<float>* omegaPerf = nullptr;
  std::vector<float>* d0Perf    = nullptr;

  tPerf->SetBranchAddress(
    "_Fitted_tracks_pion_trackStates.omega", &omegaPerf);
  tPerf->SetBranchAddress(
    "_Fitted_tracks_pion_trackStates.D0", &d0Perf);

  // ============================================================
  // Histograms
  // ============================================================
  TH1F* h_pT_MC      = new TH1F("h_pT_MC",
    "p_{T} comparison; p_{T} [GeV]; Entries", 100, 0, 10);
  TH1F* h_pT_reco    = new TH1F("h_pT_reco", "", 100, 0, 10);
  TH1F* h_pT_perfect = new TH1F("h_pT_perfect", "", 100, 0, 10);

  TH1F* h_dPT = new TH1F("h_dPT",
    "#Delta p_{T} = p_{T}^{reco} - p_{T}^{perfect}; #Delta p_{T} [GeV]; Entries",
    100, -1, 1);

  TH1F* h_dD0 = new TH1F("h_dD0",
    "#Delta d_{0} = d_{0}^{reco} - d_{0}^{perfect}; #Delta d_{0} [mm]; Entries",
    100, -0.5, 0.5);

  // ============================================================
  // Event loop
  // ============================================================
  const Long64_t nEvents =
    std::min(tReco->GetEntries(), tPerf->GetEntries());

  std::cout << "Processing " << nEvents << " events\n";

  for (Long64_t i = 0; i < nEvents; ++i) {
    tReco->GetEntry(i);
    tPerf->GetEntry(i);

    // ----------------------------
    // MC pT (single pion)
    // ----------------------------
    double pT_MC = -1.0;
    for (size_t j = 0; j < mcPDG->size(); ++j) {
      if (std::abs(mcPDG->at(j)) == 211) {
        pT_MC = std::sqrt(
          mcPx->at(j) * mcPx->at(j) +
          mcPy->at(j) * mcPy->at(j)
        );
        break;
      }
    }
    if (pT_MC < 0) continue;

    // ----------------------------
    // TrackStates sanity
    // use LAST state = fitted state
    // ----------------------------
    if (omegaReco->empty() || omegaPerf->empty()) continue;
    if (d0Reco->empty()    || d0Perf->empty())    continue;

    double pT_reco    = 1.0 / std::abs(omegaReco->back());
    double pT_perfect = 1.0 / std::abs(omegaPerf->back());

    double d0_reco    = d0Reco->back();
    double d0_perfect = d0Perf->back();

    // ----------------------------
    // Fill
    // ----------------------------
    h_pT_MC->Fill(pT_MC);
    h_pT_reco->Fill(pT_reco);
    h_pT_perfect->Fill(pT_perfect);

    h_dPT->Fill(pT_reco - pT_perfect);
    h_dD0->Fill(d0_reco - d0_perfect);
  }

  // ============================================================
  // Plot 1: pT comparison
  // ============================================================
  TCanvas* c1 = new TCanvas("c1", "pT", 800, 600);

  h_pT_MC->SetLineColor(kBlack);
  h_pT_reco->SetLineColor(kRed);
  h_pT_perfect->SetLineColor(kBlue);

  h_pT_MC->Draw("hist");
  h_pT_reco->Draw("hist same");
  h_pT_perfect->Draw("hist same");

  TLegend* leg = new TLegend(0.6, 0.7, 0.88, 0.88);
  leg->AddEntry(h_pT_MC, "MC", "l");
  leg->AddEntry(h_pT_reco, "Reco fitted", "l");
  leg->AddEntry(h_pT_perfect, "Perfect fitted", "l");
  leg->Draw();

  c1->SaveAs("pT_comparison.png");

  // ============================================================
  // Plot 2: ΔpT
  // ============================================================
  TCanvas* c2 = new TCanvas("c2", "dPT", 800, 600);
  h_dPT->Draw("hist");
  c2->SaveAs("delta_pT_reco_minus_perfect.png");

  // ============================================================
  // Plot 3: Δd0
  // ============================================================
  TCanvas* c3 = new TCanvas("c3", "dD0", 800, 600);
  h_dD0->Draw("hist");
  c3->SaveAs("delta_d0_reco_minus_perfect.png");

  std::cout << "Plots written:\n"
            << "  pT_comparison.png\n"
            << "  delta_pT_reco_minus_perfect.png\n"
            << "  delta_d0_reco_minus_perfect.png\n";
}
