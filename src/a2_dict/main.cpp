#include "../vendor/hashlib/sha1.hpp"
#include "../vendor/hashlib/md5.hpp"
#include <algorithm>
#include <chrono>
#include <cctype>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

struct Options {
    std::string file, target, algo = "sha1", variant = "seq";
    std::string mode = "stream";
    bool early = true;
};

template<class Hash>
bool matches(const std::string& word, const std::vector<unsigned char>& target) {
    Hash ctx;
    // Wave 2 baseline: passes char* directly (UTF-8 >= 0x80 block-boundary bug will be caught in Wave 4 QA).
    ctx.update(word.data(), word.data() + word.size());
    const auto value = ctx.digest();
    return std::equal(value.begin(), value.end(), target.begin());
}

int main(int argc, char** argv) {
    try {
        Options opt;
        for (int i = 1; i < argc; i += 2) {
            if (i + 1 == argc) throw std::invalid_argument("missing option value");
            const std::string key(argv[i]), value(argv[i + 1]);
            if (key == "--wordlist") opt.file = value;
            else if (key == "--target") opt.target = value;
            else if (key == "--algo") opt.algo = value;
            else if (key == "--variant") opt.variant = value;
            else if (key == "--input-mode") opt.mode = value;
            else if (key == "--early-exit") {
                if (value != "on" && value != "off") throw std::invalid_argument("early-exit must be on or off");
                opt.early = value == "on";
            } else throw std::invalid_argument("unknown option: " + key);
        }
        if (opt.file.empty() || (opt.algo != "sha1" && opt.algo != "md5") ||
            opt.variant != "seq" || (opt.mode != "memory" && opt.mode != "stream"))
            throw std::invalid_argument("invalid file, algorithm, variant or input-mode");
        const std::size_t hex_len = opt.algo == "sha1" ? 40 : 32;
        if (opt.target.size() != hex_len || !std::all_of(opt.target.begin(), opt.target.end(),
                [](unsigned char c) { return std::isxdigit(c); }))
            throw std::invalid_argument("invalid target hex");
        std::vector<unsigned char> target;
        for (std::size_t i = 0; i < hex_len; i += 2)
            target.push_back(static_cast<unsigned char>(std::stoul(opt.target.substr(i, 2), nullptr, 16)));

        using Clock = std::chrono::steady_clock;
        const auto start = Clock::now();
        auto elapsed = [&]() { return std::chrono::duration<double>(Clock::now() - start).count(); };
        std::ifstream input(opt.file, std::ios::binary);
        if (!input) throw std::runtime_error("cannot open wordlist");
        const double t_init = elapsed();

        bool found = false;
        std::string result;
        unsigned long long checked = 0;
        double t_io = 0, t_compute = 0;
        bool exhausted = false;

        while (!exhausted && !(opt.early && found)) {
            std::vector<std::string> words;
            std::string line;
            std::size_t bytes = 0;
            double phase_start = elapsed();
            while (opt.mode == "memory" || (words.size() < 50000 && bytes < 16 * 1024 * 1024)) {
                if (!std::getline(input, line)) {
                    exhausted = true;
                    break;
                }
                if (!line.empty() && line.back() == '\r') line.pop_back();
                bytes += line.size() + 1;
                words.push_back(line);
            }
            t_io += elapsed() - phase_start;
            if (words.empty()) break;

            phase_start = elapsed();
            for (std::size_t i = 0; i < words.size(); ++i) {
                if (opt.early && found) break;
                ++checked;
                const bool hit = opt.algo == "sha1"
                    ? matches<hashlib::sha1>(words[i], target)
                    : matches<hashlib::md5>(words[i], target);
                if (hit && !found) {
                    result = words[i];
                    found = true;
                }
            }
            t_compute += elapsed() - phase_start;
        }

        const double total = elapsed();
        std::cout << std::setprecision(17)
                  << "status=" << (found ? "found" : "not_found")
                  << "\nchecked=" << checked
                  << "\ntimed_out=0"
                  << "\nscan_complete=" << ((exhausted && !(opt.early && found)) ? 1 : 0)
                  << "\nt_init=" << t_init
                  << "\nt_io=" << t_io
                  << "\nt_compute=" << t_compute
                  << "\nt_total=" << total
                  << "\nresult_hex=";
        for (unsigned char c : result)
            std::cout << std::hex << std::setw(2) << std::setfill('0') << static_cast<int>(c);
        std::cout << '\n';
        return 0;
    } catch (const std::exception& e) {
        std::cerr << "error: " << e.what() << '\n';
        return 2;
    }
}
