// SPDX-License-Identifier: MIT
#include "lib/vehicle_status.h"

#include <gtest/gtest.h>

#include <limits>

TEST(Status, Parked) { EXPECT_EQ(vehicle::Classify({0, 80}), "PARKED"); }
TEST(Status, Moving) { EXPECT_EQ(vehicle::Classify({100, 80}), "MOVING"); }
TEST(Status, LowBatteryBoundary) {
  EXPECT_EQ(vehicle::Classify({100, 10}), "LOW_BATTERY");
}
TEST(Status, AboveLowBoundary) { EXPECT_EQ(vehicle::Classify({100, 11}), "MOVING"); }
TEST(Status, UpperBoundaries) { EXPECT_NO_THROW(vehicle::Validate({300, 100})); }
TEST(Status, LowerBoundaries) { EXPECT_NO_THROW(vehicle::Validate({0, 0})); }
TEST(Status, InvalidSpeed) {
  for (const double speed : {-1., 301., std::numeric_limits<double>::infinity(),
                             std::numeric_limits<double>::quiet_NaN()}) {
    EXPECT_THROW(vehicle::Validate({speed, 50}), std::invalid_argument);
  }
}
TEST(Status, InvalidBattery) {
  EXPECT_THROW(vehicle::Validate({0, -1}), std::invalid_argument);
  EXPECT_THROW(vehicle::Validate({0, 101}), std::invalid_argument);
}
