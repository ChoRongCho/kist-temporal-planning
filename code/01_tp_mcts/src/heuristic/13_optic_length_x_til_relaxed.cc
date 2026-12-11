namespace tp::heuristics::optic_length_x_til_relaxed {
double combine(double plan_length, double til_cost) {
    if (std::isinf(plan_length) || std::isinf(til_cost)) return INF;
    // 1 / (1 + h) is the product of the two component scores.
    const double h = plan_length + til_cost + plan_length * til_cost;
    if (!std::isfinite(h)) throw std::runtime_error("Non-finite product of finite paper costs");
    return h;
}

double score(double raw_cost) {
    return 1.0 / (1.0 + raw_cost);
}

PaperFormula method() {
    return {{"optic", ReferencePlanner{"optic-reference/optic-clp"}}, score,
            PaperComponent{"til_relaxed", ReferencePlanner{"til-reference/colin-trh", "til-reference/colin-clp"}}, combine};
}
} // namespace tp::heuristics::optic_length_x_til_relaxed
