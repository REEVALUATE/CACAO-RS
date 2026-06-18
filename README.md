# CACAO-RS

CACAO-RS expresses commonly used cultural-heritage licences and rights
statements as ODRL policies.

## Generate the vocabulary

```sh
uv run python main.py
```

The generator reads the TSV files in `licenses/`, validates the result, and
writes `cacao-rs-vocab.ttl`.

## ODRL profile

Every policy references the CACAO-RS profile with:

```turtle
odrl:profile <https://w3id.org/cacao/profile/rights>
```

The profile requires each policy to be an `odrl:Policy`; each linked rule to be
typed as `odrl:Permission`, `odrl:Duty`, or `odrl:Prohibition`; and every rule
to contain at least one `odrl:action`. Constraints may further qualify a rule.
See `cacao-rs-profile.ttl`.

## Mapping decisions

- CC0 uses the Creative Commons actions shared with the
  [RDFLicense CC0 mapping](https://purl.org/NET/rdflicense/cc-zero1.0.ttl):
  distribution, reproduction, and derivative works.
- InC-EDU uses `odrl:use` constrained to the purpose “Educational use”, matching
  the [RightsStatements.org definition](http://rightsstatements.org/vocab/InC-EDU/1.0/).
- Rights statements that do not grant or prohibit a specific action do not get
  placeholder rules.

These mappings are machine-readable summaries, not substitutes for the source
legal text.
