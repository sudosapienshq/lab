# HaanBol

A mic for any text box. You talk in Hinglish, and it types in Hinglish.

You say "bhai kahan hai, main aadhe ghante se wait kar raha hu", and that's what lands in the box. You don't get शुद्ध हिंदी, and you don't get "By car hai, man are they get a say".

[Try it here](https://sudosapiens.com/haanbol).

It listens with [tinyASR](https://github.com/dkaraush/tinyasr), an open source speech model, and it runs in the browser. There's no server, no API key and no monthly bill, so your finance team will have to find something else to schedule a call about.

## Add it to your site

You need a text box with an id, and two lines:

```html
<textarea id="message"></textarea>

<script type="module" src="https://cdn.jsdelivr.net/gh/sudosapienshq/lab@main/haanbol/src/haanbol.js"></script>
<haan-bol for="message"></haan-bol>
```

That's the whole setup. If you were told this would take two sprints, please keep acting busy.

`@main` changes when we change it. For a real product, put a commit id there, so our bad day doesn't become yours.

### What your users see

1. The first press says it needs a 38 MB download, and waits for a second press. Someone out there is on the last 40 MB of their daily data.
2. After the download, they press and talk. The words show up while they speak.
3. They press again, and the text goes in the box. Undo works, for people who dictate when angry.

The browser keeps the download, so this happens once for each site.

## Make it yours

**Take the text yourself.** Without `for`, or when you call `preventDefault()`, HaanBol types nothing and you get the words:

```js
mic.addEventListener("haanbol", (event) => {
  event.preventDefault()
  sendToSupport(event.detail.text)
})
```

**Teach it your words.** The speller is good, but it hears चाय and writes "chaiye", which is how you end up with a need instead of a tea.

```js
mic.words = { chaiye: "chai", rakes: "Rakesh" }
```

In the Chrome extension, right-click the HaanBol button and choose **Options**. Tell it that "yar" is "yaar" once, and it stops arguing.

**Match your colours.** Your designer will ask.

```css
haan-bol {
  --haanbol-color: #7fcbff;
  --haanbol-ink: #1f1c18;
  --haanbol-size: 3.5rem;
}
```

## The Chrome extension

This is the same mic, for sites that haven't added it yet, which today is all of them.

```sh
git clone https://github.com/sudosapienshq/lab.git
cd lab
npm run build:extension
```

1. Open `chrome://extensions` and turn on Developer mode. You may now call yourself a developer.
2. Press **Load unpacked** and pick the `haanbol/dist` folder.
3. A welcome page opens. Press the mic there once, for the download and the microphone.

Now click in a text box on any site and press **Alt + B** (**Option + B** on a Mac). Talk, then press it again.

It can only see a page after you press the button on it. It won't type in password boxes, because nobody should say those out loud in an open office.

## Try the demo

```sh
npm start
```

Open the address it prints and add `/haanbol/demo/`. You get a friend who replies "hmm", a manager who has notes on your leave, and a chair that didn't survive the week.

## How it works

```text
your voice → microphone.js → tinyASR → romanise.js → insert.js → the text box
                             Hindi      Hinglish
```

[tinyASR](https://github.com/dkaraush/tinyasr) does the listening, and we didn't train it. We made the part that turns its Hindi into Hinglish, which lives [next door](../hinglish).

| File | Its job |
|---|---|
| `src/haanbol.js` | The `<haan-bol>` button |
| `src/talk.js` | What happens on each press. The button and the extension share it |
| `src/ears.js` | The speech model, one for the whole page |
| `src/microphone.js` | Opens the microphone, and closes it again, which matters more |
| `src/insert.js` | Types the text like a person would |
| `src/bubble.js` | The little note with your words |
| `src/words.js` | Your own spellings |
| `extension/` | The Chrome extension, with its welcome page and settings |
| `demo/` | Rahul, the manager and the chair |

There are no dependencies. `npm test` runs the tests, and they need nothing either.

## What it's bad at

- **It gets words wrong.** The speech model alone missed 23 of 122 words in [one minute of fast stand-up](https://sudosapiens.com/lab/hinglish-test). It once heard "wait" as "ved" in our own demo and got spiritual about it. Read before you send, especially to your boss.
- **It speaks Hinglish and Hindi.** Plain English works, just not as well.
- **We tested it in Chrome.** It should run in current Safari and Firefox, and "should" is doing a lot of work in that sentence.
- **Google Docs won't work.** It draws its own text instead of using a text box.
- **It stops after five minutes.** If you need longer, that's a podcast.

## Licence

Our code is [MIT](../LICENSE), so you can sell what you build. tinyASR is Apache 2.0, and the spelling table is CC BY-SA 4.0. [The details are here](../hinglish/README.md#licences).
