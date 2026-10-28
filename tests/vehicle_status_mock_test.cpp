// SPDX-License-Identifier: MIT
#include <gmock/gmock.h>
#include <gtest/gtest.h>

#include "lib/vehicle_status.h"

class MockProvider : public vehicle::DataProvider {
 public:
  MOCK_METHOD(vehicle::Status, Read, (std::chrono::milliseconds), (override));
};
TEST(Provider, ReturnsValidatedData) {
  testing::StrictMock<MockProvider> provider;
  EXPECT_CALL(provider, Read(std::chrono::milliseconds(50)))
      .WillOnce(testing::Return(vehicle::Status{42, 75}));
  EXPECT_EQ(vehicle::ReadValidated(provider, std::chrono::milliseconds(50)).speed_kph,
            42);
}
TEST(Provider, RejectsInvalidData) {
  testing::StrictMock<MockProvider> provider;
  EXPECT_CALL(provider, Read(testing::_))
      .WillOnce(testing::Return(vehicle::Status{-1, 75}));
  EXPECT_THROW(vehicle::ReadValidated(provider, std::chrono::milliseconds(50)),
               std::invalid_argument);
}
TEST(Provider, PropagatesTimeout) {
  testing::StrictMock<MockProvider> provider;
  EXPECT_CALL(provider, Read(std::chrono::milliseconds(20)))
      .WillOnce(testing::Throw(vehicle::TimeoutError("deadline exceeded")));
  EXPECT_THROW(vehicle::ReadValidated(provider, std::chrono::milliseconds(20)),
               vehicle::TimeoutError);
}
TEST(Provider, PropagatesIoError) {
  testing::StrictMock<MockProvider> provider;
  EXPECT_CALL(provider, Read(testing::_))
      .WillOnce(testing::Throw(vehicle::ProviderError("read failed")));
  EXPECT_THROW(vehicle::ReadValidated(provider, std::chrono::milliseconds(20)),
               vehicle::ProviderError);
}
TEST(Provider, InvalidTimeoutDoesNotCallProvider) {
  testing::StrictMock<MockProvider> provider;
  EXPECT_THROW(vehicle::ReadValidated(provider, std::chrono::milliseconds(0)),
               std::invalid_argument);
}
