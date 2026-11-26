#pragma once
#include "pomcp/temporal.h"
namespace pomcp {
struct PtrpgStnDiagnostics {
    std::uint64_t evaluations=0, stn_checks=0, stn_rejected=0, serial_rejected=0;
    double last_value=0;
};
// POMCP history/belief search with the original TP-MCTS PTRPG and exact STN.
// This first adapter supports sequential Tomato actions, not concurrent search.
class PtrpgStnModel final : public Model {
public:
    PtrpgStnModel(const TemporalModel& model, std::uint64_t seed, const std::string& heuristic = "ptrpg", bool sequential = true);
    ~PtrpgStnModel();
    std::vector<Action> actions(const StatePtr&, const History&) const override;
    Step sample(const StatePtr&, const Action&, Random&) const override;
    bool is_terminal(const StatePtr&) const override;
    double evaluate(const StatePtr&, const History&, Random&) const;
    bool temporally_consistent(const StatePtr&, const Action&) const;
    // Empty unless every represented public state has physical candidates,
    // but none survives the temporal filter. Never selects a private/MAP world.
    std::string temporal_dead_end_reason(const Particles&, const History&) const;
    const PtrpgStnDiagnostics& diagnostics() const;
    void reset_diagnostics() const;
private:
    struct Impl;
    std::unique_ptr<Impl> impl_;
};
} // namespace pomcp
