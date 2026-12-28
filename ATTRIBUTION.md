# Credits and license scope

Kashav Piya prepared this independent Nepali adaptation for noncommercial research on speech synthesis on everyday devices. No endorsement by the upstream authors is implied.

## Project code

The [MIT license for original tools](TOOLS-LICENSE.txt) covers Kashav Piya’s original code in benchmark.py, pronounce.py, phone_ne.py, transition_ne.py, ne_dictionary.py, spoken_text.py, build_runtime.sh and build_android.sh. Excluded components include the model, runtime patch, third-party code, reference audio, dictionary and datasets. Each retains its own terms.

## Model and runtime

[Neuphonic Limited](https://huggingface.co/neuphonic/neutts-mini-1/tree/0d00c58515ae2063ef41a9781a64005a0bab6ed0) supplied the original NeuTTS Mini 1 model. The [NeuTTS Open License v1.1](LICENSE) applies to the fine-tuned weights, subject to the component notices below. Sections 4 and 5 cover redistribution and commercial use, including commercial use of outputs. Review the annual revenue threshold defined in section 1 before commercial use. This release does not grant an exception or relicense the model under MIT.

- Kashav Piya modified the backbone vocabulary, language settings and embeddings, trained it on Nepali speech and exported the averaged weights in Q8_0. The GGUF name records the change. The decoder is an unchanged copy of upstream neutts-decoder-q8_0.gguf under a shorter filename.
- [Neuphonic runtime](https://github.com/neuphonic/neutts/tree/508ae30ef672c0c523365d1671fbbd29851ada4d), copyright 2025–2026 Neuphonic Limited. The included patch adds a Nepali normalizer and registers the language. The optional Android build adjusts ICU data generation. Keep the [runtime notices](licenses/Runtime-notices.md) and consult [upstream](https://github.com/neuphonic/neutts/blob/508ae30ef672c0c523365d1671fbbd29851ada4d/THIRD_PARTY_NOTICES.md) for dependencies when distributing compiled builds. No compiled runtime is bundled.
- The verbatim [upstream model notices](THIRD_PARTY_NOTICES.md) describe Qwen3-TTS components from Alibaba Cloud under [Apache 2.0](licenses/Apache-2.0.txt), dictionary notices and voice provenance. Their opening line refers to version 1.0. The pinned upstream LICENSE file itself specifies v1.1. We preserved both documents. The upstream Japanese dictionary and voice encoder are absent from this package.
- The examples use Amelia and Oscar from the pinned runtime checkout. Their [source recordings](https://github.com/neuphonic/neutts/blob/508ae30ef672c0c523365d1671fbbd29851ada4d/neutts/voices/VOICES.md) are credited to Mozilla Common Voice under [CC0](https://creativecommons.org/publicdomain/zero/1.0/). The eight WAVs in samples/ are synthesized outputs. Neither source recording nor voice profile is bundled. The banner was generated for this project with OpenAI image generation.

## Training tools

Special thanks to **[Ekrem Çetinkaya (@ekremcet)](https://huggingface.co/ekremcet)** for sharing his NeuTTS Mini 1 fine-tuning toolkit. His work on [Turkish speech synthesis](https://huggingface.co/ekremcet/neutts-mini-1-tr) made this adaptation possible. We used his alignment and packing scripts, PyTorch trainer and GGUF export tools. [MIT notice](licenses/Ekrem-MIT.txt). We started from Neuphonic’s weights.

Alignment used uroman and [Meta MMS_FA](https://docs.pytorch.org/audio/stable/generated/torchaudio.pipelines.MMS_FA.html), Pratap et al. (2023), [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Screening and evaluation used [Kiran Pantha’s Nepali XLS-R](https://huggingface.co/kiranpantha/wav2vec2-large-xls-r-300m-nepali/tree/f97b638611d607e6940572a0f4e625c0ac10bece), tagged Apache 2.0. Neither model nor alignment data is distributed here. Review their terms separately before replicating training.

## Language resources

- [OpenSLR 43](https://www.openslr.org/43/), copyright 2016, 2017, 2018 Google LLC. Sodimana, Pipatsrisawat, Ha, Jansche, Kjartansson, De Silva and Sarin (2018), [SLTU paper on building TTS voices](https://doi.org/10.21437/SLTU.2018-14).
- [OpenSLR 54](https://www.openslr.org/54/), copyright 2016, 2017, 2018 Google, Inc. Kjartansson, Sarin, Pipatsrisawat, Jansche and Ha (2018), [SLTU paper on crowd-sourced speech corpora](https://doi.org/10.21437/SLTU.2018-11).

Both corpora use [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). We selected clips, normalized transcripts, adjusted silence boundaries on selected audio, aligned words and prepared training features. No recordings, corpus manifests or aligned features are bundled. These data licenses remain separate from the model license. No speaker has endorsed this release.

The included [Nepali pronunciation lexicon](https://github.com/google/language-resources/blob/a90601024f07ab7e96c911243324e0adeb16da96/ne/data/lexicon.tsv), copyright 2018 Google Inc., is unchanged under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The frontend applies separate lookup, fallback and pronunciation rules at runtime.
