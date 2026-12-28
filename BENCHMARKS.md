# Local speech synthesis benchmark

These historical measurements used RC2. Run the commands below for a new RC3 measurement. RC3 changes the pronunciation of बढ्यौँ in prompt 2, so its audio hash and timing can differ.

How long does a fresh CLI process take to turn a prepared sentence into a WAV? Each device read the same five Nepali sentences three times in a fixed order with Amelia, seed 43 and four threads. Each run launched a separate process. We retained the first run and allowed normal OS and runtime caching. The benchmark checks channel count, sample rate, duration, finite values and signal variation before accepting a WAV.

| Device | Audio | Wall time | Median per request | Engine RTF | Wall RTF |
|---|---:|---:|---:|---:|---:|
| Apple M5 Pro, 24 GiB, macOS 27.3.1 | 30.90 s | 2.55 s | 0.161 s | 0.030 | 0.082 |
| Samsung SM-A146U1, Android 15, ARM64 | 32.58 s | 18.03 s | 1.174 s | 0.318 | 0.554 |

Real-time factor (RTF) divides total elapsed seconds by total generated audio seconds. Below 1 means generation finished faster than playback. Engine time comes from the CLI. Wall time includes process startup and loading. It excludes Python text preparation, ADB transfers, WAV validation, playback, recording and voice setup. Mac timing uses a monotonic host clock. Android uses the device’s time utility. The Samsung reported 3,688,244 KiB RAM and a peak native process RSS of 150,724 KiB across these trials. This excludes app UI and other processes.

All 15 calls on each device finished faster than the corresponding audio duration. Each device produced five distinct WAV hashes across the 15 calls. Duration differed across devices even at the same seed. We observed no invalid WAVs. None of these tests establishes pronunciation accuracy, battery life, thermal limits, long-form latency or sustained throughput. The phone was connected by USB. This was a CLI test, not a full app or airplane-mode test.

## Reproduce

Use a writable model checkout. Install Git, a C++ compiler, CMake and Python 3.12. We used Apple command line tools and CMake 4.5.1. Review the build scripts before running them. The build fetches a pinned NeuTTS checkout, ggml and ICU. Once built, the local benchmark uses the bundled lexicon and does not need a hosted inference service. From the model root, build once and run the commands below. Skip the build command if you already ran the quick start.

```sh
bash build_runtime.sh
python3.12 benchmark.py native-build/neutts native-build/neutts-data \
  runtime-src/neutts/voices/amelia.mtv --label "My computer" > my-computer.json
```

For the Android test, build on the same host after the native build. Set ANDROID_NDK_HOME to the absolute path of the unpacked Android NDK r28c. Put adb on PATH, connect one authorized phone and check its CPU first. This binary targets ARMv8.2-A with FP16 and dot product and Android API 28 or higher. Other CPU families and older devices require another build. The script uses a temporary device directory and cleans it after testing.

```sh
adb shell getprop ro.product.cpu.abi
adb shell 'grep -m1 Features /proc/cpuinfo'
bash build_android.sh
python3.12 benchmark.py android-build/voice android-build/neutts-data \
  runtime-src/neutts/voices/amelia.mtv --adb adb --label "My phone" > my-phone.json
```

The [Mac results](mac.json) and [Android results](android.json) include every timing, prompt, WAV hash, executable hash and model hash. Compare like hardware, report background load and repeat runs before drawing conclusions. Running the benchmark may create machine-specific cache files next to the GGUF files.

## Earlier quality checks

An earlier raw scale40 test used 100 development prompts per voice. ASR readback yielded 361 edits over 2,589 target characters with Amelia (13.94%) and 469 over 2,589 with a Nepali reference (18.12%), including spacing. The recognizer can make its own errors. These figures predate the final pronunciation overrides. They are historical diagnostics, separate from the runnable speed benchmark. We have no independent human quality score for this release.
