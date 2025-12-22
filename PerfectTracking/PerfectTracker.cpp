#include "GaudiKernel/Algorithm.h"
#include "GaudiKernel/ISvcLocator.h"
#include "GaudiKernel/MsgStream.h"
#include "GaudiKernel/StatusCode.h"
#include "GaudiKernel/EventContext.h"

#include "k4FWCore/DataHandle.h"

// EDM4hep
#include "edm4hep/MCParticleCollection.h"
#include "edm4hep/SimTrackerHitCollection.h"
#include "edm4hep/TrackerHitPlaneCollection.h"
#include "edm4hep/TrackerHit3DCollection.h"
#include "edm4hep/TrackerHitSimTrackerHitLinkCollection.h"
#include "edm4hep/TrackerHit.h"

// DCH extension datamodel
#include "extension/DriftChamberDigiCollection.h"
#include "extension/MCRecoDriftChamberDigiAssociationCollection.h"
#include "extension/TrackCollection.h"
#include "extension/MutableTrack.h"
#include "extension/TrackerHit.h"

// STL
#include <unordered_map>
#include <vector>
#include <cmath>
#include <limits>
#include <stdexcept>

// ============================================================================
// Algorithm definition
// ============================================================================
class PerfectTracker : public Gaudi::Algorithm {
public:
  PerfectTracker(const std::string& name, ISvcLocator* svcLoc);

  StatusCode initialize() override;
  StatusCode execute(const EventContext& ctx) const override;
  StatusCode finalize() override;

private:
  // MC truth
  mutable k4FWCore::DataHandle<edm4hep::MCParticleCollection>
      m_mcParticles{"MCParticles", Gaudi::DataHandle::Reader, this};

  // Planar digi–sim links (vertex + silicon wrapper)
  mutable k4FWCore::DataHandle<edm4hep::TrackerHitSimTrackerHitLinkCollection>
      m_vtxBSimLinks{"VTXBSimDigiLinks", Gaudi::DataHandle::Reader, this};
  mutable k4FWCore::DataHandle<edm4hep::TrackerHitSimTrackerHitLinkCollection>
      m_vtxDSimLinks{"VTXDSimDigiLinks", Gaudi::DataHandle::Reader, this};
  mutable k4FWCore::DataHandle<edm4hep::TrackerHitSimTrackerHitLinkCollection>
      m_siWrBSimLinks{"SiWrBSimDigiLinks", Gaudi::DataHandle::Reader, this};
  mutable k4FWCore::DataHandle<edm4hep::TrackerHitSimTrackerHitLinkCollection>
      m_siWrDSimLinks{"SiWrDSimDigiLinks", Gaudi::DataHandle::Reader, this};

  // DCH digi–sim associations
  mutable k4FWCore::DataHandle<extension::MCRecoDriftChamberDigiAssociationCollection>
      m_dchSimLinks{"DCH_DigiSimAssociationCollection", Gaudi::DataHandle::Reader, this};

  // Output perfect tracks
  mutable k4FWCore::DataHandle<extension::TrackCollection>
      m_perfectTracks{"PerfectTracks", Gaudi::DataHandle::Writer, this};

  // Minimum pT cut (GeV) – just to be safe for weird MC
  Gaudi::Property<float> m_minPt{this, "MinPt", 0.1f,
                                 "Minimum transverse momentum of MC particle [GeV]"};
};

// ============================================================================
// ctor
// ============================================================================
PerfectTracker::PerfectTracker(const std::string& name, ISvcLocator* svcLoc)
    : Gaudi::Algorithm(name, svcLoc) {}

// ============================================================================
// initialize
// ============================================================================
StatusCode PerfectTracker::initialize() {
  auto sc = Gaudi::Algorithm::initialize();
  if (!sc.isSuccess()) return sc;

  info() << "PerfectTracker initialized (MinPt=" << m_minPt.value() << " GeV)"
         << endmsg;
  return StatusCode::SUCCESS;
}

