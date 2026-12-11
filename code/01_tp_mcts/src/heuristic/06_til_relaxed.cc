namespace tp::heuristics::til_relaxed {
double score(double raw_cost) {
    return 1.0 / (1.0 + raw_cost);
}

// COLIN-TRH evaluates the prefix and asks COLIN to solve its relaxed subproblem.
PaperFormula method() {
    return {{"til_relaxed", ReferencePlanner{"til-reference/colin-trh", "til-reference/colin-clp"}}, score};
}
} // namespace tp::heuristics::til_relaxed
