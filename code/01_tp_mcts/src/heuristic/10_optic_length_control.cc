namespace tp::heuristics::optic_length_control {
double score(double raw_cost) {
    return 1.0 / (1.0 + raw_cost);
}

// Experimental control: replay the same prefix with the same OPTIC binary.
PaperFormula method() {
    return {{"optic", ReferencePlanner{"optic-reference/optic-clp"}}, score};
}
} // namespace tp::heuristics::optic_length_control
