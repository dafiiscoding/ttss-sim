#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p build
g++ -std=c++17 -O3 -fopenmp -Wall -Wextra src/a1_dotproduct/main.cpp src/a1_dotproduct/dot.cpp -o build/a1
g++ -std=c++17 -O3 -fopenmp -Wall -Wextra tests/test_a1.cpp src/a1_dotproduct/dot.cpp -o build/test_a1
g++ -std=c++17 -O3 -fopenmp -Wall -Wextra src/a2_dict/main.cpp -o build/a2
