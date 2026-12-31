# Hinglish dictation

This is the speech part of [HaanBol](../haanbol).

You speak Hinglish, and it types what you said in English letters: "Kal shaam ko meeting hai". It runs in the browser, so your voice never leaves your device. [Try it](https://sudosapiens.com/dictate).

## What we built

The listening is done by [tinyASR](https://github.com/dkaraush/tinyasr), a free 32 MB speech model. It writes Hindi in Hindi letters, and nobody texts like that. We built the part that turns its text into Hinglish, and fixed a few problems on the way.

| | |
|---|---|
| You say | "Kal shaam ko meeting hai" |
| tinyASR writes | कल शाम को meeting है |
| We write | Kal shaam ko meeting hai |

## What we changed

We didn't retrain tinyASR. We changed what goes into it and what comes out.

| Problem | What we added |
|---|---|
| It writes Hindi letters | A speller that learned from how people type Hinglish (`romanise.js`) |
| It misses quiet words, like "haan" | Quiet speech gets up to 20 times louder (`engine.js`) |
| If you start talking at once, the text can come back empty | A second of silence before and after your voice (`engine.js`) |
| It's worse at plain English | It notices English, so your page can offer tinyASR's English model (`worker.js`) |

## Build your own

### Start from a working app

```sh
git clone https://github.com/sudosapienshq/lab.git
npx serve lab/hinglish
```

Open the address it prints and press Record. The first visit downloads 38 MB, and the browser keeps it.

The whole app is `index.html`. Find this line:

```js
if (data.type === "done") text.textContent = data.text
```

`data.text` is the finished Hinglish. Save it as a note, send it to a chat, or do whatever your app does.

### Use only the speller

If you already have Hindi text, you don't need the speech part. This works in a browser or in Node:

```sh
npm install github:sudosapienshq/lab
```

```js
import { romanise } from "@sudosapiens/lab/hinglish/romanise.js"

romanise("इन बच्चों के लिए हम पेड़ पानी और ये ग्लेशियर बचा रहे हैं? मैं तो कहता हूँ ग्लेशियर को पिघल जाने दीजिए, ये साले डूब के मर जाएंगे।")
// "In bachchon ke liye hum ped paani aur ye glacier bacha rahe hain? Main to kahta hu glacier ko pighal jaane dijiye, ye saale doob ke mar jayenge."
```

## How good is it?

- **Hearing:** tinyASR alone got 23 of 122 words wrong in one minute of fast stand-up comedy. [See what it wrote](https://sudosapiens.com/lab/hinglish-test).
- **Spelling:** on 2,500 new words, the speller matched a person's spelling 75.1% of the time. It still writes "chaiye" for चाय, so don't let it order the tea.

`eval.js` tests it on your own voice, and `train.py` makes the speller again from public data. Each file starts with how to run it.

## Licences

- Our code: [MIT](../LICENSE).
- `tinyasr.wasm` and `tinyasr-relaxed.wasm`: [Apache 2.0](tinyasr-LICENSE.txt), from tinyasr. Its models have the same licence.
- `spelling.json`: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). It is learned from [Dakshina](https://github.com/google-research-datasets/dakshina) (Google, CC BY-SA 4.0),
  [PHINC](https://huggingface.co/datasets/LingoIITGN/PHINC) (Srivastava and Singh, CC BY 4.0) and
  [Aksharantar](https://huggingface.co/datasets/ai4bharat/Aksharantar) (AI4Bharat, CC BY 4.0 and CC0). If you change it and share it, keep this licence and the credit.
