#!/usr/bin/env bash
# Run after build_runtime.sh. Cross-compile the CLI, not an APK.
set -euo pipefail
: "${ANDROID_NDK_HOME:?Set the absolute path to Android NDK r28c}"
test -s native-build/icu/icudt78l.dat
test ! -e android-runtime
cp -R runtime-src/runtime android-runtime
python3.12 - <<'PY'
from pathlib import Path
p=Path('android-runtime/cmake/icu/CMakeLists.txt')
s=p.read_text()
p.write_text(s[:s.index('# icupkg, with ICU')]+'''# Modified by Kashav Piya for Nepali RC2. Reuse host-built ICU data.
set(NEUTTS_ICU_DATA "${HOST_DATA}")
add_custom_target(neutts_icu_dat)
'''+s[s.index('configure_file(data.c.in'):])
PY
cmake -S android-runtime -B android-build \
 -DCMAKE_TOOLCHAIN_FILE="$ANDROID_NDK_HOME/build/cmake/android.toolchain.cmake" \
 -DANDROID_ABI=arm64-v8a -DANDROID_PLATFORM=28 -DANDROID_STL=c++_static \
 -DHOST_DATA="$PWD/native-build/icu/icudt78l.dat" \
 -DFETCHCONTENT_SOURCE_DIR_NEUTTS_ICU="$PWD/native-build/_deps/neutts_icu-src" \
 -DFETCHCONTENT_SOURCE_DIR_NEUTTS_GGML="$PWD/native-build/_deps/neutts_ggml-src" \
 -DCMAKE_BUILD_TYPE=Release -DNEUTTS_CHINESE=OFF -DNEUTTS_JAPANESE=OFF \
 -DNEUTTS_TELEMETRY_URL= -DGGML_NATIVE=OFF -DGGML_CPU_ARM_ARCH=armv8.2-a+fp16+dotprod -DBUILD_SHARED_LIBS=OFF
cmake --build android-build --target neutts-cli -j "${JOBS:-4}"
"$ANDROID_NDK_HOME"/toolchains/llvm/prebuilt/*/bin/llvm-strip -o android-build/voice android-build/neutts
