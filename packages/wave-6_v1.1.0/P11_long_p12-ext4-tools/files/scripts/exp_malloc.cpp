// Đọc tệp từ vào vector<string> (giống bước nạp của A2) với 3 chế độ, để xem sự có mặt của luồng thứ hai ảnh hưởng thế nào.
//   g++ -O3 -std=c++17 -pthread scripts/exp_malloc.cpp -o build/exp_malloc && ./build/exp_malloc <tệp> single|idle|joined
// single: một luồng; idle: có thêm một luồng đang ngủ; joined: đã tạo và chờ xong một luồng rồi mới đọc.
#include <chrono>
#include <condition_variable>
#include <fstream>
#include <iostream>
#include <mutex>
#include <string>
#include <thread>
#include <vector>
int main(int argc, char** argv) {
    if (argc != 3) return 2;
    const std::string mode = argv[2];
    std::mutex m; std::condition_variable cv; bool stop = false; std::thread idle;
    if (mode == "idle") idle = std::thread([&] { std::unique_lock<std::mutex> l(m); cv.wait(l, [&] { return stop; }); });
    else if (mode == "joined") { std::thread t([] {}); t.join(); }
    else if (mode != "single") return 2;
    std::this_thread::sleep_for(std::chrono::milliseconds(5));
    const auto t0 = std::chrono::steady_clock::now();
    std::ifstream in(argv[1], std::ios::binary);
    std::vector<std::string> words; std::string line;
    while (std::getline(in, line)) words.push_back(line);
    const double s = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    std::cout << "t_io=" << s << "\nn=" << words.size() << "\n";
    if (idle.joinable()) { { std::lock_guard<std::mutex> l(m); stop = true; } cv.notify_all(); idle.join(); }
}
