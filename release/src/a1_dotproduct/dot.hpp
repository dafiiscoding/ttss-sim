#pragma once
#include <cstddef>

double dot_seq(const double* a, const double* b, std::size_t n);
double dot_omp(const double* a, const double* b, std::size_t n, int threads);
