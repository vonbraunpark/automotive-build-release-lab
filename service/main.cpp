// SPDX-License-Identifier: MIT
#include <iostream>
#include <string>

#include "build_info.h"
#include "lib/vehicle_status.h"

namespace {
double ParseSpeed(const std::string& text) {
  std::size_t used = 0;
  const double speed = std::stod(text, &used);
  if (used != text.size()) throw std::invalid_argument("invalid speed");
  return speed;
}
int ParseBattery(const std::string& text) {
  std::size_t used = 0;
  const int battery = std::stoi(text, &used);
  if (used != text.size()) throw std::invalid_argument("invalid battery");
  return battery;
}
}  // namespace
int main(int argc, char** argv) {
  try {
    if (argc == 2 && std::string(argv[1]) == "--version") {
      std::cout << "Application version: " << LAB_VERSION << "\nCommit: " << LAB_COMMIT
                << '\n';
      return 0;
    }
    if (argc == 2 && std::string(argv[1]) == "--self-test") {
      const bool ok = vehicle::Classify({0, 80}) == "PARKED" &&
                      vehicle::Classify({50, 80}) == "MOVING" &&
                      vehicle::Classify({50, 10}) == "LOW_BATTERY";
      std::cout << "Smoke test: " << (ok ? "PASS" : "FAIL") << '\n';
      return ok ? 0 : 1;
    }
    if (argc != 3) {
      std::cerr << "usage: vehicle-status-service --version|--self-test|SPEED_KPH "
                   "BATTERY_PERCENT\n";
      return 2;
    }
    std::cout << vehicle::Classify({ParseSpeed(argv[1]), ParseBattery(argv[2])}) << '\n';
    return 0;
  } catch (const std::exception& error) {
    std::cerr << "ERROR: " << error.what() << '\n';
    return 2;
  }
}
