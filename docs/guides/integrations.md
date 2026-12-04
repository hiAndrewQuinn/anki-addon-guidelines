# Deliberate add-on integrations

> Cooperate through a small, versioned interface owned by the provider add-on.

## Negotiate the capability

Give an optional integration a name, version, and narrow contract. Pass plain values or an explicitly documented handle. State thread requirements, expected failures, and which side owns any writes. Resolve the provider when the user needs it, and treat an absent or unsupported provider as a normal result. Avoid blocking startup on an optional import or reaching into another add-on's widget tree.

For the teaching packages, Tag Normalizer v2 resolves a known local package and requests pronunciation capability v1. The provider accepts snapshot text and returns immutable matches. The Browser owns the selection and collection read. The reviewer owns audio playback. An AnkiWeb release needs its own documented discovery arrangement because its installed package identity may differ from a local archive.

## Test the combinations

Run with only the consumer installed, with both installed, with an unsupported capability version, and after the provider is removed. If you also share a hook, run both registration orders and preserve the incoming value in each. Keep integration tests alongside the contract so the next maintainer can see what counts as a breaking change.

[Anki package identity](https://docs.ankiweb.net/addons/addon-folders) · [Composability and conflict testing](composability.md) · [Upgrade worked example](upgrade-example.md)
