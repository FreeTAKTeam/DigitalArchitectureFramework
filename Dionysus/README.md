# Dionysus 1.0

Dionysus is the client companion of Aphrodites 3.0. Aphrodites says what a framework must provide so that a server application generated from a DAF 7 model runs on it. Dionysus says what a client framework must provide so that a client generated from the same model shows the server's data, lets a person perform every operation they are allowed, and talks to the server correctly.

**Status:** draft, revision 2, 28 November 2026. Nothing in it has been built or tried. No decision in it is final: each one is confirmed or changed by what testing shows.

**Licence:** Creative Commons Attribution, like Aphrodites.

## What is here

| File | What it is |
|---|---|
| `Dionysus_1_Specification.md` | The specification: four steps, Show, Work, Navigate and Stay current. Start here |
| `Dionysus_1_Reference_Filmology_Client.md` | The reference client, for the Aphrodites Filmology reference, revision 3 |
| `Dionysus_1_Prior_Art.md` | What existing model-driven client frameworks do, and which of their principles Dionysus takes over |

Dionysus cites Aphrodites by rule number. The Aphrodites files it names are in the folder [`../Aphrodites/`](../Aphrodites/).

## How it is tested

One step at a time, as Aphrodites is: build the step on a client framework, against a server at the Aphrodites step it needs, run its checks, correct the specification from what was learned, and only then start the next step.

## Rust implementation

[DigitalRust — Dionysus UI Kit](https://github.com/FreeTAKTeam/DigitalRust/blob/0be1662fec892ef7c0c4507643d066e4a14a6480/docs/Dionysus_UI_Kit_Specification.md) is the proposed native Rust implementation, with Rune first and GPUI second. The physical technology choices and visual certification belong in DigitalRust, not the technology-neutral Dionysus specification. No conformance is claimed until the Filmology checks pass.
