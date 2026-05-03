# `project.yaml` schema

Every entry in the registry is described by a `project.yaml` file living next
to a human-facing `README.md`. The schema below is the source of truth for
both the issue template and any future static-site generator that renders the
registry.

## Full example

```yaml
name: "OCC C# Wrapper"
slug: "occ-csharp-wrapper"
type: example                       # application | library | wrapper | example
category: csharp                    # subfolder name under the bucket
tagline: "Wrap OCCT C++ classes for use from C#"
description: |
  Multi-paragraph longer description. Free-form Markdown is allowed but kept
  short here; long-form prose belongs in README.md.
software-type: open-source          # see _taxonomy.yaml
license: "LGPL-2.1-only"            # SPDX identifier when possible
homepage: "https://dev.opencascade.org/project/occ-c-wrapper"
repository: "https://github.com/Open-Cascade-SAS/OCC-CSharp-Wrapper"
documentation: "https://dev.opencascade.org/doc/overview/html/occt_user_guides__csharp.html"
industries: [General]               # values from _taxonomy.yaml
scopes: [Authoring, Wrapper]        # values from _taxonomy.yaml
languages: [C#, C++]
platforms: [Windows, Linux, macOS]
status: active                      # active | inactive | archived
source: maintainer-confirmed        # occt-team | maintainer-confirmed
added: 2026-05-03                   # ISO date (YYYY-MM-DD)
logo: logo.png                      # optional, file in same folder
```

## Field reference

| Field            | Required | Type         | Notes                                                                          |
| ---------------- | -------- | ------------ | ------------------------------------------------------------------------------ |
| `name`           | yes      | string       | Display name as it appears on the project's own site.                          |
| `slug`           | yes      | string       | Kebab-case; must match the folder name.                                        |
| `type`           | yes      | enum         | `application` \| `library` \| `wrapper` \| `example`. Must match bucket.      |
| `category`       | yes      | string       | Subfolder name under the bucket.                                               |
| `tagline`        | yes      | string       | One-line summary, <= 120 chars.                                                |
| `description`    | yes      | string       | Short paragraph; long-form prose goes in `README.md`.                          |
| `software-type`  | yes      | enum         | One of the values in `_taxonomy.yaml -> software-types`.                        |
| `license`        | yes      | string       | SPDX identifier preferred (e.g. `LGPL-2.1-only`, `MIT`, `Apache-2.0`).         |
| `homepage`       | yes      | URL          | Canonical project page.                                                        |
| `repository`     | no       | URL          | Public source repository, if any.                                              |
| `documentation`  | no       | URL          | User documentation entry point.                                                |
| `industries`     | yes      | list[string] | One or more values from `_taxonomy.yaml -> industries`.                         |
| `scopes`         | yes      | list[string] | One or more values from `_taxonomy.yaml -> scopes`.                             |
| `languages`      | yes      | list[string] | Programming languages the project ships in / consumes.                         |
| `platforms`      | yes      | list[enum]   | Subset of `Windows`, `Linux`, `macOS`, `Web`, `iOS`, `Android`.                |
| `status`         | yes      | enum         | `active` \| `inactive` \| `archived`.                                          |
| `source`         | yes      | enum         | Provenance of the entry - see `_taxonomy.yaml -> sources`. One of `occt-team`, `maintainer-confirmed`. No path exists for unsolicited third-party listings. |
| `added`          | yes      | date         | ISO `YYYY-MM-DD` of first inclusion.                                           |
| `logo`           | no       | path         | Filename relative to the project folder.                                       |

## Taxonomy

Allowed values for `industries`, `scopes`, `software-type`, and `license` are
defined in [`_taxonomy.yaml`](_taxonomy.yaml). If your project needs a value
that is not yet listed, add it to that file in the same PR.
