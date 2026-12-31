# Hinglish dictation

Speak Hinglish and get text the way you'd type it in chat: "Kal shaam ko meeting hai". It runs in the browser, so your voice never leaves your device. [Try it](https://sudosapiens.com/dictate).

[tinyasr](https://github.com/dkaraush/tinyasr) does the listening, and we didn't train it. We added four things around it:

- `romanise.js` turns Hindi letters into the English spelling people use in chat.
- Quiet speech gets up to 20 times louder, because the model misses short, soft words.
- There's a second of silence at each end. If you start talking at once, the text can come back empty without it.
- It notices plain English, so your page can offer tinyasr's English model.

## Run it

```sh
git clone https://github.com/sudosapienshq/lab.git
npx serve lab/hinglish
```

Open the address it prints. The first visit downloads 38 MB of models from Hugging Face, and the browser keeps them.
`index.html` is the whole example, so you can copy it to start your own page.

## Use it in your project

```sh
npm install github:sudosapienshq/lab
```

If you only want the spelling, this works in a browser or in Node:

```js
import { romanise } from "@sudosapiens/lab/hinglish/romanise.js"

romanise("मुझे प्यार नहीं है।") // "Mujhe pyar nahi hai."
```

The speech part is a Web Worker, `worker.js`. `worker.d.ts` lists the messages it takes and sends. `mic.js` turns the microphone's sound into what it needs.

## How well it works

- **Spelling:** on 2,500 words it had not seen, it matched a spelling a person used 75.1% of the time. English words in Hindi letters are harder: 47.7% of 304. It also writes "chaiye" for चाय, so don't let it order the tea.
- **Speech:** in one minute of fast Hinglish stand-up, 122 words, tinyasr got 23 wrong. That was the model alone, without the four things above.
  [See what it and four bigger models wrote](https://sudosapiens.com/lab/hinglish-test).

That's one person for one minute, counted by hand, so test it with your own voice. `eval.js` does the counting for you. It's strict: a different spelling is a mistake, and so is a word you read differently from the script.

1. Read each line of `sentences.txt` aloud. Save the recordings as `1.m4a` to `20.m4a` in `hinglish/recordings/`, which git ignores.
2. To compare with Apple, play them to Apple's dictation with the Hindi keyboard. Save what it writes as `recordings/apple.txt`, one line for each.
3. In `hinglish/`, run `node eval.js`. It needs FFmpeg.

## Change the spelling

Don't edit `spelling.json` by hand. `train.py` makes it from three public datasets and says where to get them. Google has archived one of them, Dakshina. It still downloads, and the newer dataset we tried in its place scored lower. `node --test` checks the result.

## Licences

- Our code: [MIT](../LICENSE).
- `tinyasr.wasm` and `tinyasr-relaxed.wasm`: [Apache 2.0](tinyasr-LICENSE.txt), from tinyasr. Its models have the same licence.
- `spelling.json`: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). It is learned from [Dakshina](https://github.com/google-research-datasets/dakshina) (Google, CC BY-SA 4.0),
  [PHINC](https://huggingface.co/datasets/LingoIITGN/PHINC) (Srivastava and Singh, CC BY 4.0) and
  [Aksharantar](https://huggingface.co/datasets/ai4bharat/Aksharantar) (AI4Bharat, CC BY 4.0 and CC0). If you change it and share it, keep this licence and the credit.
