#!/bin/sh

__BITBAKE_LAST_LINE=0

# Emit a useful diagnostic if something fails:
bb_sh_exit_handler() {
    ret=$?
    if [ "$ret" != 0 ]; then
        echo "WARNING: exit code $ret from a shell command."
    fi
    exit $ret
}

bb_bash_exit_handler() {
    ret=$?
    { set +x; } > /dev/null
    trap "" DEBUG
    if [ "$ret" != 0 ]; then
        echo "WARNING: ${BASH_SOURCE[0]}:${__BITBAKE_LAST_LINE} exit $ret from '$1'"

        echo "WARNING: Backtrace (BB generated script): "
        for i in $(seq 1 $((${#FUNCNAME[@]} - 1))); do
            if [ "$i" -eq 1 ]; then
                echo -e "	#$((i)): ${FUNCNAME[$i]}, ${BASH_SOURCE[$((i-1))]}, line ${__BITBAKE_LAST_LINE}"
            else
                echo -e "	#$((i)): ${FUNCNAME[$i]}, ${BASH_SOURCE[$((i-1))]}, line ${BASH_LINENO[$((i-1))]}"
            fi
        done
    fi
    exit $ret
}

bb_bash_debug_handler() {
    local line=${BASH_LINENO[0]}
    # For some reason the DEBUG trap trips with lineno=1 when scripts exit; ignore it
    if [ "$line" -eq 1 ]; then
        return
    fi

    # Track the line number of commands as they execute. This is so we can have access to the failing line number
    # in the EXIT trap. See http://gnu-bash.2382.n7.nabble.com/trap-echo-quot-trap-exit-on-LINENO-quot-EXIT-gt-wrong-linenumber-td3666.html
    if [ "${FUNCNAME[1]}" != "bb_bash_exit_handler" ]; then
        __BITBAKE_LAST_LINE=$line
    fi
}

case $BASH_VERSION in
"") trap 'bb_sh_exit_handler' 0
    set -e
    ;;
*)  trap 'bb_bash_exit_handler "$BASH_COMMAND"' 0
    trap '{ bb_bash_debug_handler; } 2>/dev/null' DEBUG
    set -e
    shopt -s extdebug
    ;;
esac
export AR="aarch64-poky-linux-gcc-ar"
export AS="aarch64-poky-linux-as "
export BUILD_AR="ar"
export BUILD_AS="as "
export BUILD_CC="gcc "
export BUILD_CCLD="gcc "
export BUILD_CFLAGS="-isystem/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot-native/usr/include -O2 -pipe"
export BUILD_CPP="gcc  -E"
export BUILD_CPPFLAGS="-isystem/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot-native/usr/include"
export BUILD_CXX="g++ "
export BUILD_CXXFLAGS="-isystem/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot-native/usr/include -O2 -pipe"
export BUILD_FC="gfortran "
export BUILD_LD="ld "
export BUILD_LDFLAGS="-L/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot-native/usr/lib                         -L/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot-native/lib                         -Wl,--enable-new-dtags                         -Wl,-rpath-link,/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot-native/usr/lib                         -Wl,-rpath-link,/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot-native/lib                         -Wl,-rpath,/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot-native/usr/lib                         -Wl,-rpath,/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot-native/lib                         -Wl,-O1 -Wl,--allow-shlib-undefined -Wl,--dynamic-linker=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/sysroots-uninative/x86_64-linux/lib/ld-linux-x86-64.so.2 -pthread"
export BUILD_NM="nm"
export BUILD_RANLIB="ranlib -D"
export BUILD_STRIP="strip"
export CC="aarch64-poky-linux-gcc  -mcpu=cortex-a57+crc -mbranch-protection=standard -fstack-protector-strong  -O2 -D_FORTIFY_SOURCE=2 -Wformat -Wformat-security -Werror=format-security --sysroot=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot"
export CCLD="aarch64-poky-linux-gcc  -mcpu=cortex-a57+crc -mbranch-protection=standard -fstack-protector-strong  -O2 -D_FORTIFY_SOURCE=2 -Wformat -Wformat-security -Werror=format-security --sysroot=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot"
export CFLAGS=" -O2 -pipe -g -feliminate-unused-debug-types -fcanon-prefix-map  -fmacro-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/vehicle-status=/usr/src/debug/vehicle-status/0.1.0  -fdebug-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/vehicle-status=/usr/src/debug/vehicle-status/0.1.0  -fmacro-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/build=/usr/src/debug/vehicle-status/0.1.0  -fdebug-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/build=/usr/src/debug/vehicle-status/0.1.0  -fdebug-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot=  -fmacro-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot=  -fdebug-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot-native= "
export CPP="aarch64-poky-linux-gcc -E --sysroot=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot  -mcpu=cortex-a57+crc -mbranch-protection=standard -fstack-protector-strong  -O2 -D_FORTIFY_SOURCE=2 -Wformat -Wformat-security -Werror=format-security"
export CPPFLAGS=""
export CXX="aarch64-poky-linux-g++  -mcpu=cortex-a57+crc -mbranch-protection=standard -fstack-protector-strong  -O2 -D_FORTIFY_SOURCE=2 -Wformat -Wformat-security -Werror=format-security --sysroot=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot"
export CXXFLAGS=" -O2 -pipe -g -feliminate-unused-debug-types -fcanon-prefix-map  -fmacro-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/vehicle-status=/usr/src/debug/vehicle-status/0.1.0  -fdebug-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/vehicle-status=/usr/src/debug/vehicle-status/0.1.0  -fmacro-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/build=/usr/src/debug/vehicle-status/0.1.0  -fdebug-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/build=/usr/src/debug/vehicle-status/0.1.0  -fdebug-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot=  -fmacro-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot=  -fdebug-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot-native=  -fvisibility-inlines-hidden"
export FC="aarch64-poky-linux-gfortran  -mcpu=cortex-a57+crc -mbranch-protection=standard -fstack-protector-strong  -O2 -D_FORTIFY_SOURCE=2 -Wformat -Wformat-security -Werror=format-security --sysroot=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot"
export GIT_CEILING_DIRECTORIES="/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0"
export HOME="/home/user"
export LC_ALL="en_US.UTF-8"
export LD="aarch64-poky-linux-ld --sysroot=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot "
export LDFLAGS="-Wl,-O1 -Wl,--hash-style=gnu -Wl,--as-needed -fcanon-prefix-map  -fmacro-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/vehicle-status=/usr/src/debug/vehicle-status/0.1.0  -fdebug-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/vehicle-status=/usr/src/debug/vehicle-status/0.1.0  -fmacro-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/build=/usr/src/debug/vehicle-status/0.1.0  -fdebug-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/build=/usr/src/debug/vehicle-status/0.1.0  -fdebug-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot=  -fmacro-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot=  -fdebug-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot-native=  -Wl,-z,relro,-z,now"
export LOGNAME="user"
export MAKE="make"
export NM="aarch64-poky-linux-gcc-nm"
export OBJCOPY="aarch64-poky-linux-objcopy"
export OBJDUMP="aarch64-poky-linux-objdump"
export OMP_NUM_THREADS="2"
export PATH="/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/sysroots-uninative/x86_64-linux/usr/bin:/home/user/build-release-infra-restore/work/yocto-c1/poky/scripts:/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot-native/usr/bin/aarch64-poky-linux:/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot/usr/bin/crossscripts:/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot-native/usr/sbin:/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot-native/usr/bin:/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot-native/sbin:/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot-native/bin:/home/user/build-release-infra-restore/work/yocto-c1/poky/bitbake/bin:/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/hosttools"
export PERL_HASH_SEED="0"
export PKG_CONFIG_DIR="/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot/usr/lib/pkgconfig"
export PKG_CONFIG_DISABLE_UNINSTALLED="yes"
export PKG_CONFIG_LIBDIR="/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot/usr/lib/pkgconfig"
export PKG_CONFIG_PATH="/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot/usr/lib/pkgconfig:/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot/usr/share/pkgconfig"
export PKG_CONFIG_SYSROOT_DIR="/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot"
export PKG_CONFIG_SYSTEM_INCLUDE_PATH="/usr/include"
export PKG_CONFIG_SYSTEM_LIBRARY_PATH="/lib:/usr/lib"
export PSEUDO_DISABLED="1"
export PSEUDO_UNLOAD="1"
export PYTHONHASHSEED="0"
export RANLIB="aarch64-poky-linux-gcc-ranlib"
export READELF="aarch64-poky-linux-readelf"
unset SHELL
export SOURCE_DATE_EPOCH="1302044400"
export STRINGS="aarch64-poky-linux-strings"
export STRIP="aarch64-poky-linux-strip"
export TZ="UTC"
export USER="user"
export base_bindir="/bin"
export base_libdir="/lib"
export base_prefix=""
export base_sbindir="/sbin"
export bindir="/usr/bin"
export datadir="/usr/share"
export docdir="/usr/share/doc"
export exec_prefix="/usr"
export includedir="/usr/include"
export infodir="/usr/share/info"
export libdir="/usr/lib"
export libexecdir="/usr/libexec"
export localstatedir="/var"
export mandir="/usr/share/man"
export nonarch_base_libdir="/lib"
export nonarch_libdir="/usr/lib"
export prefix="/usr"
export sbindir="/usr/sbin"
export servicedir="/srv"
export sharedstatedir="/com"
export sysconfdir="/etc"
export systemd_system_unitdir="/lib/systemd/system"
export systemd_unitdir="/lib/systemd"
export systemd_user_unitdir="/usr/lib/systemd/user"

# line: 13, file: /home/user/build-release-infra-restore/work/project/automotive-build-release-lab-c1-yocto/meta-build-release-lab/recipes-apps/vehicle-status/vehicle-status_0.1.0.bb
do_compile() {
    aarch64-poky-linux-g++  -mcpu=cortex-a57+crc -mbranch-protection=standard -fstack-protector-strong  -O2 -D_FORTIFY_SOURCE=2 -Wformat -Wformat-security -Werror=format-security --sysroot=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot   -O2 -pipe -g -feliminate-unused-debug-types -fcanon-prefix-map  -fmacro-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/vehicle-status=/usr/src/debug/vehicle-status/0.1.0  -fdebug-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/vehicle-status=/usr/src/debug/vehicle-status/0.1.0  -fmacro-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/build=/usr/src/debug/vehicle-status/0.1.0  -fdebug-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/build=/usr/src/debug/vehicle-status/0.1.0  -fdebug-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot=  -fmacro-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot=  -fdebug-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot-native=  -fvisibility-inlines-hidden -std=c++17 -I/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/vehicle-status -c /home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/vehicle-status/lib/vehicle_status.cpp -o vehicle_status.o
    aarch64-poky-linux-gcc-ar crD libvehicle_status.a vehicle_status.o
    aarch64-poky-linux-g++  -mcpu=cortex-a57+crc -mbranch-protection=standard -fstack-protector-strong  -O2 -D_FORTIFY_SOURCE=2 -Wformat -Wformat-security -Werror=format-security --sysroot=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot   -O2 -pipe -g -feliminate-unused-debug-types -fcanon-prefix-map  -fmacro-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/vehicle-status=/usr/src/debug/vehicle-status/0.1.0  -fdebug-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/vehicle-status=/usr/src/debug/vehicle-status/0.1.0  -fmacro-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/build=/usr/src/debug/vehicle-status/0.1.0  -fdebug-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/build=/usr/src/debug/vehicle-status/0.1.0  -fdebug-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot=  -fmacro-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot=  -fdebug-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot-native=  -fvisibility-inlines-hidden -std=c++17 -I/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/vehicle-status /home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/vehicle-status/service/main.cpp libvehicle_status.a -Wl,-O1 -Wl,--hash-style=gnu -Wl,--as-needed -fcanon-prefix-map  -fmacro-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/vehicle-status=/usr/src/debug/vehicle-status/0.1.0  -fdebug-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/vehicle-status=/usr/src/debug/vehicle-status/0.1.0  -fmacro-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/build=/usr/src/debug/vehicle-status/0.1.0  -fdebug-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/build=/usr/src/debug/vehicle-status/0.1.0  -fdebug-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot=  -fmacro-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot=  -fdebug-prefix-map=/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/recipe-sysroot-native=  -Wl,-z,relro,-z,now -o vehicle-status-service
}

cd '/home/user/build-release-infra-restore/work/yocto-c1/build/tmp/work/cortexa57-poky-linux/vehicle-status/0.1.0/build'
do_compile

# cleanup
ret=$?
trap '' 0
exit $ret
