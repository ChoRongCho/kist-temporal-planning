// Brandão et al. (JAIR 2026), §§4.1–4.4: 실행 상태를 보존하는 surrogate,
// label 동기화 merge, goal-makespan formula의 역전파와 h-preserving shrink.
namespace tp::heuristics::temporal_merge_and_shrink {
namespace {

using Assignment = std::pair<int, bool>;
using Assignments = std::vector<Assignment>;

struct Rule {
    Assignments pre, effects;
    std::vector<int> reads, writes, invariant, end_reads, end_writes;
    int running = -1;
    bool starts = false, ends = false;
    double minimum = 0, maximum = 0, earliest = 0;

    bool operator==(const Rule& rhs) const {
        return std::tie(pre, effects, reads, writes, invariant, end_reads, end_writes,
                        running, starts, ends, minimum, maximum, earliest) ==
               std::tie(rhs.pre, rhs.effects, rhs.reads, rhs.writes, rhs.invariant, rhs.end_reads,
                        rhs.end_writes, rhs.running, rhs.starts, rhs.ends, rhs.minimum,
                        rhs.maximum, rhs.earliest);
    }
};

struct Surrogate {
    std::vector<Rule> rules;
    std::vector<bool> initial;
    std::vector<double> use, change;
    std::vector<int> execution_variables;
};

void set(Assignments& assignments, int variable, bool value) {
    for (auto& item : assignments) {
        if (item.first == variable) {
            item.second = value;
            return;
        }
    }
    assignments.emplace_back(variable, value);
}

std::vector<int> variables(const std::vector<int>& literals) {
    std::vector<int> result;
    for (const int literal : literals) result.push_back(literal / 2);
    return result;
}

Surrogate make_surrogate(const TemporalInput& task) {
    Surrogate result;
    result.initial.resize(task.n / 2);
    result.use.resize(task.n / 2, task.now);
    result.change = result.use;
    for (const int literal : task.initial) result.initial.at(literal / 2) = literal % 2 == 0;
    const auto add_variable = [&](bool initial, double ready) {
        const int id = int(result.initial.size());
        result.initial.push_back(initial);
        result.use.push_back(ready);
        result.change.push_back(ready);
        return id;
    };
    std::vector<int> execution(task.events.size(), -1);
    std::vector<std::vector<int>> protect(task.n);
    std::vector<int> fixed_instants;
    for (std::size_t i = 0; i < task.events.size(); ++i) {
        const auto& event = task.events[i];
        if (event.stage == 1 || (event.stage == 2 && event.mate < 0 && event.fixed >= 0)) {
            const bool pending = event.stage == 2;
            execution[i] = add_variable(pending, pending ? std::max(task.now, event.fixed) : task.now);
            result.execution_variables.push_back(execution[i]);
            for (const int literal : event.invariant) {
                protect.at(literal).push_back(execution[i]);
                if (pending)
                    result.change[literal / 2] = std::max(result.change[literal / 2], event.fixed - task.gap);
            }
        } else if (event.stage == 0 && event.fixed >= 0) {
            fixed_instants.push_back(int(i));
        }
    }
    std::stable_sort(fixed_instants.begin(), fixed_instants.end(), [&](int a, int b) {
        return task.events[a].fixed < task.events[b].fixed;
    });
    std::vector<int> calendar_seen(task.events.size(), -1);
    std::vector<int> calendar_before(task.events.size(), -1);
    int previous = -1;
    for (const int i : fixed_instants) {
        calendar_seen[i] = add_variable(false, task.now);
        calendar_before[i] = previous;
        previous = calendar_seen[i];
    }

    result.rules.reserve(task.events.size());
    for (std::size_t i = 0; i < task.events.size(); ++i) {
        const auto& event = task.events[i];
        Rule rule;
        rule.starts = event.stage == 1;
        rule.ends = event.stage == 2;
        rule.minimum = event.lo;
        rule.maximum = event.hi;
        rule.earliest = std::max(event.earliest, event.fixed);
        rule.running = execution[i];
        if (rule.ends && event.mate >= 0) rule.running = execution.at(event.mate);
        for (const int literal : event.pre) rule.pre.emplace_back(literal / 2, literal % 2 == 0);
        rule.reads = variables(event.pre);
        rule.writes = variables(event.effects);
        rule.invariant = variables(event.invariant);
        if (rule.starts && event.mate >= 0) {
            const auto& end = task.events.at(event.mate);
            rule.end_reads = variables(end.pre);
            rule.end_writes = variables(end.effects);
        }
        for (const int literal : event.invariant) {
            // 시작 효과가 그 invariant를 직접 성립시키면 시작 전에는 요구하지 않는다.
            if (!rule.starts || std::find(event.effects.begin(), event.effects.end(), literal) == event.effects.end())
                rule.pre.emplace_back(literal / 2, literal % 2 == 0);
        }
        for (const int literal : event.effects) {
            set(rule.effects, literal / 2, literal % 2 == 0);
            for (int running : protect.at(literal ^ 1))
                if (!rule.ends || running != rule.running) rule.pre.emplace_back(running, false);
        }
        if (rule.running >= 0) {
            rule.pre.emplace_back(rule.running, rule.ends);
            rule.effects.emplace_back(rule.running, rule.starts);
        }
        if (calendar_seen[i] >= 0) {
            if (calendar_before[i] >= 0) rule.pre.emplace_back(calendar_before[i], true);
            rule.pre.emplace_back(calendar_seen[i], false);
            rule.effects.emplace_back(calendar_seen[i], true);
        }
        result.rules.push_back(std::move(rule));
    }
    return result;
}

// 각 항은 x[j] + offset이다. 마지막 항은 x[j] = 0인 상수 항이다.
// 한 식은 항의 max, 한 abstract state의 평가는 후보 식들의 min이다.
using Formula = std::vector<double>;
using Alternatives = std::vector<Formula>;

void include(Formula& into, const Formula& from, double offset = 0) {
    for (std::size_t i = 0; i < into.size(); ++i)
        into[i] = std::max(into[i], from[i] + offset);
}

bool dominates(const Formula& first, const Formula& second) {
    for (std::size_t i = 0; i < first.size(); ++i)
        if (first[i] > second[i]) return false;
    return true;
}

bool insert(Alternatives& formulas, Formula candidate) {
    for (const auto& f : formulas)
        if (dominates(f, candidate)) return false;
    formulas.erase(std::remove_if(formulas.begin(), formulas.end(), [&](const Formula& f) {
        return dominates(candidate, f);
    }), formulas.end());
    formulas.push_back(std::move(candidate));
    return true;
}

using Substitution = std::vector<Formula>;

Substitution propagate(const Rule& rule, const std::vector<int>& selected, double now, double gap) {
    const auto dimension = 2 * selected.size() + 1;
    Substitution time(dimension, Formula(dimension, -INF));
    for (std::size_t j = 0; j < dimension; ++j) time[j][j] = 0;
    const auto slot = [&](int variable, bool change) {
        const auto found = std::find(selected.begin(), selected.end(), variable);
        return found == selected.end() ? -1 : 2 * int(found - selected.begin()) + int(change);
    };
    Formula at(dimension, -INF);
    at.back() = std::max(now, rule.earliest);
    const auto constrain = [&](const auto& vars, bool change, double offset) {
        for (const int variable : vars) {
            const int index = slot(variable, change);
            if (index >= 0) at[index] = std::max(at[index], offset);
        }
    };
    constrain(rule.reads, false, gap);
    constrain(rule.writes, true, gap);
    constrain(rule.invariant, false, 0);
    if (rule.starts) {
        constrain(rule.end_reads, false, gap - rule.maximum);
        constrain(rule.end_writes, true, gap - rule.maximum);
    }
    if (rule.running >= 0) {
        const int index = slot(rule.running, false);
        if (index >= 0) at[index] = std::max(at[index], 0.0);
        else if (rule.ends) at.back() = std::max(at.back(), now + rule.minimum);
    }
    for (const int v : rule.reads) {
        const int index = slot(v, true);
        if (index >= 0) include(time[index], at);
    }
    for (const int v : rule.writes) {
        const int index = slot(v, false);
        if (index >= 0) time[index] = time[index + 1] = at;
    }
    if (rule.starts) {
        for (const int v : rule.invariant) {
            const int index = slot(v, true);
            if (index >= 0) include(time[index], at, rule.minimum - gap);
        }
    }
    for (const auto& effect : rule.effects) {
        const int index = slot(effect.first, false);
        // 보조 변수의 갱신 시각도 상태가 그 값을 사용하는 시점을 제한한다.
        if (index < 0 || effect.first == rule.running) continue;
        if (std::find(rule.writes.begin(), rule.writes.end(), effect.first) == rule.writes.end())
            time[index] = time[index + 1] = at;
    }
    const int running = slot(rule.running, false);
    if (running >= 0) {
        time[running] = at;
        if (rule.starts)
            for (double& weight : time[running]) weight += rule.minimum;
        time[running + 1] = time[running];
    }
    return time;
}

struct Edge { int from, to, label; };

struct GoalFormulas {
    std::vector<int> vars;
    // 각 단계는 이전 abstract state와 새 변수 값의 조합을 다음 state에 대응시킨다.
    std::vector<std::vector<int>> lookup;
    std::vector<Alternatives> formulas;
};

struct Factor : GoalFormulas {
    std::vector<bool> goals{true};
    std::vector<Edge> edges;
};

// 논문 §5.2의 작은 edge 설정. 계산량 상한에 도달하면 직전 abstraction을 사용한다.
constexpr std::size_t edge_limit = 500;
constexpr std::size_t formula_limit = 500;
constexpr std::size_t class_limit = 100;

bool compute_formulas(Factor& factor, const std::vector<Rule>& rules,
                      const Assignments& targets, double now, double gap) {
    const std::size_t dimension = factor.vars.size() * 2 + 1;
    factor.formulas.assign(factor.goals.size(), {});
    std::vector<std::vector<const Edge*>> incoming(factor.goals.size());
    std::map<int, Substitution> substitutions;
    for (const auto& edge : factor.edges) {
        if (edge.from == edge.to) continue;
        incoming[edge.to].push_back(&edge);
        if (!substitutions.count(edge.label))
            substitutions.emplace(edge.label, propagate(rules[edge.label], factor.vars, now, gap));
    }
    std::deque<int> queue;
    std::vector<bool> queued(factor.goals.size());
    Formula goal(dimension, -INF);
    goal.back() = now;
    for (std::size_t v = 0; v < factor.vars.size(); ++v)
        for (const auto& target : targets)
            if (target.first == factor.vars[v]) goal[2 * v] = 0;
    for (std::size_t i = 0; i < factor.goals.size(); ++i) {
        if (!factor.goals[i]) continue;
        factor.formulas[i].push_back(goal);
        queue.push_back(int(i));
        queued[i] = true;
    }
    std::size_t updates = 0;
    while (!queue.empty()) {
        const int to = queue.front();
        queue.pop_front();
        queued[to] = false;
        for (const Edge* edge : incoming[to]) {
            const auto& subst = substitutions.at(edge->label);
            auto& predecessor = factor.formulas[edge->from];
            for (const auto& successor : factor.formulas[to]) {
                Formula candidate(dimension, -INF);
                for (std::size_t j = 0; j < dimension; ++j)
                    if (successor[j] != -INF) include(candidate, subst[j], successor[j]);
                if (!insert(predecessor, std::move(candidate))) continue;
                if (++updates > formula_limit) return false;
                if (!queued[edge->from]) {
                    queue.push_back(edge->from);
                    queued[edge->from] = true;
                }
            }
        }
    }
    for (auto& formula : factor.formulas) std::sort(formula.begin(), formula.end());
    return true;
}

void shrink(Factor& factor) {
    std::map<std::pair<bool, Alternatives>, int> classes;
    std::vector<int> mapping(factor.goals.size());
    std::vector<bool> goals;
    for (std::size_t i = 0; i < factor.goals.size(); ++i) {
        const auto entry = classes.emplace(std::make_pair(bool(factor.goals[i]), factor.formulas[i]),
                                           int(classes.size()));
        mapping[i] = entry.first->second;
        if (entry.second) goals.push_back(factor.goals[i]);
    }
    if (goals.size() == factor.goals.size()) return;
    for (auto& i : factor.lookup.back()) i = mapping[i];
    for (auto& edge : factor.edges) {
        edge.from = mapping[edge.from];
        edge.to = mapping[edge.to];
    }
    std::sort(factor.edges.begin(), factor.edges.end(), [](const Edge& a, const Edge& b) {
        return std::tie(a.label, a.from, a.to) < std::tie(b.label, b.from, b.to);
    });
    factor.edges.erase(std::unique(factor.edges.begin(), factor.edges.end(), [](const Edge& a, const Edge& b) {
        return std::tie(a.label, a.from, a.to) == std::tie(b.label, b.from, b.to);
    }), factor.edges.end());
    factor.goals = std::move(goals);
}

bool refers_to(const Rule& rule, int v) {
    const auto has_assignment = [&](const Assignments& list) {
        return std::any_of(list.begin(), list.end(), [=](auto item) { return item.first == v; });
    };
    return has_assignment(rule.pre) || has_assignment(rule.effects);
}

// 기존 factor와 새 Boolean atomic factor를 label별로 동기화해 곱한다.
std::optional<Factor> merge(const Factor& previous, int variable,
                            const Assignments& targets, const std::vector<Rule>& rules,
                            double now, double gap) {
    Factor result;
    result.vars = previous.vars;
    result.vars.push_back(variable);
    result.lookup = previous.lookup;
    auto& lookup = result.lookup.emplace_back();
    result.goals.clear();
    for (bool old_goal : previous.goals) {
        for (const bool value : {false, true}) {
            lookup.push_back(int(lookup.size()));
            result.goals.push_back(old_goal && std::none_of(targets.begin(), targets.end(), [&](auto g) {
                return g.first == variable && g.second != value;
            }));
        }
    }

    std::vector<std::vector<Edge>> labelled(rules.size());
    for (const auto& edge : previous.edges) labelled[edge.label].push_back(edge);
    std::size_t non_loop_edges = 0;
    for (int label = 0; label < int(rules.size()); ++label) {
        const auto& rule = rules[label];
        const bool old_relevant = std::any_of(previous.vars.begin(), previous.vars.end(),
                                              [&](int v) { return refers_to(rule, v); });
        const bool new_relevant = refers_to(rule, variable);
        if (!old_relevant && !new_relevant) continue;
        for (const bool value : {false, true}) {
            if (std::any_of(rule.pre.begin(), rule.pre.end(), [&](auto pre) {
                return pre.first == variable && pre.second != value;
            })) continue;
            bool next = value;
            for (const auto& effect : rule.effects)
                if (effect.first == variable) next = effect.second;
            const auto append = [&](const Edge& edge) {
                Edge product{2 * edge.from + int(value), 2 * edge.to + int(next), label};
                non_loop_edges += product.from != product.to;
                result.edges.push_back(product);
            };
            if (old_relevant) {
                for (const auto& edge : labelled[label]) append(edge);
            } else {
                for (int state = 0; state < int(previous.goals.size()); ++state) append({state, state, label});
            }
            if (non_loop_edges > edge_limit) return std::nullopt;
        }
    }
    if (!compute_formulas(result, rules, targets, now, gap)) return std::nullopt;
    const auto before = result.goals.size();
    shrink(result);
    if (result.goals.size() != before &&
        !compute_formulas(result, rules, targets, now, gap)) return std::nullopt;
    if (result.goals.size() > class_limit) return std::nullopt;
    return result;
}

double evaluate(const GoalFormulas& factor, const Surrogate& model) {
    int state = 0;
    std::vector<double> time;
    for (std::size_t i = 0; i < factor.vars.size(); ++i) {
        const int v = factor.vars[i];
        state = factor.lookup[i][2 * state + int(model.initial[v])];
        time.push_back(model.use[v]);
        time.push_back(model.change[v]);
    }
    time.push_back(0);
    double best = INF;
    for (const auto& formula : factor.formulas[state]) {
        double term = -INF;
        for (std::size_t j = 0; j < time.size(); ++j)
            term = std::max(term, time[j] + formula[j]);
        best = std::min(best, term);
    }
    return best;
}

// Goal에서 시작해 achiever의 인과 전제 및 실행 변수를 하나씩 추가한다.
// 동일 비용의 순서는 grounded ID다. 참조 구현의 Fast Downward 변수 순서와 독립적이다.
std::vector<int> causal_order(Assignment target, const std::vector<Rule>& rules) {
    std::vector<int> order{target.first};
    std::set<Assignment> seen{target};
    std::set<int> included{target.first};
    std::vector<Assignment> frontier{target};
    for (std::size_t i = 0; i < frontier.size(); ++i) {
        const auto goal = frontier[i];
        for (const auto& rule : rules) {
            if (std::find(rule.effects.begin(), rule.effects.end(), goal) == rule.effects.end()) continue;
            for (const auto& condition : rule.pre) {
                if (seen.insert(condition).second) frontier.push_back(condition);
                if (included.insert(condition.first).second) order.push_back(condition.first);
            }
        }
    }
    return order;
}

struct CompiledScenario {
    std::vector<Rule> rules;
    double now, gap;
    std::map<std::pair<Assignment, Assignments>, std::vector<GoalFormulas>> formulas;
};

// 식은 fact의 현재 값과 분리해 보관한다. 동일한 surrogate를 만난 leaf는
// 식을 다시 만들지 않고 abstract state와 use/chg만 대입한다.
CompiledScenario& compiled_scenario(Surrogate& model, double now, double gap) {
    static thread_local std::deque<CompiledScenario> cache;
    for (auto entry = cache.begin(); entry != cache.end(); ++entry) {
        if (entry->now != now || entry->gap != gap || entry->rules != model.rules) continue;
        std::rotate(cache.begin(), entry, std::next(entry));
        return cache.front();
    }
    if (cache.size() == 4) cache.pop_back();
    cache.push_front({std::move(model.rules), now, gap, {}});
    return cache.front();
}

double earliest(Assignment goal, const Assignments& completion,
                const Surrogate& model, CompiledScenario& scenario) {
    const double now = scenario.now;
    if (model.initial[goal.first] == goal.second) return now;
    const auto [entry, inserted] = scenario.formulas.try_emplace({goal, completion});
    auto& formulas = entry->second;
    if (inserted) {
        Assignments targets = completion;
        targets.push_back(goal);
        Factor factor;
        for (const int variable : causal_order(goal, scenario.rules)) {
            auto next = merge(factor, variable, targets, scenario.rules, now, scenario.gap);
            if (!next) break;
            factor = std::move(*next);
            formulas.push_back(factor);
        }
    }
    double estimate = now;
    for (const auto& factor : formulas) {
        estimate = std::max(estimate, evaluate(factor, model));
        if (!std::isfinite(estimate)) break;
    }
    return estimate;
}

// §5.1의 전제조건 만료에서 goal deadline을 얻는 경우다. 모든 achiever에
// 상한이 있을 때만 적용하며, 다시 활성화되어 무기한 유지되는 fact는 제외한다.
double inferred_deadline(const TemporalInput& task, int literal) {
    const auto closes = [&](const std::vector<int>& conditions) {
        double latest = INF;
        for (const int condition : conditions) {
            const auto found = task.windows.find(condition);
            if (found == task.windows.end() || found->second.empty()) continue;
            latest = std::min(latest, found->second.back().second);
        }
        return latest;
    };
    double deadline = -INF;
    for (const auto& event : task.events) {
        if (std::find(event.effects.begin(), event.effects.end(), literal) == event.effects.end()) continue;
        double end = event.stage == 0 && event.fixed >= 0
            ? event.fixed : std::min(closes(event.pre), closes(event.invariant));
        if (event.stage == 2 && event.mate >= 0) {
            const auto& start = task.events.at(event.mate);
            end = std::min(end, closes(start.pre) + start.hi);
        }
        deadline = std::max(deadline, end);
    }
    return deadline == -INF ? INF : deadline;
}

double cost(const TemporalInput& task) {
    if (task.initial.empty() && task.final_goals.empty() && task.checkpoints.empty()) return 0;
    auto model = make_surrogate(task);
    auto& scenario = compiled_scenario(model, task.now, task.gap);
    double finish = std::max(task.now, task.mandatory_remaining);
    Assignments completion;
    for (const int literal : task.final_goals) completion.emplace_back(literal / 2, literal % 2 == 0);
    for (const int counter : model.execution_variables) completion.emplace_back(counter, false);
    std::map<std::pair<int, bool>, double> estimates;
    const auto reach = [&](int literal, bool final) {
        const auto [where, inserted] = estimates.emplace(std::make_pair(literal, final), task.now);
        if (inserted)
            where->second = earliest({literal / 2, literal % 2 == 0}, final ? completion : Assignments{},
                                     model, scenario);
        return where->second;
    };
    for (const auto& [literal, deadline] : task.checkpoints)
        if (reach(literal, false) > deadline) return INF;
    for (const int literal : task.final_goals) {
        if (model.initial[literal / 2] != (literal % 2 == 0)) {
            const double deadline = inferred_deadline(task, literal);
            if (std::isfinite(deadline) && reach(literal, false) > deadline) return INF;
        }
        finish = std::max(finish, reach(literal, true));
    }
    for (const int counter : model.execution_variables)
        if (model.initial[counter])
            finish = std::max(finish, earliest({counter, false}, completion, model, scenario));
    if (task.final_deadline >= 0 && finish > task.final_deadline) return INF;
    return finish - task.now;
}

double score(double makespan) {
    return 1.0 / (1.0 + makespan);
}

} // 익명 네임스페이스

PaperFormula method() {
    return {{"temporal_merge_and_shrink", &cost}, score};
}

} // namespace tp::heuristics::temporal_merge_and_shrink
