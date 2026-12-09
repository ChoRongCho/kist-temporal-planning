// Persistent executable frontend. Python sends compiled models and commands;
// all state, temporal constraints and search remain in this C++ process.
#include "c_api.h"
#include "online.h"
#include "heuristic/paper_metrics.h"
#include "heuristic/pddl_replay.h"
#include "heuristic/sapa_rtpg.h"
#include "search.h"

#include <cmath>
#include <iostream>
#include <memory>
#include <sstream>
#include <stdexcept>
#include <string>

namespace {
constexpr const char* protocol = "TPMCTS_PROCESS1";

void error(const std::string& message) {
    const char* hex = "0123456789abcdef";
    std::cout << "{\"error\":\"";
    for (unsigned char c : message) {
        if (c == '"' || c == '\\') std::cout << '\\' << char(c);
        else if (c < 32) std::cout << "\\u00" << hex[c >> 4] << hex[c & 15];
        else std::cout << char(c);
    }
    std::cout << "\"}" << std::endl;
}

void end_of_command(std::istringstream& input) {
    std::string extra;
    if (!input || input >> extra) throw std::runtime_error("Invalid command arguments");
}

void response(const char* result) {
    if (!result) throw std::runtime_error(tp_error());
    std::cout << result << std::endl;
}
} // namespace

int main(int argc, char** argv) {
    if (argc == 3 && std::string(argv[1]) == "--paper-metric") {
        try {
            return tp::heuristics::run_paper_metric(argv[2], std::cin, std::cout);
        } catch (const std::exception& problem) {
            std::cerr << problem.what() << '\n';
            return 2;
        }
    }
    if (argc == 2 && std::string(argv[1]) == "--online-server") return tp::online::serve();
    if (argc == 2 && std::string(argv[1]) == "--version") {
        std::cout << "tp_mcts 1 (" << protocol << ")\n";
        return 0;
    }
    if (argc != 2 || std::string(argv[1]) != "--server") {
        std::cerr << "Usage: tp_mcts --server | --version | --paper-metric NAME\n";
        return argc == 2 && std::string(argv[1]) == "--help" ? 0 : 2;
    }
    std::ios::sync_with_stdio(false);
    std::unique_ptr<void, decltype(&tp_destroy)> session(nullptr, tp_destroy);
    std::cout << "{\"protocol\":\"" << protocol << "\",\"abi\":" << tp_abi_version() << "}" << std::endl;
    std::string line;
    while (std::getline(std::cin, line)) {
        try {
            std::istringstream input(line);
            std::string command;
            input >> command;
            if (command == "MODEL") {
                long long size = 0;
                input >> size;
                end_of_command(input);
                if (session || size <= 0)
                    throw std::runtime_error("Invalid model transfer");
                std::string model(static_cast<std::size_t>(size), '\0');
                if (!std::cin.read(model.data(), size)) throw std::runtime_error("Truncated model transfer");
                session.reset(tp_create(model.c_str()));
                if (!session) throw std::runtime_error(tp_error());
                std::cout << "{\"ready\":true}" << std::endl;
            } else if (command == "CLOSE") {
                end_of_command(input);
                session.reset();
                std::cout << "{\"closed\":true}" << std::endl;
                return 0;
            } else {
                if (!session) throw std::runtime_error("Model not initialized");
                if (command == "CONFIG") {
                    unsigned long long seed=0;int k=0;input>>seed>>k;end_of_command(input);
                    response(tp_configure(session.get(),seed,k));
                } else if (command == "HEURISTIC") {
                    std::string name;
                    input >> name;
                    end_of_command(input);
                    response(tp_set_heuristic(session.get(), name.c_str()));
                } else if (command == "LEAF_MODEL") {
                    end_of_command(input);
                    tp::heuristics::write_leaf_model(*static_cast<tp::Session*>(session.get()), std::cout);
                } else if (command == "SAPA_PDDL") {
                    auto& native = *static_cast<tp::Session*>(session.get());
                    std::string name;
                    int count;
                    if (!(input >> name >> count) || count < 0 || count > native.model.facts)
                        throw std::invalid_argument("Invalid PDDL fact list for Sapa");
                    tp::Bits facts(native.model.words);
                    for (int i = 0; i < count; ++i) {
                        int fact;
                        if (!(input >> fact) || fact < 0 || fact >= native.model.facts)
                            throw std::invalid_argument("Invalid PDDL fact ID for Sapa");
                        facts[fact / 64] |= uint64_t{1} << (fact % 64);
                    }
                    end_of_command(input);
                    native.evaluator = tp::heuristics::make_pddl_sapa_evaluator(native.model, name, facts);
                    std::cout << "{\"heuristic\":\"" << name << "\"}" << std::endl;
                } else if (command == "PDDL_REPLAY" || command == "PAPER_LEAF") {
                    std::string name;
                    input >> name;
                    end_of_command(input);
                    tp::heuristics::use_pddl_replay(*static_cast<tp::Session*>(session.get()), name, std::cin, std::cout, command == "PAPER_LEAF");
                    std::cout << "{\"heuristic\":\"" << name << "\"}" << std::endl;
                } else if (command == "EVALUATE") {
                    end_of_command(input);
                    response(tp_evaluate(session.get()));
                } else if (command == "SNAPSHOT") {
                    int probe = 0;
                    input >> probe;
                    end_of_command(input);
                    response(tp_snapshot(session.get(), probe));
                } else if (command == "DECIDE") {
                    int depth = 0, interval = 0, iterations = 0, details = 0;
                    double constant = 0, seconds = 0;
                    input >> depth >> constant >> interval >> iterations >> seconds >> details;
                    end_of_command(input);
                    if (depth <= 0 || !std::isfinite(constant) || !std::isfinite(seconds)
                        || constant < 0 || seconds < 0 || iterations < -1 || interval<0 || interval>3)
                        throw std::runtime_error("Invalid search configuration");
                    response(tp_decide(session.get(), depth, constant, interval, iterations, seconds, details));
                } else if (command == "APPLY") {
                    int action = 0, override = 0;
                    double time = 0;
                    input >> action >> override >> time;
                    end_of_command(input);
                    if (!std::isfinite(time)) throw std::runtime_error("Invalid action time");
                    response(tp_apply(session.get(), action, override, time));
                } else throw std::runtime_error("Unknown command: " + command);
            }
        } catch (const std::exception& e) {
            error(e.what());
            if (!std::cin) return 1;
        }
    }
    return 0;
}
