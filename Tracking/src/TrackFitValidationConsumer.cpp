#include "Gaudi/Functional/Consumer.h"
#include "Gaudi/Property.h"
#include "TFile.h"
#include "TTree.h"
#include <string>
#include <memory>

class TrackFitValidationConsumer : public Gaudi::Functional::Consumer<void()> {
public:
  TrackFitValidationConsumer(const std::string& name, ISvcLocator* svcLoc)
      : Consumer(name, svcLoc) {}

  StatusCode initialize() override;
  void operator()() const override;
  StatusCode finalize() override;

private:
  Gaudi::Property<std::string> m_mcInput{this, "mcFile", "", "Input MC ROOT file"};
  Gaudi::Property<std::string> m_fitInput{this, "fitFile", "", "Input fitter ROOT file"};
  Gaudi::Property<std::string> m_outputFile{this, "outputFile", "validation_raw_1k_energy_range.root",
                                            "Output validation ROOT file"};

  // ROOT handles
  mutable std::unique_ptr<TFile> mcFile, fitFile, outFile;
  mutable TTree *mcEvents = nullptr, *fitEvents = nullptr, *outTree = nullptr;

  // Input variables (scalars!)
  mutable double mc_px, mc_py, mc_pz;
  mutable double mc_vx, mc_vy, mc_vz;
  mutable float mc_charge;

  mutable float fit_D0, fit_Z0, fit_phi, fit_omega, fit_tanL, fit_chi2;
  mutable float fit_ndf;

  // Output
  mutable float o_mc_px, o_mc_py, o_mc_pz;
  mutable float o_mc_vx, o_mc_vy, o_mc_vz;
  mutable float o_mc_charge;
  mutable float o_fit_d0, o_fit_z0, o_fit_phi, o_fit_omega, o_fit_tanL, o_fit_chi2;
  mutable float   o_fit_ndf;
};

DECLARE_COMPONENT(TrackFitValidationConsumer)

// ================================================================
StatusCode TrackFitValidationConsumer::initialize() {
  info() << "Initializing TrackFitValidationConsumer" << endmsg;

  mcFile.reset(TFile::Open(m_mcInput.value().c_str(), "READ"));
  fitFile.reset(TFile::Open(m_fitInput.value().c_str(), "READ"));
  if (!mcFile || mcFile->IsZombie() || !fitFile || fitFile->IsZombie()) {
    error() << "Cannot open input ROOT files." << endmsg;
    return StatusCode::FAILURE;
  }

  mcEvents = (TTree*)mcFile->Get("events");
  fitEvents = (TTree*)fitFile->Get("events");
  if (!mcEvents || !fitEvents) {
    error() << "Missing 'events' tree in one of the inputs." << endmsg;
    return StatusCode::FAILURE;
  }

  // --- Bind MC branches (scalars) ---
  mcEvents->SetBranchAddress("MCParticles.momentum.x", &mc_px);
  mcEvents->SetBranchAddress("MCParticles.momentum.y", &mc_py);
  mcEvents->SetBranchAddress("MCParticles.momentum.z", &mc_pz);
  mcEvents->SetBranchAddress("MCParticles.vertex.x", &mc_vx);
  mcEvents->SetBranchAddress("MCParticles.vertex.y", &mc_vy);
  mcEvents->SetBranchAddress("MCParticles.vertex.z", &mc_vz);
  mcEvents->SetBranchAddress("MCParticles.charge", &mc_charge);

  // --- Bind FIT branches (scalars) ---
  fitEvents->SetBranchAddress("_Fitted_tracks_pion_trackStates.D0", &fit_D0);
  fitEvents->SetBranchAddress("_Fitted_tracks_pion_trackStates.Z0", &fit_Z0);
  fitEvents->SetBranchAddress("_Fitted_tracks_pion_trackStates.phi", &fit_phi);
  fitEvents->SetBranchAddress("_Fitted_tracks_pion_trackStates.omega", &fit_omega);
  fitEvents->SetBranchAddress("_Fitted_tracks_pion_trackStates.tanLambda", &fit_tanL);
  fitEvents->SetBranchAddress("Fitted_tracks_pion.chi2", &fit_chi2);
  fitEvents->SetBranchAddress("Fitted_tracks_pion.ndf", &fit_ndf);

  // --- Output file/tree ---
  outFile.reset(TFile::Open(m_outputFile.value().c_str(), "RECREATE"));
  outTree = new TTree("validation", "MC + fitted parameters");

  outTree->Branch("mc_px", &o_mc_px, "mc_px/F");
  outTree->Branch("mc_py", &o_mc_py, "mc_py/F");
  outTree->Branch("mc_pz", &o_mc_pz, "mc_pz/F");
  outTree->Branch("mc_vx", &o_mc_vx, "mc_vx/F");
  outTree->Branch("mc_vy", &o_mc_vy, "mc_vy/F");
  outTree->Branch("mc_vz", &o_mc_vz, "mc_vz/F");
  outTree->Branch("mc_charge", &o_mc_charge, "mc_charge/F");

  outTree->Branch("fit_d0", &o_fit_d0, "fit_d0/F");
  outTree->Branch("fit_z0", &o_fit_z0, "fit_z0/F");
  outTree->Branch("fit_phi", &o_fit_phi, "fit_phi/F");
  outTree->Branch("fit_omega", &o_fit_omega, "fit_omega/F");
  outTree->Branch("fit_tanLambda", &o_fit_tanL, "fit_tanLambda/F");
  outTree->Branch("chi2", &o_fit_chi2, "chi2/F");
  outTree->Branch("ndf", &o_fit_ndf, "ndf/F");

  info() << "Initialization complete." << endmsg;
  return StatusCode::SUCCESS;
}

// ================================================================
void TrackFitValidationConsumer::operator()() const {
  info() << ">>> Operator called!" << endmsg;
  const Long64_t nMC = mcEvents->GetEntries();
  const Long64_t nFIT = fitEvents->GetEntries();
  const Long64_t n = std::min(nMC, nFIT);
  info() << "Processing " << n << " events..." << endmsg;

  for (Long64_t i = 0; i < n; ++i) {
    mcEvents->GetEntry(i);
    fitEvents->GetEntry(i);

    o_mc_px = static_cast<float>(mc_px);
    o_mc_py = static_cast<float>(mc_py);
    o_mc_pz = static_cast<float>(mc_pz);
    o_mc_vx = static_cast<float>(mc_vx);
    o_mc_vy = static_cast<float>(mc_vy);
    o_mc_vz = static_cast<float>(mc_vz);
    o_mc_charge = mc_charge;

    o_fit_d0 = fit_D0;
    o_fit_z0 = fit_Z0;
    o_fit_phi = fit_phi;
    o_fit_omega = fit_omega;
    o_fit_tanL = fit_tanL;
    o_fit_chi2 = fit_chi2;
    o_fit_ndf = fit_ndf;

    outTree->Fill();
  }
}

// ================================================================
StatusCode TrackFitValidationConsumer::finalize() {
  outFile->cd();
  outTree->Write();
  outFile->Close();
  info() << "Validation tree written to " << m_outputFile << endmsg;
  return StatusCode::SUCCESS;
}
