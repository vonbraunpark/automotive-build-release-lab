// SPDX-License-Identifier: MIT
#include "lib/vehicle_status.h"

#include <cmath>

namespace vehicle {
void Validate(const Status& status) {
  if (!std::isfinite(status.speed_kph) || status.speed_kph < 0 ||
      status.speed_kph > 300) {
    throw std::invalid_argument("speed must be finite and in [0,300]");
  }
  if (status.battery_percent < 0 || status.battery_percent > 100) {
    throw std::invalid_argument("battery must be in [0,100]");
  }
}
std::string Classify(const Status& status) {
  Validate(status);
  if (status.battery_percent <= 10) return "LOW_BATTERY";
  return status.speed_kph == 0 ? "PARKED" : "MOVING";
}
Status ReadValidated(DataProvider& provider, std::chrono::milliseconds timeout) {
  if (timeout.count() <= 0) throw std::invalid_argument("timeout must be positive");
  auto status = provider.Read(timeout);
  Validate(status);
  return status;
}
}  // namespace vehicle
