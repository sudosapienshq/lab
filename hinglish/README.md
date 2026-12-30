# Hinglish dictation

Speak Hinglish and get text in English letters: "Kal shaam ko meeting hai". It runs in the browser, so no sound leaves the device.
Try it at [sudosapiens.com/dictate](https://sudosapiens.com/dictate).

The speech model is [tinyasr](https://github.com/dkaraush/tinyasr). We did not train it. We added these parts:

- **English letters.** tinyasr writes Hindi words in Hindi letters. `romanise.js` turns them into the spelling people use in chat.
- **Louder quiet speech,** up to 20 times. The model misses short, soft words without it.
- **A second of silence** at each end. Speech that starts at once can come back empty without it.
- **A check for plain English,** so your page can offer tinyasr's English model.

## Run it

```sh
git clone https://github.com/sudosapienshq/lab.git
npx serve lab/hinglish
```

Open the address it prints. The first visit downloads 38 MB of models from Hugging Face, and the browser keeps them.
`index.html` is the whole example: copy it to start your own page.

## Use it in your project

```sh
npm install github:sudosapienshq/lab
```

Only the spelling, in a browser or in Node:

```js
import { romanise } from "@sudosapiens/lab/hinglish/romanise.js"

romanise("मुझे प्यार नहीं है।") // "Mujhe pyar nahi hai."
```

The speech part is a Web Worker, `worker.js`. `worker.d.ts` lists the messages it takes and sends. `mic.js` turns the microphone's sound into what it needs.

## How well it works

- **Spelling:** on 2,500 words it had not seen, it matched a spelling a person used 74.9% of the time.
- **Speech:** one person read 20 sentences (207 words). It got 1.9% of the words wrong, and 7.2% with static noise.
  [See it next to four bigger models](https://sudosapiens.com/lab/hinglish-test).

That is one voice, so test it with yours. `eval.js` is stricter than the numbers above: it also counts a different spelling, and words you read differently
from the script. It gives 4.9% for the same recordings with no noise.

1. Read each line of `sentences.txt` aloud. Save the recordings as `1.m4a` to `20.m4a` in `hinglish/recordings/`, which git ignores.
2. To compare with Apple, play them to Apple's dictation with the Hindi keyboard. Save what it writes as `recordings/apple.txt`, one line for each.
3. In `hinglish/`, run `node eval.js`. It needs FFmpeg.

## Change the spelling

`spelling.json` is learned, not written by hand. `train.py` makes it from two public datasets and says where to get them. `node --test` checks the result.

## Licences

- Our code: [MIT](../LICENSE).
- `tinyasr.wasm` and `tinyasr-relaxed.wasm`: [Apache 2.0](tinyasr-LICENSE.txt), from tinyasr. Its models have the same licence.
- `spelling.json`: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). It is learned from [Dakshina](https://github.com/google-research-datasets/dakshina) (Google, CC BY-SA 4.0) and
  [PHINC](https://huggingface.co/datasets/LingoIITGN/PHINC) (Srivastava and Singh, CC BY 4.0). If you change it and share it, keep this licence and the credit.
