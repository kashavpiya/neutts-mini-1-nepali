# Nepali Voice · RC3

Read short Nepali sentences aloud on a CPU. This is an experimental fine-tune of [NeuTTS Mini 1](https://huggingface.co/neuphonic/neutts-mini-1) trained on 40 hours of Nepali speech. Once the runtime and weights are installed, speech generation runs locally.

[Listen to eight examples and get the model](https://huggingface.co/kpiya/neutts-mini-1-nepali) · [Training](TRAINING.md) · [Performance](BENCHMARKS.md) · [Credits](ATTRIBUTION.md)

## Try it on a Mac

Install Git, Python 3.12, CMake and Apple command line tools. From the root of this repository, run the commands below. The download uses the Hugging Face client. For a private checkout, sign in with `.venv/bin/hf auth login` before downloading.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install huggingface_hub
.venv/bin/hf download kpiya/neutts-mini-1-nepali decoder.gguf neutts-backbone-q8_0.gguf \
  --revision 38f461a4bd8283ed4439e2cb265327f83b0baa71 --local-dir .
shasum -a 256 -c MODEL_SHA256SUMS
bash build_runtime.sh
native-build/neutts --data native-build/neutts-data \
  --backbone neutts-backbone-q8_0.gguf --decoder decoder.gguf \
  --lang ne --text "$(python3.12 pronounce.py 'आज आकाश निलो छ।')" \
  --voice runtime-src/neutts/voices/amelia.mtv --voice-lang en \
  --voice-text "It is part of the National Underground Railroad Network" \
  --seed 43 --threads 4 --out sample.wav
```

Play sample.wav. Change only the Nepali sentence to try another reading. The English text describes the Amelia reference. The frontend converts Nepali into internal tokenizer symbols, which the CLI expects unchanged. After setup, you can run inference locally on CPU.

## Limitations

RC3 updates बढ्यौँ and word-final पक्व. Listen for clipped openings or endings, especially with unfamiliar words. Try a different seed if a sentence cuts off. Ask a fluent speaker to review important readings. Use voices with permission and identify synthetic audio.

## License and acknowledgements

Kashav Piya modified the vocabulary, embeddings and backbone for Nepali. The weights and runtime are subject to the [NeuTTS Open License v1.1](LICENSE), including commercial-use conditions. The [MIT grant](TOOLS-LICENSE.txt) covers only the original tools listed in [Attribution](ATTRIBUTION.md). The dictionary, datasets and third-party components have separate terms.

Thanks to [Ekrem Çetinkaya](https://huggingface.co/ekremcet) for sharing his fine-tuning tools, to Neuphonic and Google for the model and language resources, and to everyone who reviewed the Nepali speech.
