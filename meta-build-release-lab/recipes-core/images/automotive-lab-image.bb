require recipes-core/images/core-image-minimal.bb
SUMMARY = "Minimal ARM64 vehicle status integration image"
IMAGE_INSTALL:append = " vehicle-status"
IMAGE_FEATURES:append = " ssh-server-dropbear debug-tweaks"
# Test-only image. debug-tweaks enables passwordless test access; never deploy in a car.
IMAGE_CLASSES += "testimage"
TEST_SUITES = "ping ssh automotive_vehicle_status"
