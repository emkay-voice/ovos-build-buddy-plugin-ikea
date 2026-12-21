# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-build-buddy-plugin-ikea/main/icon.png' card_color='#0058A3' width='50' height='50' style='vertical-align:bottom'/> Build Buddy – IKEA

> **Alpha** – built and being tried out, not yet used day to day. It may
> still change a lot.

IKEA assembly instructions for
[Build Buddy](https://github.com/emkay-voice/ovos-skill-build-buddy) – install it
next to the skill, and "help me build a Billy" works.
Made for [Emkay](https://emkay.ai), works on any OpenVoiceOS.

## How it works

- **Find a product** by name ("Billy", "Malm") or article number ("002.638.50",
  from the box or the receipt) with the search on IKEA's site for the user's
  country and language. When a few fit, Build Buddy shows them with their
  sizes and pictures to choose from.
- **The instructions** are IKEA's own PDFs, linked from each product page under
  "Assembly and documents". A product can have several.
- **Warnings**: IKEA's PDFs have the safety warnings as text, in every language
  (such as fastening the furniture to the wall). The plugin takes the block in
  the user's language – Basque, Catalan and Galician get the Spanish one, which
  IKEA has – and Build Buddy says it before you start.
- **Countries**: each Emkay language uses IKEA's site for that country and
  language (`dk/da`, `de/de`, `es/eu` …). Brazil has no IKEA, so Brazilian
  Portuguese uses Portugal's.

In Emkay in a browser, IKEA's search works, but its product pages can't be
read from a web page (CORS), so the instructions need
[Emkay Home](https://github.com/emkay-voice/emkay-home) or another OpenVoiceOS.

## For developers

The source contract is in Build Buddy's [SPEC.md](https://github.com/emkay-voice/ovos-skill-build-buddy/blob/main/SPEC.md).
This plugin is registered as `ikea` in the entry point group `ovos.build_buddy.source`.

## Questions and ideas

Ask, share an idea or show what you made in [Store & Skills](https://github.com/orgs/emkay-voice/discussions/categories/store-skills) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-build-buddy-plugin-ikea/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.

IKEA and the IKEA logo are trademarks of Inter IKEA Systems B.V., which does not
sponsor, authorise or endorse this plugin. The logo is shown only to say what this
plugin works with, taken from [Home Assistant's brands](https://github.com/home-assistant/brands). Instructions are fetched from IKEA's site when used and
kept only on your device.
