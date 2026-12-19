#include "dot.hpp"
#include <omp.h>
#include <cstdlib>
#include <iomanip>
#include <iostream>
#include <limits>
#include <cstdint>
#include <random>
#include <string>
#include <vector>

int main(int argc, char** argv) {
    if (argc != 5) {
        std::cerr << "Usage: a1 <size> <threads> <seed> <seq|omp>\n";
        return 2;
    }
    try {
        const std::string size_arg = argv[1], thread_arg = argv[2], seed_arg = argv[3];
        std::size_t used = 0;
        const auto n = std::stoull(size_arg, &used);
        if (size_arg.empty() || size_arg[0] == '-' || used != size_arg.size()) throw std::invalid_argument("size");
        const int threads = std::stoi(thread_arg, &used);
        if (used != thread_arg.size()) throw std::invalid_argument("threads");
        const auto seed = std::stoull(seed_arg, &used);
        if (seed_arg.empty() || seed_arg[0] == '-' || used != seed_arg.size() ||
            seed > std::numeric_limits<std::uint32_t>::max()) throw std::invalid_argument("seed");
        const std::string variant = argv[4];
        if (threads < 1 || (variant != "seq" && variant != "omp")) throw std::invalid_argument("arguments");
        if (variant == "omp") {
            omp_set_dynamic(0);
            int actual = 0;
            #pragma omp parallel num_threads(threads)
            {
                #pragma omp single
                actual = omp_get_num_threads();
            }
            if (actual != threads) throw std::runtime_error("OpenMP could not provide requested threads");
        }
        const double start = omp_get_wtime();
        std::vector<double> a(n), b(n);
        std::mt19937 rng(seed);
        std::uniform_real_distribution<double> dist(-1.0, 1.0);
        for (std::size_t i = 0; i < n; ++i) { a[i] = dist(rng); b[i] = dist(rng); }
        const double compute_start = omp_get_wtime();
        const double result = variant == "seq" ? dot_seq(a.data(), b.data(), n) : dot_omp(a.data(), b.data(), n, threads);
        const double end = omp_get_wtime();
        std::cout << std::setprecision(17) << "variant,size,threads,seed,t_init,t_compute,t_total,result\n"
                  << variant << ',' << n << ',' << (variant == "seq" ? 1 : threads) << ',' << seed << ','
                  << compute_start - start << ',' << end - compute_start << ',' << end - start << ',' << result << '\n';
    } catch (const std::exception& e) {
        std::cerr << "Invalid input or allocation failure: " << e.what() << '\n';
        return 2;
    }
}
