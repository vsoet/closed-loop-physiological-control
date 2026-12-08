#include "clpc/shield.hpp"
#include <pybind11/pybind11.h>
namespace py = pybind11;
PYBIND11_MODULE(_clpc_sim, m) {
    m.doc() = "Virtual-test shield only; no therapy units or device access";
    m.def("evaluate_fixture", [](double age, double active, double proposal,
           double fallback, double cap, double increment_cap, double max_age,
           bool low, bool latch, bool delivery_known, bool solver_ok) {
        const auto o = clpc::shield({age, active, proposal, fallback, cap,
                                    increment_cap, max_age, low, latch, delivery_known, solver_ok});
        return py::make_tuple(o.increment, static_cast<int>(o.reason));
    }, py::arg("age"), py::arg("active"), py::arg("proposal"), py::arg("fallback"),
       py::arg("cap"), py::arg("increment_cap"), py::arg("max_age"), py::arg("low"),
       py::arg("latch"), py::arg("delivery_known"), py::arg("solver_ok"));
}
