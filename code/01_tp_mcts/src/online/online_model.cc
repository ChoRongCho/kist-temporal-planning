#include "online.h"
#include <algorithm>
#include <cmath>
#include <limits>
#include <set>
#include <sstream>
#include <stdexcept>

namespace tp::online {
namespace {
Expr expression(std::istream& in) {
    Expr e; in >> e.op;
    if (e.op == 'C') in >> e.value;
    else if (e.op == 'V') in >> e.id;
    else if (e.op == '+' || e.op == '-') {
        e.left = std::make_shared<Expr>(expression(in));
        e.right = std::make_shared<Expr>(expression(in));
    } else throw std::runtime_error("Invalid online numeric expression");
    if (!in || !std::isfinite(e.value)) throw std::runtime_error("Malformed online expression");
    return e;
}
int count(std::istream& in) {
    int n; in >> n;
    if (!in || n < 0 || n > 1000000) throw std::runtime_error("Invalid online list size");
    return n;
}
std::vector<Condition> conditions(std::istream& in) {
    std::vector<Condition> out(count(in));
    for (auto& c : out) {
        in >> c.type;
        if (c.type == 'B') in >> c.id >> c.value;
        else if (c.type == 'N') { in >> c.comparison; c.left = expression(in); c.right = expression(in); }
        else throw std::runtime_error("Invalid online condition");
    }
    return out;
}
std::vector<Effect> effects(std::istream& in) {
    std::vector<Effect> out(count(in));
    for (auto& e : out) {
        in >> e.type >> e.id >> e.value;
        if (e.type == 'N') e.amount = expression(in);
        else if (e.type != 'B') throw std::runtime_error("Invalid online effect");
    }
    return out;
}
void read_expr(const Expr& e, int offset, std::set<int>& out) {
    if (e.op == 'V') out.insert(offset + e.id);
    if (e.left) { read_expr(*e.left, offset, out); read_expr(*e.right, offset, out); }
}
void read_conditions(const std::vector<Condition>& cs, int offset, std::set<int>& out) {
    for (const auto& c : cs) {
        if (c.type == 'B') out.insert(c.id);
        else { read_expr(c.left, offset, out); read_expr(c.right, offset, out); }
    }
}
bool intersects(const std::set<int>& a, const std::set<int>& b) {
    for (int x : a) if (b.count(x)) return true;
    return false;
}
} // namespace

double Expr::eval(const std::vector<double>& values) const {
    if (op == 'C') return value;
    if (op == 'V') return values.at(id);
    double a = left->eval(values), b = right->eval(values);
    return op == '+' ? a + b : a - b;
}

Model::Model(std::istream& in) {
    std::string version; in >> version;
    if (version != "TPONLINE1") throw std::runtime_error("Unsupported online model version");
    int nf = count(in), nn = count(in), na = count(in), nc = count(in);
    double end; in >> end;
    if (nf <= 0 || na <= 0 || !std::isfinite(end) || end <= 0)
        throw std::runtime_error("Invalid online model header");
    horizon = std::llround(end * SECOND);
    initial.facts.resize(nf); initial.numbers.resize(nn);
    for (auto& f : initial.facts) { int value; in >> value; if (value != 0 && value != 1) throw std::runtime_error("Invalid initial bit"); f = value; }
    for (auto& n : initial.numbers) { in >> n; if (!std::isfinite(n)) throw std::runtime_error("Invalid initial number"); }
    goals = conditions(in); actions.resize(na);
    for (auto& a : actions) {
        in >> a.robot >> a.envelope >> a.repeat >> a.cooldown;
        a.duration = expression(in);
        a.start = conditions(in); a.invariant = conditions(in); a.end = conditions(in);
        a.begin_effects = effects(in); a.end_effects = effects(in);
    }
    for (int i = 0; i < nc; ++i) {
        double t; in >> t;
        if (!std::isfinite(t) || t <= 0 || t > end) throw std::runtime_error("Invalid calendar timestamp");
        calendar.push_back({std::llround(t * SECOND), effects(in)});
    }
    if (!in) throw std::runtime_error("Truncated online model");
    std::string extra; in >> extra;
    if (extra == "TOMATO1" || extra == "TOMATO2") {
        bool multiple = extra == "TOMATO2";
        int nl = count(in), ng = count(in), nb = count(in), ns = count(in);
        in >> tomato.packing >> tomato.depot;
        int nboxes = multiple ? count(in) : 1;
        auto ints = [&](int size) { std::vector<int> row(size); for (int& x : row) in >> x; return row; };
        tomato.at = ints(nl); tomato.distance.resize(nl*nl);
        for (double& x : tomato.distance) in >> x;
        for (int i=0; i<ng; ++i) tomato.good.push_back(ints(5));
        for (int i=0; i<nb; ++i) tomato.bad.push_back(ints(4));
        for (int i=0; i<ns; ++i) tomato.stems.push_back(ints(5));
        tomato.basket = ints(4); tomato.basket_at = ints(nl);
        for (int i=0; i<nboxes; ++i) tomato.boxes.push_back(ints(3));
        tomato.hive = ints(5);
    } else if (extra == "BUTLER1") {
        int nt = count(in);
        for (int i = 0; i < nt; ++i) {
            AgendaTask task;
            in >> task.window;
            int ng = count(in);
            for (int j = 0; j < ng; ++j) { int id; in >> id; task.goals.push_back(id); }
            int nb = count(in);
            for (int j = 0; j < nb; ++j) { int id; in >> id; task.bypass.push_back(id); }
            agenda.push_back(std::move(task));
        }
    } else if (extra != "NONE") throw std::runtime_error("Missing online heuristic metadata");
    if (!in) throw std::runtime_error("Truncated online heuristic metadata");
    if (in >> extra) throw std::runtime_error("Trailing online model data");
    std::stable_sort(calendar.begin(), calendar.end(), [](const auto& a, const auto& b) { return a.time < b.time; });
}

bool Model::holds(const std::vector<Condition>& cs, const State& s) const {
    for (const auto& c : cs) {
        if (c.type == 'B') { if (bool(s.facts.at(c.id)) != bool(c.value)) return false; }
        else {
            double a = c.left.eval(s.numbers), b = c.right.eval(s.numbers);
            bool yes = c.comparison == "=" ? std::abs(a-b) < 1e-8 :
                c.comparison == "<" ? a < b-1e-8 : c.comparison == ">" ? a > b+1e-8 :
                c.comparison == "<=" ? a <= b+1e-8 : c.comparison == ">=" ? a >= b-1e-8 : false;
            if (!yes) return false;
        }
    }
    return true;
}

bool Model::terminal(const State& s) const {
    return s.now < horizon && s.active.empty() && s.scheduled.empty() && holds(goals, s);
}

std::string Model::key(const State& s) const {
    // In this fully observed deterministic subset, returning to an identical
    // physical state with the same calendar phase and fixed pending ends only
    // consumes slack. Waiting, not a motion cycle, can advance the clock.
    std::string result(s.facts.begin(), s.facts.end());
    if (!s.numbers.empty()) result.append(reinterpret_cast<const char*>(s.numbers.data()), s.numbers.size()*sizeof(double));
    std::ostringstream queue;
    queue << ':' << s.calendar;
    std::vector<std::pair<int, Tick>> active, scheduled;
    for (const auto& a : s.active) active.push_back({a.id, a.end});
    for (const auto& a : s.scheduled) scheduled.push_back({a.id, a.time});
    std::sort(active.begin(), active.end()); std::sort(scheduled.begin(), scheduled.end());
    for (const auto& a : active) queue << ':' << a.first << ',' << a.second;
    queue << ';';
    for (const auto& a : scheduled) queue << ':' << a.first << ',' << a.second;
    return result + queue.str();
}

Tick Model::next_event(const State& s) const {
    Tick result = std::numeric_limits<Tick>::max();
    if (s.calendar < calendar.size()) result = calendar[s.calendar].time;
    for (const auto& a : s.active) result = std::min(result, a.end);
    for (const auto& a : s.scheduled) result = std::min(result, a.time);
    return result;
}

void Model::happening(State& s, const std::vector<int>& starts,
                      const std::vector<int>& ends, size_t calendar_end,
                      std::vector<Started>* trace) const {
    for (const auto& active : s.active)
        if (!holds(actions[active.id].invariant, s)) throw std::runtime_error("Active invariant violated before happening");
    std::vector<Tick> durations;
    for (int id : starts) {
        double seconds = actions[id].duration.eval(s.numbers);
        if (!std::isfinite(seconds) || seconds <= 0) throw std::runtime_error("Invalid fixed duration");
        Tick duration = std::llround(seconds * SECOND);
        if (duration <= 0 || s.now + duration > horizon) throw std::runtime_error("Action duration exceeds shift");
        durations.push_back(duration);
    }
    struct Update { std::set<int> reads, writes; const std::vector<Effect>* effects; };
    std::vector<Update> updates;
    auto add = [&](const std::vector<Condition>& conditions, const std::vector<Effect>& effects) {
        if (!holds(conditions, s)) throw std::runtime_error("Online action endpoint condition failed");
        Update u; u.effects = &effects;
        read_conditions(conditions, int(s.facts.size()), u.reads);
        for (const auto& e : effects) {
            u.writes.insert(e.type == 'B' ? e.id : int(s.facts.size()) + e.id);
            if (e.type == 'N') read_expr(e.amount, int(s.facts.size()), u.reads);
        }
        updates.push_back(std::move(u));
    };
    for (int id : starts) {
        if (std::any_of(s.active.begin(), s.active.end(), [id](const auto& a) { return a.id == id; }))
            throw std::runtime_error("Repeated active action");
        add(actions[id].start, actions[id].begin_effects);
    }
    for (int id : ends) add(actions[id].end, actions[id].end_effects);
    static const std::vector<Condition> empty;
    for (size_t i = s.calendar; i < calendar_end; ++i) add(empty, calendar[i].effects);
    for (size_t i = 0; i < updates.size(); ++i) for (size_t j = 0; j < i; ++j)
        if (intersects(updates[i].reads, updates[j].writes) || intersects(updates[j].reads, updates[i].writes)
            || intersects(updates[i].writes, updates[j].writes))
            throw std::runtime_error("Online simultaneous read/write conflict");
    std::vector<std::pair<int, double>> deltas;
    for (const auto& u : updates) for (const auto& e : *u.effects) {
        if (e.type == 'N') deltas.push_back({e.id, e.value * e.amount.eval(s.numbers)});
    }
    for (const auto& u : updates) for (const auto& e : *u.effects)
        if (e.type == 'B') s.facts.at(e.id) = e.value;
    for (const auto& delta : deltas) s.numbers.at(delta.first) += delta.second;
    // Starts fix their duration once. Numeric changes later cannot retime them.
    for (size_t i = 0; i < starts.size(); ++i) {
        int id = starts[i]; Tick duration = durations[i];
        s.active.push_back({id, s.now, s.now + duration});
        if (trace) trace->push_back({id, s.now, s.now + duration});
    }
    for (int id : ends) {
        s.active.erase(std::remove_if(s.active.begin(), s.active.end(), [id](const auto& a) { return a.id == id; }), s.active.end());
        const auto& a = actions[id];
        int guard = a.repeat >= 0 ? a.repeat : a.envelope;
        if (a.cooldown >= 0 && std::any_of(s.active.begin(), s.active.end(), [&](const auto& active) { return active.id == guard; }))
            s.scheduled.push_back({a.cooldown, s.now + EPS});
    }
    s.calendar = calendar_end;
    int robots = 0;
    for (const auto& a : s.active) {
        robots += actions[a.id].robot;
        if (!holds(actions[a.id].invariant, s)) throw std::runtime_error("Active invariant violated after happening");
    }
    if (robots > 1) throw std::runtime_error("Overlapping robot actions");
}

void Model::advance(State& s, Tick target, std::vector<Started>* trace) const {
    if (target < s.now || target >= horizon) throw std::runtime_error("Execution clock outside shift");
    while (next_event(s) <= target) {
        Tick now = next_event(s); if (now < s.now) throw std::runtime_error("Stale event queue");
        s.now = now;
        std::vector<int> starts, ends;
        for (const auto& a : s.active) if (a.end == now) ends.push_back(a.id);
        for (const auto& a : s.scheduled) if (a.time == now) starts.push_back(a.id);
        s.scheduled.erase(std::remove_if(s.scheduled.begin(), s.scheduled.end(), [now](const auto& a) { return a.time == now; }), s.scheduled.end());
        size_t cal = s.calendar;
        while (cal < calendar.size() && calendar[cal].time == now) ++cal;
        happening(s, starts, ends, cal, trace);
    }
    s.now = target;
}

State Model::step(const State& source, int id, std::vector<Started>* trace) const {
    State s = source;
    if (id == -1) {
        Tick next = next_event(s);
        if (next <= s.now || next >= horizon) throw std::runtime_error("No safe future wait event");
        advance(s, next, trace);
        return s;
    }
    if (id < 0 || id >= int(actions.size()) || !actions[id].robot)
        throw std::runtime_error("Not a robot action");
    for (const auto& active : s.active) if (actions[active.id].robot) throw std::runtime_error("Robot already occupied");
    advance(s, s.now + EPS, trace);
    const auto& a = actions[id];
    if (a.envelope >= 0) {
        int envelope = a.envelope;
        if (!holds(actions[envelope].start, s)) envelope = a.repeat;
        if (envelope < 0 || !holds(actions[envelope].start, s)) throw std::runtime_error("No applicable watering envelope");
        happening(s, {envelope}, {}, s.calendar, trace);
        advance(s, s.now + EPS, trace);
    }
    happening(s, {id}, {}, s.calendar, trace);
    Tick end = std::find_if(s.active.begin(), s.active.end(), [id](const auto& a) { return a.id == id; })->end;
    advance(s, end, trace);
    // Consume the existing <=10ms envelope boundary slack without asking the
    // robot to deliberate between a setup and its mandatory automatic process.
    Tick boundary = s.now + 10000;
    while (next_event(s) < horizon && next_event(s) <= boundary) advance(s, next_event(s), trace);
    // Every registered envelope now has all required automatic steps queued.
    // Check those immutable future processes without committing the lookahead:
    // e.g. mopping may not span a known cooking completion that re-dirties it.
    State probe = s;
    while (!probe.active.empty() || !probe.scheduled.empty()) {
        Tick next = next_event(probe);
        if (next >= horizon) throw std::runtime_error("Automatic process exceeds shift");
        advance(probe, next);
    }
    return s;
}

double Model::heuristic(const State& s) const {
    if (tomato.packing >= 0) return tomato_cost(s);
    size_t focus = 0;
    if (!agenda.empty()) {
        for (; focus < agenda.size(); ++focus) {
            const auto& task = agenda[focus];
            bool done = std::all_of(task.goals.begin(), task.goals.end(), [&](int f) { return s.facts.at(f); });
            done |= std::any_of(task.bypass.begin(), task.bypass.end(), [&](int f) { return s.facts.at(f); });
            if (!done) break;
        }
        // A closed meal window with no future reopening is an irreversible
        // missed deadline. Calendar knowledge is part of this FO input.
        for (const auto& task : agenda) if (task.window >= 0 && !s.facts.at(task.goals[0]) && !s.facts.at(task.window)) {
            bool opens = false;
            for (size_t i=s.calendar; i<calendar.size(); ++i)
                for (const auto& e : calendar[i].effects)
                    if (e.type == 'B' && e.id == task.window && e.value) opens = true;
            if (!opens) return 1000000;
        }
    }
    constexpr int INF = 10000;
    const int nf = int(s.facts.size());
    std::vector<int> cost(2 * nf, INF), began(actions.size(), INF);
    for (int f = 0; f < nf; ++f) cost[2*f + int(s.facts[f])] = 0;
    for (size_t i = s.calendar; i < calendar.size(); ++i)
        for (const auto& e : calendar[i].effects) if (e.type == 'B') cost[2*e.id + e.value] = 0;
    for (const auto& a : s.active) began[a.id] = 0;
    auto pre = [&](const std::vector<Condition>& conditions) {
        int result = 0;
        for (const auto& c : conditions) if (c.type == 'B')
            result = std::min(INF, result + cost[2*c.id + c.value]);
        return result;
    };
    for (size_t layer = 0; layer < 2 * actions.size() + 2; ++layer) {
        bool changed = false;
        auto apply = [&](const std::vector<Effect>& effects, int c) {
            if (c >= INF) return;
            for (const auto& e : effects) if (e.type == 'B' && cost[2*e.id+e.value] > c) {
                cost[2*e.id+e.value] = c; changed = true;
            }
        };
        for (size_t id = 0; id < actions.size(); ++id) {
            const auto& a = actions[id];
            int start = pre(a.start) + 1;
            if (start < began[id]) { began[id] = start; changed = true; }
            apply(a.begin_effects, began[id]);
            apply(a.end_effects, std::max({began[id], pre(a.invariant), pre(a.end)}) + 1);
        }
        if (!changed) break;
    }
    double result = 0;
    if (!agenda.empty() && focus < agenda.size()) {
        for (int f : agenda[focus].goals) result += cost[2*f+1];
        return 1000 * (agenda.size() - focus) + std::min(900., result);
    } else {
        for (const auto& goal : goals) {
            if (goal.type == 'B') result += cost[2*goal.id+goal.value];
            else if (!holds({goal}, s)) result += 2;
        }
    }
    return result;
}

double Model::tomato_cost(const State& s) const {
    const auto& t = tomato;
    auto fact = [&](int id) { return bool(s.facts.at(id)); };
    auto num = [&](int id) { return s.numbers.at(id); };
    int here = -1, basket_location = -1, on_vine = 0, inside = 0;
    for (size_t i=0; i<t.at.size(); ++i) {
        if (fact(t.at[i])) here = int(i);
        if (fact(t.basket_at[i])) basket_location = int(i);
    }
    if (here < 0) return 1000000;
    double work = 0;
    std::vector<int> harvest, water;
    bool occupied = fact(t.basket[1]);
    for (const auto& x : t.good) {
        if (fact(x[3])) continue;
        if (fact(x[0])) { work += 55; ++on_vine; harvest.push_back(x[4]); }
        else if (fact(x[1])) { work += 40; occupied = true; }
        else if (fact(x[2])) { work += 30; ++inside; }
        else return 1000000;
    }
    for (const auto& x : t.bad) {
        if (fact(x[2])) continue;
        if (fact(x[0])) { work += 23; ++on_vine; harvest.push_back(x[3]); }
        else if (fact(x[1])) { work += 8; occupied = true; }
        else return 1000000;
    }
    for (const auto& x : t.stems) {
        double remaining = num(x[1]) - num(x[0]);
        if (remaining > 1e-8) {
            work += 10 * remaining / num(x[2]); water.push_back(x[4]);
        }
    }
    bool loaded = fact(t.basket[0]), held = fact(t.basket[1]);
    if (loaded) work += 60; // unload + put down are still required at packing
    else if (held) work += here == t.packing && !on_vine ? 30 : 150;
    else if (on_vine || basket_location != t.packing) work += 120;
    bool sent = true;
    for (const auto& box : t.boxes) if (!fact(box[2])) { sent = false; work += 15; }
    bool serviced = fact(t.hive[2]);
    double now = double(s.now)/SECOND;
    auto travel = [&](int target) { return t.distance.at(here*t.at.size()+target); };
    if (!serviced) {
        if (fact(t.hive[0])) {
            if (!fact(t.hive[3]) || now + travel(t.depot) + 20 >= 600) return 1000000;
            work += 40;
        } else {
            if (now + travel(t.depot) + 20 >= 13200) return 1000000;
            work += 20;
        }
    }
    std::vector<int> targets;
    if (occupied) targets.push_back(here);
    else if (!serviced && (fact(t.hive[0]) || fact(t.hive[4]))) targets.push_back(t.depot);
    else if (!loaded && basket_location == t.packing && inside) targets.push_back(t.packing);
    else if (loaded && on_vine && num(t.basket[2]) < num(t.basket[3])) targets = harvest;
    else if (loaded) targets.push_back(t.packing);
    else if (on_vine || basket_location != t.packing) targets.push_back(basket_location);
    else if (!water.empty()) targets = water;
    else if (!sent) targets.push_back(t.packing);
    else targets.push_back(t.depot);
    double distance = 1e9;
    for (int target : targets) if (target >= 0) distance = std::min(distance, travel(target));
    // A packing task will ultimately require the return to the hive/depot.
    if (on_vine || inside || !sent) work += t.distance[t.packing*t.at.size()+t.depot];
    double estimate = work + distance;
    if (now + estimate >= double(horizon)/SECOND) return 1000000;
    return estimate / 10;
}
} // namespace tp::online
