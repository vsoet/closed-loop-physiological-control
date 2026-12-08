#pragma once
#include <algorithm>
#include <cmath>

namespace clpc {
// All amounts and ceilings refer to dimensionless virtual plant fixtures.
// This adapter has no device channel, patient parameters, or therapy units.
enum class Reason { accepted, invalid, low, delivery_unknown, stale, no_room, fallback };
struct Snapshot {
    double sample_age, active, proposal, fallback, active_cap, increment_cap, max_age;
    bool low, latch, delivery_known, solver_ok;
};
struct Outcome { double increment; Reason reason; };
inline bool nonnegative(double x) noexcept { return std::isfinite(x) && x >= 0; }
inline Outcome shield(const Snapshot& s) noexcept {
    if (!nonnegative(s.active_cap) || !nonnegative(s.increment_cap) ||
        !nonnegative(s.max_age)) return {0, Reason::invalid};
    if (s.low || s.latch) return {0, Reason::low};
    if (!s.delivery_known) return {0, Reason::delivery_unknown};
    if (!nonnegative(s.sample_age) || !nonnegative(s.active)) return {0, Reason::invalid};
    if (s.sample_age > s.max_age) return {0, Reason::stale};
    if (s.active >= s.active_cap) return {0, Reason::no_room};
    const bool use_proposal = s.solver_ok && nonnegative(s.proposal);
    const double u = use_proposal ? s.proposal : s.fallback;
    if (!nonnegative(u)) return {0, Reason::invalid};
    const double limit = std::min(s.increment_cap, s.active_cap - s.active);
    double take = std::min(u, limit);
    // Guard the rounded sum as well as the subtraction.
    if (s.active + take > s.active_cap) take = std::nextafter(take, 0.0);
    return {take, use_proposal ? Reason::accepted : Reason::fallback};
}
}
