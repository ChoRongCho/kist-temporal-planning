// Python에서 컴파일한 모델과 명령을 받아 처리하는 C++ 실행 진입점이다.
// 세션은 실제 상태와 STN을 보관하고, DECIDE에 필요한 탐색 트리를 관리한다.
#include "c_api.h"
#include "online.h"
#include "heuristic/heuristic.cc"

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
} // 익명 네임스페이스

int main(int argc, char** argv) {
    // 명령줄 옵션에 따라 논문 지표 진단, 온라인 실험 서버, 기본 탐색 서버로 진입한다.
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
                // MODEL 명령 다음에는 줄바꿈을 포함할 수 있는 모델 본문이 지정된 바이트 수만큼 온다.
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
                } else if (tp::heuristics::handle_command(session.get(), command, input, std::cin, std::cout)) {
                    continue;
                } else if (command == "SNAPSHOT") {
                    int probe = 0;
                    input >> probe;
                    end_of_command(input);
                    response(tp_snapshot(session.get(), probe));
                // DECIDE는 다음 action을 계산한다. APPLY를 받아야 실행 상태가 바뀐다.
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
