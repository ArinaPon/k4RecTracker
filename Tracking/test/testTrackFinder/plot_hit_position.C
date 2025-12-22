void plot_hit_position(const char* filename = "out_tracks.root") {
    TFile *f = TFile::Open(filename);
    if (!f || f->IsZombie()) {
        std::cerr << "Could not open file: " << filename << std::endl;
        return;
    }

    TTree *t = (TTree*)f->Get("events");
    if (!t) {
        std::cerr << "Could not find 'events' tree." << std::endl;
        return;
    }

    gStyle->SetOptStat(0);
    auto c1 = new TCanvas("c1", "Hit Positions", 1200, 800);
    c1->Divide(2,2);

    // 1. X positions for DCH digis
    c1->cd(1);
    auto hx = new TH1F("hx", "DCH x [mm];x [mm];Counts", 100, -2000, 2000);
    t->Draw("DCH_DigiCollection.position.x>>hx", "", "hist");
    gPad->SetLogy();

    // 2. Y positions
    c1->cd(2);
    auto hy = new TH1F("hy", "DCH y [mm];y [mm];Counts", 100, -2000, 2000);
    t->Draw("DCH_DigiCollection.position.y>>hy", "", "hist");
    gPad->SetLogy();

    // 3. Z positions
    c1->cd(3);
    auto hz = new TH1F("hz", "DCH z [mm];z [mm];Counts", 100, -3000, 3000);
    t->Draw("DCH_DigiCollection.position.z>>hz", "", "hist");
    gPad->SetLogy();

    // 4. Radial distance √(x² + y²)
    c1->cd(4);
    auto hr = new TH1F("hr", "DCH r = √(x^{2} + y^{2}) [mm];r [mm];Counts", 100, 0, 2000);
    t->Draw("sqrt(DCH_DigiCollection.position.x**2 + DCH_DigiCollection.position.y**2)>>hr", "", "hist");
    gPad->SetLogy();

    c1->SaveAs("DCH_hit_positions.png");
    std::cout << "✅ Saved plot to DCH_hit_positions.png" << std::endl;
}
