#include "dot.hpp"
#include <omp.h>

double dot_seq(const double* a, const double* b, std::size_t n) {
    double sum = 0;
    for (std::size_t i = 0; i < n; ++i) sum += a[i] * b[i];
    return sum;
}

double dot_omp(const double* a, const double* b, std::size_t n, int threads) {
    double sum = 0;
    #pragma omp parallel for reduction(+:sum) num_threads(threads)
    for (std::size_t i = 0; i < n; ++i) sum += a[i] * b[i];
    return sum;
}
