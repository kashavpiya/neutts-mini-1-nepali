# How the RC3 backbone was trained

Kashav Piya adapted Neuphonic’s Mini 1 backbone for short Nepali readings using Ekrem Çetinkaya’s training toolkit. The same trained parameters underlie RC1, RC2 and RC3. The optional desktop checker and retry system are outside this distribution. The packaged frontend corrects selected pronunciations before generation.

## Data and selection

| Final training source | Clips | Speaker IDs | Seconds |
|---|---:|---:|---:|
| [OpenSLR 43](https://www.openslr.org/43/) | 1,362 | 10 | 6,822.602 |
| [OpenSLR 54](https://www.openslr.org/54/) | 43,278 | 407 | 137,177.820 |
| Total | 44,640 | 417 | 144,000.422 |

The final manifest contains 44,640 unique IDs and 44,640 distinct transcript strings. Duration is the sum of recorded clip lengths. Speaker IDs are source labels. They do not establish demographic coverage or unique identities across corpora. The ten SLR43 IDs are labeled female. The SLR54 rows have no gender labels in our manifest.

Each stage expanded the earlier set. The hours in the table below overlap. The final set excludes movie audio, tester submissions, personal voice memos, IV-R pilot data and proposed 45–50 hour additions. See [sources and credits](ATTRIBUTION.md).

We screened text and audio, reserved evaluation speakers and prompts, checked transcripts with a Nepali XLS-R recognizer, adjusted excessive edge silence on selected clips and expanded selected numerals. For the final expansion, we excluded flagged items, reserved speakers, protected texts, duplicate IDs and matching audio hashes. We rejected candidates above 20% character error and required an exact readback for short or specially flagged phrases. This favored speech the recognizer could understand. Earlier stages had different filters. PCM hashes are present for all SLR54 rows, but the SLR43 rows lack that field. We cannot rule out every possible overlap.

We romanized words with uroman for MMS forced alignment, packed timing and voice-encoder features, and retained word boundaries for the model. The small validation probe contained 24 items from two speakers. We used listening comparisons and ASR readbacks during development, so these development scores cannot estimate quality on new users.

## Nepali text frontend

The base weights came from [Neuphonic Mini 1](https://huggingface.co/neuphonic/neutts-mini-1/tree/0d00c58515ae2063ef41a9781a64005a0bab6ed0). We added a Nepali language entry and 54 phone symbols, initializing their embeddings by averaging selected existing embeddings. Each symbol maps to one tokenizer piece. The characters starting at U+1200 are internal IDs. Users type Devanagari.

The frontend normalizes text, looks up pronunciations in the included dictionary, handles selected suffixes and falls back to spelling rules. The selected training path splits aspirated and nasal phones into sequences and corrects a dictionary onset. Experiments with dedicated nasal symbols did not replace that path. At inference, pronounce.py applies additional word-level corrections, including for नयाँ, बाँकी and बिरुवामा. These choices can change nasalization. Unfamiliar names, clusters, mixed scripts and sentence edges still need listening checks.

## Training schedule

Two 120-update phone-coverage runs with batch size two preceded a targeted 90-update transition run. The transition run warm-started from the continued phone model, using seed 83 and learning rate 0.000015. The seven larger stages each warm-started from the previous stage’s FP32 export. Step numbers restart with each stage.

| Stage | Hours | Clips | Updates | Peak learning rate | Seed |
|---|---:|---:|---:|---:|---:|
| warm | 2.0113 | 1,494 | 374 | 0.000025 | 179 |
| full | 4.3199 | 4,132 | 1,033 | 0.000020 | 191 |
| extended | 6.4496 | 6,566 | 1,642 | 0.000015 | 269 |
| large | 16.4529 | 17,865 | 4,467 | 0.000015 | 379 |
| expanded30 | 30.3468 | 33,529 | 8,383 | 0.000015 | 521 |
| scale35 | 35.0008 | 38,779 | 9,695 | 0.000015 | 719 |
| scale40 | 40.0001 | 44,640 | 11,160 | 0.000015 | 823 |

The larger runs used PyTorch 2.8.0, CPU FP32, five OpenMP threads, batch four, one accumulation step, zero loader workers and 24 warmup steps. AdamW used betas 0.9 and 0.95 and weight decay 0.01. We required multi-clip speakers. Reference dropout was 0.05, text dropout 0.10, r50 1.2, temperature 0.2 and voice guidance 0.3. We evaluated every 75 updates. The final run initialized from scale35 step 9,695, reset the optimizer and EMA, and exported the step 11,160 EMA with decay 0.95 to Q8_0. We retained the original decoder.

The training machine was an Apple M5 Pro with 24 GiB unified memory. No discrete GPU was required for this run. Training needs additional storage for archives, extracted audio, features and checkpoints. We did not establish a minimum RAM or disk budget for retraining.

## Reproduction boundary

The [benchmark](BENCHMARKS.md) runs from this package with source-built tools. The training account documents the experiment. Exact retraining also needs the private selection manifests, initialization and packing scripts, prior checkpoints and environment. We have omitted those artifacts and all raw speech. The final manifest SHA-256 is `4fa44d869b51b6c24c02d17ec956754851a21b1d2e5abf89ead0638f87d7d195`. The original Q8_0 export SHA-256 is `cab5c223bb7c96753e084dc35b75cdc08e04fbd2bac9fadf3998a0e0532d699a`. Only the GGUF general.name metadata changed for the release notice. Reversing that edit restores the export hash.
