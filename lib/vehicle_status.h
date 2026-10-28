// SPDX-License-Identifier: MIT
#pragma once
#include <chrono>
#include <stdexcept>
#include <string>

namespace vehicle {
struct Status {
  double speed_kph;
  int battery_percent;
};
class ProviderError : public std::runtime_error {
 public:
  using std::runtime_error::runtime_error;
};
class TimeoutError : public ProviderError {
 public:
  using ProviderError::ProviderError;
};
class DataProvider {
 public:
  virtual ~DataProvider() = default;
  // Implementations must enforce this deadline; the library does not preempt blocking
  // I/O.
  virtual Status Read(std::chrono::milliseconds timeout) = 0;
};
void Validate(const Status& status);
std::string Classify(const Status& status);
Status ReadValidated(DataProvider& provider, std::chrono::milliseconds timeout);
}  // namespace vehicle
