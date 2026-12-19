#include "../vendor/hashlib/sha1.hpp"
#include "../vendor/hashlib/md5.hpp"
#include <omp.h>
#include <algorithm>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cctype>
#include <cstdint>
#include <fstream>
#include <filesystem>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

struct Options {
    std::string file, target, algo = "sha1", variant = "omp", sched = "static";
    std::string mode = "stream", trace;
    int threads = 1, chunk = 1;
    bool early = true;
    double timeout = 0;
};

int parse_integer(const std::string& value) {
    std::size_t used = 0;
    int parsed = std::stoi(value, &used);
    if (used != value.size()) throw std::invalid_argument("invalid integer: " + value);
    return parsed;
}

double parse_timeout(const std::string& value) {
    std::size_t used = 0;
    double parsed = std::stod(value, &used);
    if (used != value.size() || !std::isfinite(parsed) || parsed < 0)
        throw std::invalid_argument("invalid timeout: " + value);
    return parsed;
}

constexpr std::size_t kMaxLine = 1024 * 1024;

// Like std::getline, but never buffers more than kMaxLine + 2 bytes of one line (content plus a possible CR) before rejecting it.
bool read_line(std::istream& in, std::string& line, std::vector<char>& buffer) {
    in.getline(buffer.data(), static_cast<std::streamsize>(buffer.size()));
    const auto got = static_cast<std::size_t>(in.gcount());
    if (in.bad()) throw std::runtime_error("wordlist read error");
    if (in.fail()) {
        if (got == 0) return false;
        throw std::runtime_error("wordlist line exceeds 1 MiB");
    }
    const std::size_t length = in.eof() ? got : got - 1;  // got counts the newline unless the file ended
    if (length > kMaxLine + 1) throw std::runtime_error("wordlist line exceeds 1 MiB");
    line.assign(buffer.data(), length);
    return true;
}

