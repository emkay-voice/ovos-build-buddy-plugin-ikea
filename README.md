# Build Buddy – IKEA

> **Concept** – an idea being tried out: built, but not yet used day to day.
> It may change a lot, or be dropped. Not in the Emkay store yet.

IKEA assembly instructions for
[ovos-skill-build-buddy](https://github.com/emkay-voice/ovos-skill-build-buddy).
Made for [Emkay](https://emkay.ai), works on any OpenVoiceOS.

## How it works

- **Find a product** by name ("Billy") or article number ("002.638.50") on the
  IKEA site for the user's country and language.
- **The instructions** are IKEA's own PDFs, linked from each product page under
  "Assembly and documents". A product can have several.
- **Warnings**: IKEA's PDFs have a text layer with the safety warnings (such as
  fastening furniture to the wall). The plugin hands them to the skill, which
  says them aloud before you start.

IKEA's PDFs can be fetched by Emkay in a browser, but IKEA's product pages
can't. Finding the product therefore goes through
[Emkay Home](https://github.com/emkay-voice/emkay-home) or another Emkay that can,
or the user gives the article number from the box or the receipt.

## Questions and ideas

Ask, share an idea or show what you made in [Emkay's discussions](https://github.com/orgs/emkay-voice/discussions) – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-build-buddy-plugin-ikea/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.

IKEA is a trademark of Inter IKEA Systems B.V., which does not sponsor, authorise
or endorse this plugin.
