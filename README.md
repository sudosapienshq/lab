# The lab

I'm [Vivek](https://vivektiwari.com). I give new AI real jobs at [Sudo Sapiens](https://sudosapiens.com), and this is the code from the ones that worked. It's free to use.

| | What you get | What you need |
|---|---|---|
| [Postmark](#postmark) | A vintage postcard of any real place | An AI assistant that can make images |
| [Sceneweaver](#sceneweaver) | A short film from a song, set in a tiny 3D world | An AI assistant, Python 3.10 or later, FFmpeg |
| [HaanBol](#haanbol) | A Hinglish mic for any text box, on your site or on everyone else's | Two lines of HTML, or Chrome |
| [Hinglish dictation](#hinglish-dictation) | Speech to text that spells Hinglish like you do in chat | A browser |

Postmark and Sceneweaver are skills: folders of instructions your AI assistant reads when it needs them. You install one with a command in your terminal, which needs [Node.js](https://nodejs.org). They work with assistants that can use skills, such as Claude Code.

## Postmark

<p>
  <a href="https://sudosapiens.com/postcards/santorini"><img src="https://sudosapiens.com/postcards/santorini-small.webp" width="32%" alt="Paper cut postcard of the blue domes in Santorini, Greece"></a>
  <a href="https://sudosapiens.com/postcards/petra"><img src="https://sudosapiens.com/postcards/petra-small.webp" width="32%" alt="Vintage postcard of the Treasury in Petra, Jordan"></a>
  <a href="https://sudosapiens.com/postcards/venice"><img src="https://sudosapiens.com/postcards/venice-small.webp" width="32%" alt="Vintage postcard of a gondola in Venice, Italy"></a>
</p>

It makes vintage travel postcards in [eight styles](skills/postmark/references/styles.md).

```sh
npx skills add sudosapienshq/lab --skill postmark
```

Then ask your assistant:

> Create a postcard of the Sun Temple in Konark in the Engraved Heritage style.

There are more [on the site](https://sudosapiens.com/postcards).

## Sceneweaver

<p>
  <a href="https://sudosapiens.com/skills#sceneweaver"><img src="https://sudosapiens.com/films/night-drive.webp" width="32%" alt="A tiny car drives along the groove of a record at night, with a city behind it"></a>
  <a href="https://sudosapiens.com/skills#sceneweaver"><img src="https://sudosapiens.com/films/lantern.webp" width="32%" alt="A blocky girl in a red sari stands under a big paper lantern"></a>
  <a href="https://sudosapiens.com/skills#sceneweaver"><img src="https://sudosapiens.com/films/sanctuary.webp" width="32%" alt="A small domed shrine in the middle of a record, inside golden arches"></a>
</p>

It turns a song into a vertical film and makes it on your computer. The film has no sound, so you add the song in Instagram.

```sh
npx skills add sudosapienshq/lab --skill sceneweaver
```

Then ask your assistant:

> Make a silent night drive film on a turntable, 20 seconds long.

You can [watch these on the site](https://sudosapiens.com/skills#sceneweaver).

## HaanBol

It puts a mic next to a text box. People talk in Hinglish, and it types in Hinglish. There's no server and no API key.

```html
<script type="module" src="https://cdn.jsdelivr.net/gh/sudosapienshq/lab@main/haanbol/src/haanbol.js"></script>
<haan-bol for="message"></haan-bol>
```

It's also a Chrome extension, for the sites that haven't met it yet. [Read how to use both](haanbol).

## Hinglish dictation

Say "kal shaam ko meeting hai" and a Hindi speech model will usually write "कल शाम को meeting है". This one writes "Kal shaam ko meeting hai". It runs in the browser, so your voice never leaves your device.

[Try it](https://sudosapiens.com/dictate), or read [how to use the code](hinglish).

We also gave it and four bigger models one minute of stand-up comedy, and [counted every word they got wrong](https://sudosapiens.com/lab/hinglish-test).

## Something broke?

[Open an issue](https://github.com/sudosapienshq/lab/issues) with what you asked for and what you got.

## License

[MIT](LICENSE), except for three files in `hinglish/`. [Its README](hinglish/README.md#licences) lists them.
