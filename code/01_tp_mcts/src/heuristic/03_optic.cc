namespace tp::heuristics::optic {
double score(double raw_cost) {
    return 1.0 / (1.0 + raw_cost);
}

// The length is computed by OPTIC for this leaf's committed prefix.
PaperFormula method() {
    return {{"optic", ReferencePlanner{"optic-reference/optic-clp"}}, score};
}
} // namespace tp::heuristics::optic
