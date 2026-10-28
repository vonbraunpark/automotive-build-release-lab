SUMMARY = "Vehicle status C++ library and CLI"
DESCRIPTION = "ARM64 target build of the same sources validated by Bazel on the host"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=cd2a6d02d5b6fc6327253fbd6174329d"
SRC_URI = "file://vehicle-status-source.tar.gz"
require vehicle-status-source.inc
S = "${WORKDIR}/vehicle-status"
B = "${WORKDIR}/build"

do_configure[noexec] = "1"
# Build from source with the Yocto target toolchain; never install a host Bazel ELF.
# This deliberately uses a predefined compile task, not a second Bazel toolchain.
do_compile() {
    ${CXX} ${CPPFLAGS} ${CXXFLAGS} -std=c++17 -I${S} -c ${S}/lib/vehicle_status.cpp -o vehicle_status.o
    ${AR} crD libvehicle_status.a vehicle_status.o
    ${CXX} ${CPPFLAGS} ${CXXFLAGS} -std=c++17 -I${S} ${S}/service/main.cpp libvehicle_status.a ${LDFLAGS} -o vehicle-status-service
}
do_install() {
    install -d ${D}${bindir} ${D}${includedir}/vehicle-status ${D}${libdir} ${D}${datadir}/vehicle-status
    install -m 0755 vehicle-status-service ${D}${bindir}/vehicle-status-service
    install -m 0644 libvehicle_status.a ${D}${libdir}/libvehicle_status.a
    install -m 0644 ${S}/lib/vehicle_status.h ${D}${includedir}/vehicle-status/
    install -m 0644 ${S}/SOURCE_REVISION ${D}${datadir}/vehicle-status/
}
FILES:${PN} += "${datadir}/vehicle-status"
