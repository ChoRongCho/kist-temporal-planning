#include "paper_metrics.h"
#include "exact_time.h"

#include <cmath>
#include <iomanip>
#include <istream>
#include <limits>
#include <optional>
#include <ostream>
#include <stdexcept>
#include <vector>

namespace tp::heuristics {
namespace {
using Bound = std::optional<ExactTime>;

// Edge (i, j, c) denotes t_j - t_i <= c.
class DifferenceConstraints {
public:
    explicit DifferenceConstraints(int timepoints)
        : distances(timepoints, std::vector<Bound>(timepoints)) {
        for (int i = 0; i < timepoints; ++i) distances[i][i] = 0;
    }

    void add(int from, int to, const ExactTime& upper) {
        auto& bound = distances.at(from).at(to);
        if (!bound || upper < *bound) bound = upper;
    }

    bool close() {
        const int count = static_cast<int>(distances.size());
        for (int via = 0; via < count; ++via) {
            for (int from = 0; from < count; ++from) {
                if (!distances[from][via]) continue;
                for (int to = 0; to < count; ++to) {
                    if (!distances[via][to]) continue;
                    const ExactTime candidate = *distances[from][via] + *distances[via][to];
                    add(from, to, candidate);
                }
            }
            if (*distances[via][via] < 0) return false;
        }
        return true;
    }

    const Bound& upper(int from, int to) const { return distances.at(from).at(to); }
    bool has_timepoint(int id) const {
        return id >= 0 && static_cast<std::size_t>(id) < distances.size();
    }

private:
    std::vector<std::vector<Bound>> distances;
};

template<class T>
T read(std::istream& input) {
    T value;
    if (!(input >> value)) throw std::invalid_argument("Incomplete paper metric input");
    return value;
}

int read_count(std::istream& input) {
    const int count = read<int>(input);
    if (count < 0) throw std::invalid_argument("Expected a nonnegative count");
    return count;
}

ExactTime read_time(std::istream& input) {
    const auto token = read<std::string>(input);
    if (token.find_first_of(".eE") != std::string::npos)
        throw std::invalid_argument("Use integer or exact rational times, such as 1/10");
    return fraction_token(token);
}

DifferenceConstraints read_network(std::istream& input) {
    const int timepoints = read_count(input);
    const int edges = read_count(input);
    if (timepoints == 0) throw std::invalid_argument("Timepoint 0 is the time origin");
    DifferenceConstraints graph(timepoints);
    for (int i = 0; i < edges; ++i) {
        const int from = read<int>(input);
        const int to = read<int>(input);
        if (!graph.has_timepoint(from) || !graph.has_timepoint(to))
            throw std::invalid_argument("Unknown timepoint in a difference constraint");
        graph.add(from, to, read_time(input));
    }
    return graph;
}

void require_end(std::istream& input) {
    std::string extra;
    if (input >> extra) throw std::invalid_argument("Unexpected extra paper metric input");
}

void print_cost(std::ostream& output, const ExactTime& h) {
    const double cost = h.convert_to<double>();
    if (!std::isfinite(cost)) throw std::invalid_argument("Paper metric cost outside floating-point range");
    output << "\"h\":" << cost << ",\"score\":" << 1 / (1 + cost);
}

// Karpas et al., ICAPS 2015, Using Temporal Landmarks.
// The input is the STP formed by extracted landmarks and path constraints.
void landmark_makespan(DifferenceConstraints graph, std::istream& input, std::ostream& output) {
    const int end = read<int>(input);
    require_end(input);
    if (!graph.has_timepoint(end)) throw std::invalid_argument("Unknown landmark end timepoint");
    if (!graph.close()) {
        output << "{\"h\":null,\"score\":0,\"consistent\":false}\n";
        return;
    }
    const auto& known_bound = graph.upper(end, 0);
    if (!known_bound || *known_bound > 0)
        throw std::invalid_argument("The landmark STP must constrain the end to be nonnegative");
    output << '{';
    print_cost(output, -*known_bound);
    output << ",\"consistent\":true}\n";
}

// Gerevini et al., JAIR 2006, Definition 6 and TimeThreats in Section 3.
// The delay is supplied by the insertion's RelaxedTimePlan call.
void time_threats(DifferenceConstraints structural, std::istream& input, std::ostream& output) {
    const int start = read<int>(input);
    const int end = read<int>(input);
    const ExactTime scheduled_start = read_time(input);
    const ExactTime delay = read_time(input);
    const int scheduled_count = read_count(input);
    if (!structural.has_timepoint(start) || !structural.has_timepoint(end) ||
            scheduled_start < 0 || delay < 0 || start == end)
        throw std::invalid_argument("Expected a scheduled durative insertion and a nonnegative delay");
    if (!structural.close()) throw std::invalid_argument("Inconsistent TDA constraints");

    std::vector<Bound> slack(scheduled_count);
    std::vector<int> threatened;
    for (int row = 0; row < scheduled_count; ++row) {
        const int target_start = read<int>(input);
        const int target_end = read<int>(input);
        const ExactTime opens = read_time(input);
        const ExactTime closes = read_time(input);
        if (!structural.has_timepoint(target_start) || !structural.has_timepoint(target_end) ||
                opens > closes)
            throw std::invalid_argument("Invalid scheduled action or chosen time window");
        const auto& order = structural.upper(target_start, end);
        if (!order || *order >= 0) continue;
        auto scheduled = structural;
        scheduled.add(target_start, 0, -opens);
        scheduled.add(0, target_end, closes);
        if (!scheduled.close())
            throw std::invalid_argument("Inconsistent chosen time window for a scheduled action");
        const auto& latest_start = scheduled.upper(0, start);
        const auto& negative_earliest_start = scheduled.upper(start, 0);
        if (!latest_start || *latest_start < scheduled_start ||
                (negative_earliest_start && -*negative_earliest_start > scheduled_start))
            throw std::invalid_argument("Starting schedule does not satisfy the chosen time window");
        slack[row] = *latest_start - scheduled_start;
        if (delay > *slack[row]) threatened.push_back(row);
    }
    require_end(input);

    output << '{';
    print_cost(output, ExactTime(threatened.size()));
    output << ",\"slack_by_action\":[";
    for (std::size_t row = 0; row < slack.size(); ++row) {
        if (row) output << ',';
        if (slack[row]) output << slack[row]->convert_to<double>();
        else output << "null";
    }
    output << "],\"threatened_actions\":[";
    for (std::size_t i = 0; i < threatened.size(); ++i) {
        if (i) output << ',';
        output << threatened[i];
    }
    output << "]}\n";
}
}

int run_paper_metric(std::string_view name, std::istream& input, std::ostream& output) {
    output << std::setprecision(std::numeric_limits<double>::max_digits10);
    if (name == "temporal-landmark-makespan") landmark_makespan(read_network(input), input, output);
    else if (name == "lpg-td-time-threats") time_threats(read_network(input), input, output);
    else throw std::invalid_argument("Expected temporal-landmark-makespan or lpg-td-time-threats");
    return 0;
}
} // namespace tp::heuristics
