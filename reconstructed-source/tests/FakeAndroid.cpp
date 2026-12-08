#include <chrono>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <string>
#include <thread>

int main(int argc, char *argv[])
{
    if (argc < 2) return 1;
    const std::string action(argv[1]);
    if (action == "devices") {
        std::cout << "List of devices attached\nfixture-device device model:test\nfixture-blocked unauthorized\n";
        return 0;
    }
    char *file = nullptr;
    size_t length = 0;
#ifdef _WIN32
    _dupenv_s(&file, &length, "MOBICORE_TEST_LOG");
    const auto path = file ? std::string(file) : std::string();
    std::free(file);
#else
    const auto path = std::getenv("MOBICORE_TEST_LOG");
#endif
    std::ofstream log(path, std::ios::app);
    for (int index = 1; index < argc; ++index) log << argv[index] << (index + 1 == argc ? '\n' : ' ');
    log.close();
    if (action == "--serial") std::this_thread::sleep_for(std::chrono::seconds(8));
    return 0;
}
