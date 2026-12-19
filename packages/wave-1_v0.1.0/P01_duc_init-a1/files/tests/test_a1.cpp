#include "../src/a1_dotproduct/dot.hpp"
#include <cmath>
#include <iostream>
#include <vector>

static bool close_enough(double got, double expected, double atol = 1e-9, double rtol = 1e-12) {
    return std::fabs(got - expected) <= atol + rtol * std::fabs(expected);
}

int main() {
    const std::vector<double> empty_a, empty_b;
    if (!close_enough(dot_seq(empty_a.data(), empty_b.data(), 0), 0.0)) return 1;
    if (!close_enough(dot_omp(empty_a.data(), empty_b.data(), 0, 2), 0.0)) return 1;

    const std::vector<double> a1 = {1.0, 2.0, 3.0, 4.0};
    const std::vector<double> b1 = {5.0, 6.0, 7.0, 8.0};
    const double exp1 = 70.0;
    if (!close_enough(dot_seq(a1.data(), b1.data(), a1.size()), exp1)) return 2;
    for (int t : {1, 2, 4}) {
        if (!close_enough(dot_omp(a1.data(), b1.data(), a1.size(), t), exp1)) return 3;
    }

    // Near-zero cancellation test
    std::vector<double> a2(2000), b2(2000, 1.0);
    for (std::size_t i = 0; i < a2.size(); ++i) a2[i] = (i % 2 == 0) ? 1000.0 : -1000.0;
    if (!close_enough(dot_seq(a2.data(), b2.data(), a2.size()), 0.0)) return 4;
    for (int t : {1, 2, 4}) {
        if (!close_enough(dot_omp(a2.data(), b2.data(), a2.size(), t), 0.0)) return 5;
    }

    std::cout << "test_a1: PASS\n";
    return 0;
}
