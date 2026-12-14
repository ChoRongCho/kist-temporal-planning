// 직렬화된 leaf 입력을 TemporalInput이나 SapaInput으로 읽어 선택한 비용 함수를 호출한다.
#include "leaf_input.h"

#include <algorithm>
#include <cmath>
#include <iomanip>
#include <istream>
#include <ostream>
#include <stdexcept>

namespace tp::heuristics {
namespace {
template<class T> T read(std::istream& in) {
    T value;
    if (!(in >> value)) throw std::invalid_argument("Incomplete grounded leaf");
    return value;
}
std::vector<int> ids(std::istream& in) {
    int n = read<int>(in);
    if (n < 0) throw std::invalid_argument("Negative literal count");
    std::vector<int> result(n);
    for (auto& i : result) i=read<int>(in);
    std::sort(result.begin(), result.end());
    return result;
}

TemporalInput read_temporal_input(std::istream& in) {
    TemporalInput task;
    task.n=read<int>(in); task.gap=read<double>(in); task.now=read<double>(in);
    task.initial=ids(in); task.goals=ids(in); task.final_goals=ids(in);
    task.final_deadline=read<double>(in); task.mandatory_remaining=read<double>(in);
    int count=read<int>(in);
    for (int i=0;i<count;++i) { int f=read<int>(in); task.checkpoints.emplace_back(f,read<double>(in)); }
    count=read<int>(in);
    for (int i=0;i<count;++i) {
        // 각 event는 짝이 되는 endpoint, duration 범위, 전제조건과 효과를 담는다.
        TemporalEvent e;
        e.mate=read<int>(in); e.stage=read<int>(in); e.lo=read<double>(in);
        e.hi=read<double>(in); e.fixed=read<double>(in); e.earliest=read<double>(in);
        e.pre=ids(in); e.effects=ids(in); e.invariant=ids(in);
        task.events.push_back(std::move(e));
    }
    count=read<int>(in);
    for (int i=0;i<count;++i) {
        const int f=read<int>(in), m=read<int>(in);
        auto& windows_f=task.windows[f];
        for(int k=0;k<m;++k) {
            double a=read<double>(in), b=read<double>(in);
            windows_f.emplace_back(a,b<0?INF:b);
        }
    }
    return task;
}

std::optional<ExactTime> read_sapa_input(std::istream& input, SapaCost cost) {
    const auto integer = [&]() {
        int n;
        if (!(input >> n) || n < 0) throw std::invalid_argument("Invalid Sapa leaf integer");
        return n;
    };
    const auto time = [&]() {
        std::string token;
        if (!(input >> token)) throw std::invalid_argument("Missing Sapa leaf time");
        return fraction_token(token);
    };
    const int count = integer();
    const auto facts = [&]() {
        Bits bits((count + 63) / 64);
        int n = integer();
        while (n--) {
            const int f = integer();
            if (f >= count) throw std::invalid_argument("Invalid Sapa leaf fact");
            bits[f/64] |= uint64_t{1} << (f%64);
        }
        return bits;
    };
    // Sapa 입력에서는 시작 fact와 목표 fact를 먼저 읽고, 목표별 deadline은 별도로 저장한다.
    const auto initial = facts(), targets = facts();
    const auto horizon = time();
    std::vector<std::optional<ExactTime>> due(count);
    for (int n = integer(); n; --n) {
        const int f = integer();
        due.at(f) = time();
    }
    std::vector<SapaAction> actions;
    for (int n = integer(); n; --n) {
        SapaAction action{facts(), facts(), facts(), time(), std::nullopt};
        auto latest = time();
        if (latest >= 0) action.latest_start = latest;
        actions.push_back(std::move(action));
    }
    std::vector<std::pair<ExactTime, Bits>> pending;
    for (int n = integer(); n; --n) {
        const auto at = time();
        pending.emplace_back(at, facts());
    }
    return cost({count, initial, targets, due, actions, pending, 0,
                 horizon < 0 ? std::nullopt : std::optional<ExactTime>{horizon}});
}
} // 익명 네임스페이스

void read_leaf_cost(const PaperComponent& component, std::istream& input, std::ostream& output) {
    output << std::setprecision(17);
    // 등록된 비용 함수에 맞춰 직렬화된 입력을 해석하며 도달 불가 비용은 dead_end로 전달한다.
    if (const auto* sapa = std::get_if<SapaCost>(&component.source)) {
        const auto cost = read_sapa_input(input, *sapa);
        if (cost) output << cost->convert_to<double>();
        else output << "dead_end";
    } else {
        const auto cost = std::get<TemporalCost>(component.source)(read_temporal_input(input));
        if (std::isfinite(cost)) output << std::max(0., cost);
        else output << "dead_end";
    }
}
} // 네임스페이스 tp::heuristics
