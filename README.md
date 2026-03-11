# ncitevs

A Python client and CLI for the [NCI EVS REST API](https://api-evsrest.nci.nih.gov/swagger-ui/index.html), providing access to the NCI Thesaurus and other terminologies maintained by the NCI Enterprise Vocabulary Services.

## Installation

Requires Python 3.10+.

```bash
cd ncitevs
uv sync
```

Or install with pip:

```bash
pip install -e ncitevs/
```

## Quick start

### Command line

Look up definitions:

```
$ ncitevs define "Kidney" --type match

4 total results (showing 3)

C12415  Kidney
  [UBERON] A paired organ of the urinary tract which has the production of urine
    as its primary function.
  [NCI-GLOSS] One of a pair of organs in the abdomen. Kidneys remove waste from
    the blood (as urine), produce erythropoietin (a substance that stimulates
    red blood cell production), and play a role in blood pressure regulation.
  [NCI] One of the two bean-shaped organs located on each side of the spine in
    the retroperitoneum. The right kidney is located below the liver and the
    left kidney below the diaphragm. The kidneys filter and secrete metabolic
    products and minerals from the blood, thus maintaining homeostasis.
  aka: KIDNEY, Kidneys, Urinary System, Kidney
```

Search and get full JSON:

```bash
ncitevs search melanoma --type match --page-size 5
ncitevs search melanoma -i summary | jq '.concepts[].name'
```

Get a concept by code:

```bash
ncitevs concept C3224
ncitevs concept C3224 -i full
ncitevs concept C3224 C12392 C12415    # multiple codes
```

Navigate the hierarchy:

```bash
ncitevs parents C3224
ncitevs children C3224
ncitevs descendants C3224 --max-level 2
ncitevs paths-to-root C3224
ncitevs roots
```

### Python API

```python
from ncitevs import EVSClient

evs = EVSClient()

# Search
results = evs.search("melanoma", type="match", page_size=5)
for c in results["concepts"]:
    print(c["code"], c["name"])

# Get a concept
concept = evs.get_concept("C3224", include="full")
for d in concept["definitions"]:
    print(f"[{d['source']}] {d['definition']}")

# Hierarchy
parents = evs.get_parents("C3224")
children = evs.get_children("C3224")
paths = evs.get_paths_to_root("C3224")

# Context manager
with EVSClient(terminology="ncit") as evs:
    evs.search("liver", type="phrase")
```

## CLI reference

### Global options

```
--base-url TEXT         API base URL [default: https://api-evsrest.nci.nih.gov/api/v1]
-t, --terminology TEXT  Terminology to query [default: ncit]
--timeout FLOAT         HTTP timeout in seconds [default: 30.0]
```

The base URL can also be set via the `EVS_API_URL` environment variable.

### Commands

#### define

Human-readable concept search with formatted definitions.

```bash
ncitevs define melanoma                     # substring search (default)
ncitevs define "Malignant Melanoma" --type match   # exact match
ncitevs define lung --type startsWith       # starts with "lung"
ncitevs define "heart valve" --type phrase   # whole-word phrase
ncitevs define "lung broncial" --type fuzzy  # typo-tolerant
ncitevs define melanoma --json              # raw JSON output
ncitevs define melanoma --page-size 20      # more results
```

#### search

Full JSON search, suitable for piping to `jq` or other tools.

```bash
ncitevs search melanoma
ncitevs search melanoma --type match -i minimal
ncitevs search melanoma --concept-status Retired_Concept
ncitevs search melanoma --definition-source NCI
ncitevs search melanoma --subset "CDISC SDTM Terminology"
ncitevs search XAV05295I5 --property FDA_UNII_Code
```

#### concept

Retrieve one or more concepts by NCI Thesaurus code.

```bash
ncitevs concept C3224                      # summary (default)
ncitevs concept C3224 -i full              # everything
ncitevs concept C3224 -i definitions,roles # specific parts
ncitevs concept C3224 C12392 C12415        # multiple codes
```

#### Hierarchy

```bash
ncitevs roots                              # root concepts
ncitevs parents C3224                      # direct parents
ncitevs children C3224                     # direct children
ncitevs descendants C3224 --max-level 2    # descendants to depth 2
ncitevs paths-to-root C3224                # all paths to root
ncitevs paths-from-root C3224              # all paths from root
ncitevs paths-to-ancestor C3224 C7058      # paths to a specific ancestor
ncitevs subtree C3224                      # subtree rooted at concept
```

#### Relationships

```bash
ncitevs associations C3224                 # concept associations
ncitevs roles C3224                        # concept roles
ncitevs maps C3224                         # mappings to other terminologies
ncitevs history C3224                      # concept change history
```

#### Subsets and mapsets

```bash
ncitevs subsets                            # list all subsets
ncitevs subset C116978                     # get a subset
ncitevs subset-members C157225             # members of a subset
ncitevs mapsets                            # list all mapsets
ncitevs mapset NCIt_Maps_To_ICDO3          # get a mapset
ncitevs mapset-mappings GO_to_NCIt_Mapping # mappings in a mapset
```

#### Metadata

```bash
ncitevs terminologies                      # available terminologies
ncitevs properties                         # all properties
ncitevs term-types                         # all term types
ncitevs synonym-sources                    # all synonym sources
ncitevs definition-sources                 # all definition sources
```

### The `--include` (`-i`) parameter

Controls how much data is returned per concept. Available on `search`, `concept`, and several other commands.

**Presets:**

| Value     | Returns |
|-----------|---------|
| `minimal` | code, name, terminology, version, leaf, active |
| `summary` | minimal + synonyms, definitions, properties |
| `full`    | everything except descendants and paths |

**Individual parts:** `associations`, `children`, `definitions`, `descendants`, `disjointWith`, `history`, `inverseAssociations`, `inverseRoles`, `maps`, `parents`, `paths`, `properties`, `roles`, `synonyms`

Combine with commas:

```bash
ncitevs concept C3224 -i summary,roles
ncitevs search liver -i definitions,maps
```

### Search types

| Type         | Behavior |
|--------------|----------|
| `contains`   | Substring match anywhere (default) |
| `match`      | Exact match on name or synonym |
| `startsWith` | Name/synonym starts with query |
| `phrase`     | Whole-word phrase match |
| `fuzzy`      | Approximate, typo-tolerant |
| `AND`        | All words must appear |
| `OR`         | Any word can appear |

## Python API reference

### `EVSClient`

```python
EVSClient(
    base_url="https://api-evsrest.nci.nih.gov/api/v1",
    terminology="ncit",
    timeout=30.0,
)
```

All methods return parsed JSON (dicts or lists of dicts).

| Method | Description |
|--------|-------------|
| `search(term, *, type, include, from_record, page_size, ...)` | Search concepts |
| `get_concept(code, *, include)` | Get concept by code |
| `get_concepts(codes, *, include)` | Get multiple concepts |
| `get_parents(code)` | Direct parents |
| `get_children(code)` | Direct children |
| `get_descendants(code, *, from_record, page_size, max_level)` | Descendants |
| `get_roots(*, include)` | Root concepts |
| `get_paths_to_root(code, *, include)` | Paths to root |
| `get_paths_from_root(code, *, include)` | Paths from root |
| `get_paths_to_ancestor(code, ancestor_code, *, include)` | Paths to ancestor |
| `get_subtree(code, *, limit)` | Subtree |
| `get_subtree_children(code, *, limit)` | Subtree children |
| `get_associations(code)` | Associations |
| `get_inverse_associations(code)` | Inverse associations |
| `get_roles(code)` | Roles |
| `get_inverse_roles(code)` | Inverse roles |
| `get_maps(code)` | Maps to other terminologies |
| `get_history(code)` | Change history |
| `get_subsets(*, include)` | List subsets |
| `get_subset(code, *, include)` | Get subset |
| `get_subset_members(code, *, from_record, page_size, include)` | Subset members |
| `get_mapsets(*, include)` | List mapsets |
| `get_mapset(code, *, include)` | Get mapset |
| `get_mapset_mappings(code, *, from_record, page_size)` | Mapset mappings |
| `get_terminologies(*, latest, tag)` | List terminologies |
| `get_properties(*, include)` | List properties |
| `get_property(code_or_label, *, include)` | Get property |
| `get_roles_metadata(*, include)` | List role types |
| `get_associations_metadata(*, include)` | List association types |
| `get_term_types()` | List term types |
| `get_definition_sources()` | List definition sources |
| `get_synonym_sources()` | List synonym sources |
| `get_synonym_types(*, include)` | List synonym types |
| `get_definition_types(*, include)` | List definition types |

## About

This package wraps the [NCI EVS REST API](https://api-evsrest.nci.nih.gov/swagger-ui/index.html). No API key is required. The API provides access to the NCI Thesaurus (NCIt) and [other terminologies](https://github.com/NCIEVS/evsrestapi-client-SDK/blob/master/doc/TERMINOLOGIES.md) maintained by the NCI Enterprise Vocabulary Services.

Built with [httpx](https://www.python-httpx.org/) and [click](https://click.palletsprojects.com/).