// ============================================================================
// execute
// ============================================================================
StatusCode PerfectTracker::execute(const EventContext& ctx) const {
  (void)ctx; // we don't explicitly use the context here

  // --- Get inputs -----------------------------------------------------------
  const auto* mcParts = m_mcParticles.get();
  if (!mcParts) {
    error() << "MCParticles collection not found" << endmsg;
    return StatusCode::FAILURE;
  }

  const auto* vtxBLinks  = m_vtxBSimLinks.get();
  const auto* vtxDLinks  = m_vtxDSimLinks.get();
  const auto* siWrBLinks = m_siWrBSimLinks.get();
  const auto* siWrDLinks = m_siWrDSimLinks.get();
  const auto* dchLinks   = m_dchSimLinks.get();

  if (!vtxBLinks || !vtxDLinks || !siWrBLinks || !siWrDLinks || !dchLinks) {
    error() << "One or more sim–digi link collections are missing" << endmsg;
    return StatusCode::FAILURE;
  }

  // --- Output collection ----------------------------------------------------
  auto* outTracks = m_perfectTracks.createAndPut();
  if (!outTracks) {
    error() << "Could not create PerfectTracks collection" << endmsg;
    return StatusCode::FAILURE;
  }

  using HitList = std::vector<extension::TrackerHit>;
  std::unordered_map<int, HitList> hitsPerMC;
  hitsPerMC.reserve(mcParts->size());

  // For debug: keep DCH / planar counts separately
  std::unordered_map<int, int> dchHitsPerMC;
  std::unordered_map<int, int> planarHitsPerMC;

  // --------------------------------------------------------------------------
  // Helper lambdas
  // --------------------------------------------------------------------------

  // Planar detectors: links are podio::Link<edm4hep::TrackerHit, edm4hep::SimTrackerHit>
  auto collectPlanar =
      [&hitsPerMC, &planarHitsPerMC](const edm4hep::TrackerHitSimTrackerHitLinkCollection& links,
                                     const std::string& tag,
                                     MsgStream& log) {
        for (const auto& link : links) {
          auto sim = link.getTo();      // edm4hep::SimTrackerHit
          auto mc  = sim.getParticle(); // edm4hep::MCParticle

          if (!mc.isAvailable()) continue;

          int mcIndex = mc.getObjectID().index;

          auto baseHit = link.getFrom(); // edm4hep::TrackerHit (interface)
          if (!baseHit.isAvailable()) continue;

          bool ok = false;
          extension::TrackerHit extHit = extension::TrackerHit::makeEmpty();

          // Try to interpret as TrackerHitPlane
          try {
            auto planeHit = baseHit.as<edm4hep::TrackerHitPlane>();
            extHit = extension::TrackerHit(planeHit);
            ok = true;
          } catch (const std::runtime_error&) {
            // Not a plane hit, try 3D hit
            try {
              auto hit3D = baseHit.as<edm4hep::TrackerHit3D>();
              extHit = extension::TrackerHit(hit3D);
              ok = true;
            } catch (const std::runtime_error&) {
              ok = false;
            }
          }

          if (!ok || !extHit.isAvailable()) {
            log << MSG::DEBUG
                << "collectPlanar(" << tag
                << "): could not interpret edm4hep::TrackerHit as Plane/3D, skipping"
                << endmsg;
            continue;
          }

          hitsPerMC[mcIndex].push_back(extHit);
          planarHitsPerMC[mcIndex]++;
        }
      };

  // DCH: associations give you DriftChamberDigi directly
  auto collectDCH =
      [&hitsPerMC, &dchHitsPerMC](const extension::MCRecoDriftChamberDigiAssociationCollection& links) {
        for (const auto& link : links) {
          auto sim = link.getSim();      // edm4hep::SimTrackerHit
          auto mc  = sim.getParticle();  // edm4hep::MCParticle

          if (!mc.isAvailable()) continue;

          int mcIndex = mc.getObjectID().index;

          auto digi = link.getDigi();    // extension::DriftChamberDigi
          if (!digi.isAvailable()) continue;

          extension::TrackerHit extHit(digi);
          hitsPerMC[mcIndex].push_back(extHit);
          dchHitsPerMC[mcIndex]++;
        }
      };

  // --- Fill map: MC index -> list of hits ----------------------------------
  collectPlanar(*vtxBLinks,  "VTXB",  info());
  collectPlanar(*vtxDLinks,  "VTXD",  info());
  collectPlanar(*siWrBLinks, "SiWrB", info());
  collectPlanar(*siWrDLinks, "SiWrD", info());
  collectDCH(*dchLinks);

  // --- Build perfect tracks -------------------------------------------------
  unsigned int nTracks = 0;

  for (std::size_t i = 0; i < mcParts->size(); ++i) {
    const auto& mc = (*mcParts)[i];

    // Only stable primaries (you can tune this if needed)
    if (mc.getGeneratorStatus() != 1) continue;

    // Optional pT cut
    const auto& p = mc.getMomentum();
    const float px = static_cast<float>(p.x);
    const float py = static_cast<float>(p.y);
    const float pt = std::sqrt(px * px + py * py);
    if (pt < m_minPt) continue;

    auto it = hitsPerMC.find(static_cast<int>(i));
    if (it == hitsPerMC.end() || it->second.empty()) continue;

    const auto& hitVec = it->second;

    const int nPlanar = planarHitsPerMC.count(i) ? planarHitsPerMC.at(i) : 0;
    const int nDCH    = dchHitsPerMC.count(i) ? dchHitsPerMC.at(i) : 0;

    info() << "MC index " << i << " PDG " << mc.getPDG()
           << " has " << nPlanar << " planar hits and "
           << nDCH << " DCH hits (total " << hitVec.size() << ")"
           << endmsg;

    // Create new track
    extension::MutableTrack trk = outTracks->create();
    trk.setType(0);
    trk.setChi2(0.f);
    trk.setNdf(0);
    trk.setDEdx(0.f);
    trk.setDEdxError(0.f);
    trk.setRadiusOfInnermostHit(0.f);

    float minR2 = std::numeric_limits<float>::max();

    for (const auto& h : hitVec) {
      trk.addToTrackerHits(h);

      auto pos = h.getPosition();  // edm4hep::Vector3d
      const float x = static_cast<float>(pos.x);
      const float y = static_cast<float>(pos.y);
      const float r2 = x * x + y * y;
      if (r2 < minR2) minR2 = r2;
    }

    if (minR2 < std::numeric_limits<float>::max()) {
      trk.setRadiusOfInnermostHit(std::sqrt(minR2));
    }

    ++nTracks;
  }

  info() << "PerfectTracker: created " << nTracks
         << " perfect tracks in this event (planar + DCH)" << endmsg;

  return StatusCode::SUCCESS;
}

// ============================================================================
// finalize
// ============================================================================
StatusCode PerfectTracker::finalize() {
  info() << "PerfectTracker finalized" << endmsg;
  return Gaudi::Algorithm::finalize();
}

// ============================================================================
// Component declaration
// ============================================================================
DECLARE_COMPONENT(PerfectTracker)
