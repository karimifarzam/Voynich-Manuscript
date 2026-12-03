# Published generator comparison

Davide Caniatti’s Voynichizer v21 includes a test manuscript with a known plaintext and a public test key. The two text files here are the unaltered manuscript and reference plaintext from commit `4b1383c4320e7448e98f0d106bce4163374c4d7f`, dated 4 October 2026. The upstream MIT license and copyright notice accompany it. The project developed its own generator. The research comparison in text-analysis/boundaries/published_generator.py scores the supplied text without executing the external generator or using its key. [Fixture and upstream source](https://github.com/AndreottiVIII/voynichizzatore/tree/4b1383c4320e7448e98f0d106bce4163374c4d7f) · [License](LICENSE) · [Author’s methods](https://voynichizer.com/how.html)

To repeat the independent read-back in a separate checkout of that exact commit with its dependencies installed, run:

```sh
python -B voynichizzatore.py decode prova/manoscritto_di_prova.txt --key 'read-back test on another computer' --out recovered.txt
cmp recovered.txt prova/testo_di_prova.txt
```

Both commands succeeded in the validation for this study. The first line of the known plaintext reads “This is the test text of the Voynichizer.” The recovered text is 594 Unicode characters and 608 UTF-8 bytes. Its SHA-256 is `95dbacc866c2fe2643c9ccd7405030ea49051823f0cdd2c40cd1fca58960d7e6`. The distributed manuscript has 252,545 bytes and SHA-256 `a34167c3ef264a098f3359fca255bc707eef7adf4e0edffb3f7556e610b9f22b`. The upstream fixture header mentions the v0 file format; v21 is the verified release containing and decoding this edition of the fixture.
