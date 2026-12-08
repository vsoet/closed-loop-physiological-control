#include "clpc/shield.hpp"
#include <cstdlib>
#include <iostream>
#include <limits>
#include <string>
using clpc::Reason;
static void require(bool x) { if (!x) { std::cerr << "invariant failed\n"; std::exit(1); } }
int main(int argc, char** argv) {
    if (argc != 2) return 2;
    std::string t = argv[1];
    clpc::Snapshot s{3, 2, .8, .2, 3, 1, 15, false, false, true, true};
    auto check = [&](Reason reason, double increment) {
        const auto out = clpc::shield(s);
        require(out.reason == reason && out.increment == increment);
    };
    if (t == "cgm_dropout_fallback") {
        s.sample_age = 15; check(Reason::accepted, .8);
        s.sample_age = std::nextafter(15.0, 16.0);
        s.solver_ok = false; check(Reason::stale, 0);
    } else if (t == "iob_hard_ceiling") {
        s.proposal = 5; check(Reason::accepted, 1);
        s.active = 3; check(Reason::no_room, 0);
        s.active = 4; check(Reason::no_room, 0);
        s.active = std::nextafter(3., 0.);
        require(s.active + clpc::shield(s).increment <= s.active_cap);
    } else if (t == "lgs_interlock") {
        s.low = true; s.sample_age = 35; s.solver_ok = false; check(Reason::low, 0);
        s.low = false; s.latch = true; s.delivery_known = false; check(Reason::low, 0);
    } else if (t == "solver_fallback_determinism") {
        s.solver_ok = false;
        for (int i = 0; i < 100; ++i) check(Reason::fallback, .2);
        s.increment_cap = .1; check(Reason::fallback, .1);
        s.solver_ok = true; s.proposal = std::numeric_limits<double>::infinity();
        check(Reason::fallback, .1);
    } else if (t == "delivery_fault") {
        s.delivery_known = false; check(Reason::delivery_unknown, 0);
        s.delivery_known = true; check(Reason::accepted, .8);
    } else if (t == "invalid_data") {
        s.sample_age = -1; check(Reason::invalid, 0);
        s.sample_age = 3; s.active = std::numeric_limits<double>::quiet_NaN();
        check(Reason::invalid, 0);
        s.active = 2; s.active_cap = -1; check(Reason::invalid, 0);
    } else return 2;
}
