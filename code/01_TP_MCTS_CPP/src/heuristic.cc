#include "heuristic.h"
#include "stn.h"
#include <algorithm>
#include <cmath>
#include <stdexcept>

namespace tp {

double heuristic(const Model& model, const Bits& state, const STN& stn, bool has_parent) {
    double current = has_parent ? stn.time(1) : 0, t = current;
    Bits positive = state, negative(model.words);
    for (int i = 0; i < model.words; ++i) negative[i] = model.initial_keys[i] & ~state[i];
    std::vector<bool> remaining(model.actions.size(), true);
    std::vector<double> earliest(model.actions.size(), INF);
    for (int i = 0; i < int(model.actions.size()); ++i) {
        const auto& a = model.actions[i];
        if (a.kind == 2 && (state[a.execution / 64] & (uint64_t(1) << (a.execution % 64)))) {
            if (!has_parent) earliest[i] = current;
            else {
                auto found = std::find_if(stn.pending.begin(), stn.pending.end(), [i](const Pending& p) { return p.action == i; });
                if (found == stn.pending.end()) throw std::runtime_error("Active end absent from STN");
                earliest[i] = stn.time(found->end);
            }
        }
    }
    while (t <= model.deadline && !subset(model.goals, positive)) {
        Bits next_pos = positive, next_neg = negative;
        for (int i = 0; i < int(model.actions.size()); ++i) {
            if (!remaining[i]) continue;
            const auto& a = model.actions[i];
            if (a.kind == 2 && earliest[i] > t) continue;
            if (!subset(a.pos, positive) || !subset(a.neg, negative)) continue;
            if (a.kind == 1) earliest[a.pair] = std::min(earliest[a.pair], t + a.duration);
            for (int w = 0; w < model.words; ++w) { next_pos[w] |= a.add[w]; next_neg[w] |= a.del[w]; }
            remaining[i] = false;
        }
        if (next_pos != positive || next_neg != negative) {
            positive.swap(next_pos); negative.swap(next_neg);
        } else {
            double next_time = INF;
            for (int i = 0; i < int(model.actions.size()); ++i) {
                const auto& a = model.actions[i];
                if (a.kind == 2 && remaining[i] && subset(a.pos, positive) && subset(a.neg, negative))
                    next_time = std::min(next_time, earliest[i]);
            }
            if (next_time <= t && std::isfinite(next_time)) throw std::runtime_error("TRPG made no progress");
            t = next_time;
        }
    }
    if (t > model.deadline) return 0;
    if (t == 0) return 1;
    double z1 = std::log(t / (model.deadline + 1 - t));
    return 1 / (1 + std::exp(-(-.5 * z1 + 1)));
}

} // namespace tp
