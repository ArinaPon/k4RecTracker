void list_collections(const char* filename = "out_tracks.root", const char* output = "collections.txt") {
    TFile *f = TFile::Open(filename);
    if (!f || f->IsZombie()) {
        std::cerr << "❌ Could not open file: " << filename << std::endl;
        return;
    }

    TTree *t = (TTree*)f->Get("events");
    if (!t) {
        std::cerr << "❌ Could not find TTree named 'events' in file." << std::endl;
        return;
    }

    std::ofstream fout(output);
    if (!fout.is_open()) {
        std::cerr << "❌ Could not open output file: " << output << std::endl;
        return;
    }

    fout << "📦 Branches (collections) in 'events' TTree from " << filename << ":\n\n";
    for (TObjArrayIter next(t->GetListOfBranches()); auto* obj = next();) {
        TBranch *branch = (TBranch*)obj;
        fout << branch->GetName() << "\n";
    }

    fout.close();
    std::cout << "✅ Done. Saved branch names to: " << output << std::endl;
}