template<class Hash>
bool matches(const std::string& word, const std::vector<unsigned char>& target) {
    Hash ctx;
    // unsigned: hashlib sign-extends `char` bytes >= 0x80 when it reads full 64-byte blocks directly.
    const auto* bytes = reinterpret_cast<const unsigned char*>(word.data());
    ctx.update(bytes, bytes + word.size());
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
            else if (key == "--sched") opt.sched = value;
            else if (key == "--input-mode") opt.mode = value;
            else if (key == "--trace") opt.trace = value;
            else if (key == "--timeout") opt.timeout = parse_timeout(value);
            else if (key == "--threads") opt.threads = parse_integer(value);
            else if (key == "--chunk") opt.chunk = parse_integer(value);
            else if (key == "--early-exit") {
                if (value != "on" && value != "off") throw std::invalid_argument("early-exit must be on or off");
                opt.early = value == "on";
            } else throw std::invalid_argument("unknown option: " + key);
        }
        if (opt.file.empty() || (opt.algo != "sha1" && opt.algo != "md5") ||
            (opt.variant != "seq" && opt.variant != "omp") || (opt.mode != "memory" && opt.mode != "stream") ||
            opt.threads < 1 || opt.chunk < 1 || !(opt.timeout >= 0))
            throw std::invalid_argument("invalid file, algorithm, variant, thread count or chunk");
        const std::size_t hex_len = opt.algo == "sha1" ? 40 : 32;
        if (opt.target.size() != hex_len || !std::all_of(opt.target.begin(), opt.target.end(),
                [](unsigned char c) { return std::isxdigit(c); })) throw std::invalid_argument("invalid target hex");
        // Refuse before scanning, not after: an existing trace must not cost a full run to report.
        if (!opt.trace.empty() && std::filesystem::exists(opt.trace)) throw std::runtime_error("trace output already exists");
        std::vector<unsigned char> target;
        for (std::size_t i = 0; i < hex_len; i += 2)
            target.push_back(static_cast<unsigned char>(std::stoul(opt.target.substr(i, 2), nullptr, 16)));
        omp_sched_t policy;
        if (opt.sched == "static") policy = omp_sched_static;
        else if (opt.sched == "dynamic") policy = omp_sched_dynamic;
        else if (opt.sched == "guided") policy = omp_sched_guided;
        else throw std::invalid_argument("invalid scheduler");
        if (opt.variant == "omp") {
            omp_set_dynamic(0);
            int actual = 0;
            #pragma omp parallel num_threads(opt.threads)
            {
                #pragma omp single
                actual = omp_get_num_threads();
            }
            if (actual != opt.threads) throw std::runtime_error("OpenMP could not provide requested threads");
        }
        using Clock = std::chrono::steady_clock;
        const auto start = Clock::now();
        auto elapsed = [&]() { return std::chrono::duration<double>(Clock::now() - start).count(); };
        auto expired = [&]() { return opt.timeout > 0 && elapsed() >= opt.timeout; };
        std::ifstream input(opt.file, std::ios::binary);
        if (!input) throw std::runtime_error("cannot open wordlist");
        const double t_init = elapsed();
        std::atomic<bool> found{false};
        std::atomic<bool> timed_out{false};
        std::string result;
        unsigned long long checked = 0;
        double t_io = 0, t_compute = 0;
        bool exhausted = false;
        // alignas(64): one Trace per thread lives in a contiguous vector; padding each to a full
        // cache line stops two threads' records sharing a line (false sharing) under --trace.
        struct alignas(64) Trace { std::size_t batch; int thread; double begin, end; unsigned long long count; std::size_t first, last; };
        std::vector<Trace> traces;
        std::size_t batch_id = 0;
        std::size_t lines_read = 0;
        std::vector<char> line_buffer(kMaxLine + 3);
        omp_set_schedule(policy, opt.chunk);
        const int nthreads = opt.variant == "seq" ? 1 : opt.threads;
        while (!exhausted && !timed_out && !(opt.early && found)) {
            std::vector<std::string> words;
            std::string line;
            std::size_t bytes = 0;
            double phase_start = elapsed();
            while (opt.mode == "memory" || (words.size() < 50000 && bytes < 16 * 1024 * 1024)) {
                if (expired()) { timed_out = true; break; }
                if (!read_line(input, line, line_buffer)) {
                    exhausted = true;
                    break;
                }
                if (!line.empty() && line.back() == '\r' && !input.eof()) line.pop_back();
                if (line.size() > kMaxLine) throw std::runtime_error("wordlist line exceeds 1 MiB");
                bytes += line.size() + 1;
                words.push_back(line);
            }
            t_io += elapsed() - phase_start;
            if (words.empty() || timed_out) break;
            std::vector<Trace> local(static_cast<std::size_t>(nthreads));
            const std::size_t base_index = lines_read;
            lines_read += words.size();
            for (int t = 0; t < nthreads; ++t) local[t] = {batch_id, t, -1, -1, 0, 0, 0};
            unsigned long long batch_checked = 0;
            phase_start = elapsed();
            auto process = [&](std::size_t i, unsigned long long& count) {
                if (timed_out.load(std::memory_order_relaxed) || (opt.early && found.load(std::memory_order_relaxed))) return;
                if (expired()) { timed_out.store(true, std::memory_order_relaxed); return; }
                Trace* trace = opt.trace.empty() ? nullptr : &local[omp_get_thread_num()];
                if (trace && trace->count == 0) { trace->begin = elapsed(); trace->first = base_index + i; trace->last = base_index + i; }
                ++count;
                const bool hit = opt.algo == "sha1" ? matches<hashlib::sha1>(words[i], target) : matches<hashlib::md5>(words[i], target);
                if (trace) { ++trace->count; trace->end = elapsed(); trace->first = std::min(trace->first, base_index + i); trace->last = std::max(trace->last, base_index + i); }
                if (expired()) { timed_out.store(true, std::memory_order_relaxed); return; }
                if (hit) {
                    #pragma omp critical(a2_result)
                    { if (!found.load(std::memory_order_relaxed)) { result = words[i]; found.store(true, std::memory_order_relaxed); } }
                }
            };
            if (opt.variant == "seq") {
                for (std::size_t i = 0; i < words.size(); ++i) {
                    if (timed_out || (opt.early && found)) break;
                    process(i, batch_checked);
                }
            } else {
                #pragma omp parallel for schedule(runtime) num_threads(nthreads) reduction(+:batch_checked)
                for (std::size_t i = 0; i < words.size(); ++i) process(i, batch_checked);
            }
            t_compute += elapsed() - phase_start;
            checked += batch_checked;
            if (!opt.trace.empty()) for (const auto& row : local) if (row.count) traces.push_back(row);
            ++batch_id;
        }
        const double total = elapsed();
        if (!opt.trace.empty()) {
            std::ofstream trace_file(opt.trace);
            if (!trace_file) throw std::runtime_error("cannot open trace output");
            trace_file << "batch,thread,first_hash_start,last_hash_end,checked,min_index,max_index\n" << std::setprecision(17);
            for (const auto& row : traces) trace_file << row.batch << ',' << row.thread << ',' << row.begin << ',' << row.end << ',' << row.count << ',' << row.first << ',' << row.last << '\n';
            if (!trace_file) throw std::runtime_error("trace write error");
        }
        std::cout << std::setprecision(17) << "status=" << (found ? "found" : timed_out ? "timeout" : "not_found")
                  << "\nchecked=" << checked << "\ntimed_out=" << (timed_out ? 1 : 0)
                  << "\nscan_complete=" << ((exhausted && !timed_out && !(opt.early && found)) ? 1 : 0)
                  << "\nt_init=" << t_init << "\nt_io=" << t_io
                  << "\nt_compute=" << t_compute << "\nt_total=" << total << "\nresult_hex=";
        for (unsigned char c : result) std::cout << std::hex << std::setw(2) << std::setfill('0') << static_cast<int>(c);
        std::cout << '\n';
        return 0;
    } catch (const std::exception& e) {
        std::cerr << "error: " << e.what() << '\n';
        return 2;
    }
}
