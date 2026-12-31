# Chrome Web Store listing

What to paste in the developer dashboard. `npm run zip:extension` makes `haanbol/haanbol.zip` to upload. The screenshots are in `store/`.

- **Category:** Tools
- **Language:** English
- **Website:** https://sudosapiens.com/haanbol
- **Privacy policy:** https://sudosapiens.com/privacy/haanbol

## Description

Speak Hinglish, and HaanBol types it in the text box you clicked.

You say "bhai, main ghar se nikal raha hu, 5 minute me pahunch jaunga", and it types that, in English letters, the way you'd text it. Whether you've left home is between you and Rahul.

How to use it:
1. Click in a text box on any site.
2. Press Alt + B (Option + B on a Mac), or the HaanBol button.
3. Talk. Press it again when you're done, and the words go in the box.

Your voice stays on your computer. The speech model downloads once (38 MB) and runs in your browser. There's no account, no ads and no tracking.

Does it write "yar" when you want "yaar"? Add your spelling in the settings, and it uses it every time.

It gets words wrong sometimes, so read before you send. Especially to your boss.

HaanBol listens with tinyASR, an open source speech model. HaanBol is free and open source too: https://github.com/sudosapienshq/lab/tree/main/haanbol

## Single purpose

Types what you say in Hinglish into the text box you selected.

## Why it needs each permission

- **activeTab:** When the user clicks the HaanBol button or presses its shortcut, this gives temporary access to that tab. HaanBol uses it to show the words while the user talks and to type them in the selected text box. It requests no standing access to websites.
- **scripting:** Runs two functions from the extension package in the tab where the user started. One shows status and live words. The other checks the text before the cursor to decide if a space is needed, then inserts the dictated text.
- **offscreen:** The extension's service worker cannot use the microphone. An offscreen document (reason: USER_MEDIA) opens it when the user starts dictation and runs the speech model on the device. The document closes after about five minutes without use.

**Remote code:** No. All JavaScript and WebAssembly is in the package. It downloads speech model files (data) from Hugging Face.

## Data use

Google asks about data that is only handled on the device too, so tick:

- **Website content:** it reads the text before the cursor in the selected box.
- **Personal communications:** people dictate messages with it.

The spellings a person adds in the settings stay in the extension's own storage on the device. They need no permission.

The three statements below the list are true of this code: it sells or transfers nothing, uses the data only to type, and has nothing to do with credit. Only the publisher can confirm them.
