// 별도 온라인 실험 모드의 표준 입출력 명령을 처리한다.
// 모델 적재, 상태 조회, 탐색, 행동 적용을 연결한다.
#include "online.h"
#include <cmath>
#include <iomanip>
#include <iostream>
#include <limits>
#include <sstream>
#include <stdexcept>

namespace tp::online {
namespace {
void snapshot(std::ostream& out, const Model& model, const State& state) {
    out << "{\"time\":" << double(state.now) / SECOND
        << ",\"terminal\":" << (model.terminal(state) ? "true" : "false")
        << ",\"active\":" << state.active.size() << ",\"facts\":[";
    bool comma = false;
    for (size_t i = 0; i < state.facts.size(); ++i) if (state.facts[i]) {
        if (comma) out << ','; comma = true; out << i;
    }
    out << "],\"numbers\":[";
    for (size_t i = 0; i < state.numbers.size(); ++i) { if (i) out << ','; out << state.numbers[i]; }
    out << "],\"pending_ends\":[";
    comma = false;
    for (const auto& a : state.active) {
        if (comma) out << ','; comma = true;
        out << "{\"action\":" << a.id << ",\"end\":" << double(a.end) / SECOND << '}';
    }
    out << "]}";
}
void trace(std::ostream& out, const std::vector<Started>& started) {
    out << '[';
    for (size_t i = 0; i < started.size(); ++i) {
        if (i) out << ',';
        const auto& a = started[i];
        out << "{\"id\":" << a.id << ",\"start\":" << double(a.start)/SECOND
            << ",\"end\":" << double(a.end)/SECOND << '}';
    }
    out << ']';
}
void error(const std::string& message) {
    std::cout << "{\"error\":\"";
    for (char c : message) {
        if (c == '"' || c == '\\') std::cout << '\\';
        std::cout << (static_cast<unsigned char>(c) < 32 ? ' ' : c);
    }
    std::cout << "\"}" << std::endl;
}
} // 익명 네임스페이스

// 표준 입력에서 명령을 받고 응답 한 줄을 표준 출력으로 반환한다.
int serve() {
    std::cout << std::setprecision(15);
    std::cout << "{\"protocol\":\"TPMCTS_ONLINE1\",\"abi\":1}" << std::endl;
    std::unique_ptr<Model> model;
    State state;
    std::unordered_set<std::string> history;
    std::mt19937 random(0);
    std::string line;
    while (std::getline(std::cin, line)) {
        try {
            std::istringstream input(line);
            std::string command; input >> command;
            if (command == "CLOSE") { std::cout << "{\"closed\":true}" << std::endl; return 0; }
            if (command == "MODEL") {
                long long bytes = 0; input >> bytes;
                if (!input || model || bytes <= 0 || bytes > 64 * 1024 * 1024) throw std::runtime_error("Invalid online model transfer");
                std::string payload(bytes, '\0');
                if (!std::cin.read(payload.data(), bytes)) throw std::runtime_error("Truncated online model transfer");
                std::istringstream data(payload); model = std::make_unique<Model>(data); state = model->initial;
                history.insert(model->key(state));
                std::cout << "{\"ready\":true}" << std::endl;
            } else if (!model) throw std::runtime_error("Online model not initialized");
            else if (command == "SEED") {
                unsigned seed; input >> seed; if (!input) throw std::runtime_error("Invalid seed"); random.seed(seed);
                std::cout << "{\"seeded\":true}" << std::endl;
            } else if (command == "SNAPSHOT") {
                snapshot(std::cout, *model, state); std::cout << std::endl;
            } else if (command == "ADVANCE") {
                Tick delta = -1; input >> delta;
                if (!input || delta < 0) throw std::runtime_error("Invalid clock advance");
                State next = state; std::vector<Started> started;
                model->advance(next, next.now + delta, &started); state = std::move(next);
                std::cout << "{\"state\":"; snapshot(std::cout, *model, state);
                std::cout << ",\"started\":"; trace(std::cout, started); std::cout << '}' << std::endl;
            } else if (command == "DECIDE") {
                int depth = 0, iterations = 0; double seconds = 0, exploration = 0;
                input >> depth >> iterations >> seconds >> exploration;
                if (!input || depth <= 0 || iterations < -1 || iterations == 0 || !std::isfinite(seconds)
                    || seconds <= 0 || !std::isfinite(exploration) || exploration < 0)
                    throw std::runtime_error("Invalid online search configuration");
                auto result = search(*model, state, depth, iterations, seconds, exploration, random, history);
                std::cout << "{\"action\":" << result.action << ",\"iterations\":" << result.iterations
                    << ",\"decision_s\":" << result.seconds << ",\"state_nodes\":" << result.nodes
                    << ",\"wait_until_ticks\":" << (result.action == -1 ? model->next_event(state) : 0)
                    << ",\"candidates\":[";
                bool comma = false;
                for (const auto& c : result.candidates) {
                    if (comma) std::cout << ','; comma = true;
                    std::cout << "{\"id\":" << c.action << ",\"visits\":" << c.visits
                        << ",\"value\":" << c.value << ",\"prior\":" << c.prior << '}';
                }
                std::cout << "]}" << std::endl;
            } else if (command == "APPLY") {
                int id = -2; Tick elapsed = -1, wait_until = 0;
                input >> id >> elapsed >> wait_until;
                if (!input || elapsed < 0) throw std::runtime_error("Invalid online action");
                std::vector<Started> started;
                // 이 실험 모드에서는 decision에 쓴 실제 경과시간도 실행 시계에 반영한다.
                // 그동안 발생한 고정 event와 자동 종료를 먼저 처리한 뒤 선택한 action을 다시 검사한다.
                State advanced = state;
                model->advance(advanced, advanced.now + elapsed, &started);
                state = std::move(advanced);
                if (id == -1) {
                    if (wait_until < 0 || wait_until >= model->horizon) throw std::runtime_error("Invalid wait target");
                    State next = state;
                    if (wait_until > state.now) model->advance(next, wait_until, &started);
                    state = std::move(next);
                } else {
                    State next = model->step(state, id, &started); state = std::move(next);
                }
                history.insert(model->key(state));
                std::cout << "{\"state\":"; snapshot(std::cout, *model, state);
                std::cout << ",\"started\":"; trace(std::cout, started); std::cout << '}' << std::endl;
            } else throw std::runtime_error("Unknown online command");
        } catch (const std::exception& e) { error(e.what()); if (!std::cin) return 1; }
    }
    return 0;
}
} // 네임스페이스 tp::online
