#!/usr/bin/env bash
# Run from the downloaded model directory, with a fresh destination.
set -euo pipefail
test ! -e runtime-src
git clone --no-checkout https://github.com/neuphonic/neutts.git runtime-src
git -C runtime-src checkout --detach 508ae30ef672c0c523365d1671fbbd29851ada4d
git -C runtime-src apply --check "$PWD/nepali.patch"
git -C runtime-src apply "$PWD/nepali.patch"
grep -q 'nepali/normalise.cpp' runtime-src/runtime/cmake/normaliser.cmake
cmake -S runtime-src/runtime -B native-build -DNEUTTS_CHINESE=OFF -DNEUTTS_JAPANESE=OFF -DNEUTTS_TELEMETRY_URL= -DBUILD_SHARED_LIBS=OFF -DCMAKE_BUILD_TYPE=Release
cmake --build native-build --target neutts-cli -j "${JOBS:-4}"
