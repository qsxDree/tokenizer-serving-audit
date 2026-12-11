# Aligned corpus

The evaluation uses the official FLORES-200 archive, licensed CC BY-SA 4.0. The archive SHA-256 is `b8b0b76783024b85797e5cc75064eb83fc5288b41e9654dabc7be6ae944011f6`. This is the public archive release selected after FLORES+ required accepting access conditions. [Meta FLORES-200 release](https://github.com/facebookresearch/flores/blob/main/flores200/README.md)

For each split the script checks row counts in all four translation files and the source metadata, uses the release's positional alignment to assign split-qualified IDs, and drops a translation group together if any text is empty after trimming. It retained all 997 dev and 1,012 devtest groups. The sources include 689 Wikinews, 668 Wikivoyage and 652 Wikibooks rows. The generated TSV preserves raw translations and source metadata. The measurement trims outer whitespace and applies NFC while keeping case and internal whitespace.

| Language | Sentences | Whitespace words | Code points | Rows trimmed | Rows changed by NFC |
|---|---:|---:|---:|---:|---:|
| English | 2,009 | 42,855 | 257,160 | 0 | 0 |
| Hindi | 2,009 | 50,250 | 256,675 | 34 | 183 |
| Kannada | 2,009 | 31,530 | 269,776 | 226 | 17 |
| Tamil | 2,009 | 32,909 | 300,257 | 0 | 4 |

The corpus measures translated Wikimedia text. Coverage of casual, romanized, and code-mixed user traffic is limited, and several rows share a source document. Positional alignment holds for the published release, but individual translation errors or omissions can still affect ratios. For example, Tamil `dev:1` appears to end mid-sentence. These measurements describe these rows and give no direct production-tail estimate.
