# The lab

Things we make with new AI at [sudosapiens.com](https://sudosapiens.com): skills for your AI assistant, and code you can use.

## Hinglish dictation

Speak Hinglish and get text in English letters, in the browser. The code, an example page and how to use it are in [hinglish/](hinglish).

# Skills

## Postmark

Makes vintage travel postcards of real places, in eight styles. Your assistant needs an image generation tool.

```sh
npx skills add sudosapienshq/lab --skill postmark
```

Then ask: "Create a postcard of the Sun Temple in Konark in the Engraved Heritage style."

Or try “Create a Paper Cut Overlay postcard of Oia, Santorini. Layer vintage photographic cutouts of the blue domes and the Aegean Sea. Hand-letter ‘Santorini, Greece’ in ivory on the water.”

See what it makes at [sudosapiens.com/postcards](https://sudosapiens.com/postcards).

## Sceneweaver

Turns a song into a short vertical film set in a tiny 3D world. It makes the film on your computer, so you need Python 3.10 or later and FFmpeg. The film has no music: add the song in Instagram.

```sh
npx skills add sudosapienshq/lab --skill sceneweaver
```

Then ask: "Make a silent night drive film on a turntable, 20 seconds long."

See what it makes at [sudosapiens.com/skills](https://sudosapiens.com/skills).

## License

[MIT](LICENSE), except three files in `hinglish/`: [its README](hinglish/README.md#licences) lists them.
