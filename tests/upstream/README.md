# Upstream evidence checker

`check_evidence.py` is copied unchanged from
[Astro-Han/karpathy-llm-wiki](https://github.com/Astro-Han/karpathy-llm-wiki) at commit
`eafcc77001e496cc43499e4923b663aec722c813`, under the MIT license in [LICENSE](LICENSE).

`tests/test_parity.py` runs it on a shared fixture Wiki and asserts that `check` reports
equivalent findings, apart from its fidelity suspects: we dropped that check (#99). Our checks are
a native port of it (docs/adr/0001). To pick up an upstream change, copy the new version here,
update the commit above and port the change.
