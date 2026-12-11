namespace tp::heuristics::til_relaxed_mod {

double score(double relaxation) {
    return 1.0 / (1.0 + relaxation);
}

PaperFormula method() {
    return {{"til_relaxed_mod", ReferencePlanner{"til-reference/colin-trh-mod",
                                                "til-reference/colin-clp"}}, score};
}

} // namespace tp::heuristics::til_relaxed_mod
