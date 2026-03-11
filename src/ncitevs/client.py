"""NCI EVS REST API client."""

from __future__ import annotations

from typing import Any

import httpx

DEFAULT_BASE_URL = "https://api-evsrest.nci.nih.gov/api/v1"
DEFAULT_TERMINOLOGY = "ncit"


class EVSClient:
    """Thin wrapper around the NCI EVS REST API.

    Usage::

        from ncitevs import EVSClient

        evs = EVSClient()
        concept = evs.get_concept("C3224")
        results = evs.search("melanoma")
    """

    def __init__(
        self,
        *,
        base_url: str = DEFAULT_BASE_URL,
        terminology: str = DEFAULT_TERMINOLOGY,
        timeout: float = 30.0,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.terminology = terminology
        self._http = httpx.Client(base_url=self.base_url, timeout=timeout)

    def close(self) -> None:
        self._http.close()

    def __enter__(self) -> EVSClient:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    # -- internal -----------------------------------------------------------

    def _get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        resp = self._http.get(path, params=_clean(params))
        resp.raise_for_status()
        return resp.json()

    # -- terminologies ------------------------------------------------------

    def get_terminologies(self, *, latest: bool = True, tag: str | None = None) -> list[dict]:
        return self._get("/metadata/terminologies", {"latest": latest, "tag": tag})

    # -- concepts -----------------------------------------------------------

    def get_concept(self, code: str, *, include: str = "summary") -> dict:
        return self._get(f"/concept/{self.terminology}/{code}", {"include": include})

    def get_concepts(self, codes: list[str], *, include: str = "summary") -> list[dict]:
        return self._get(f"/concept/{self.terminology}", {"list": ",".join(codes), "include": include})

    def get_parents(self, code: str) -> list[dict]:
        return self._get(f"/concept/{self.terminology}/{code}/parents")

    def get_children(self, code: str) -> list[dict]:
        return self._get(f"/concept/{self.terminology}/{code}/children")

    def get_descendants(
        self,
        code: str,
        *,
        from_record: int = 0,
        page_size: int = 100,
        max_level: int | None = None,
    ) -> list[dict]:
        return self._get(
            f"/concept/{self.terminology}/{code}/descendants",
            {"fromRecord": from_record, "pageSize": page_size, "maxLevel": max_level},
        )

    def get_roots(self, *, include: str = "minimal") -> list[dict]:
        return self._get(f"/concept/{self.terminology}/roots", {"include": include})

    def get_paths_to_root(self, code: str, *, include: str = "minimal") -> list[list[dict]]:
        return self._get(f"/concept/{self.terminology}/{code}/pathsToRoot", {"include": include})

    def get_paths_from_root(self, code: str, *, include: str = "minimal") -> list[list[dict]]:
        return self._get(f"/concept/{self.terminology}/{code}/pathsFromRoot", {"include": include})

    def get_paths_to_ancestor(
        self, code: str, ancestor_code: str, *, include: str = "minimal"
    ) -> list[list[dict]]:
        return self._get(
            f"/concept/{self.terminology}/{code}/pathsToAncestor/{ancestor_code}",
            {"include": include},
        )

    def get_subtree(self, code: str, *, limit: int = 100) -> list[dict]:
        return self._get(f"/concept/{self.terminology}/{code}/subtree", {"limit": limit})

    def get_subtree_children(self, code: str, *, limit: int = 100) -> list[dict]:
        return self._get(f"/concept/{self.terminology}/{code}/subtree/children", {"limit": limit})

    def get_associations(self, code: str) -> list[dict]:
        return self._get(f"/concept/{self.terminology}/{code}/associations")

    def get_inverse_associations(self, code: str) -> list[dict]:
        return self._get(f"/concept/{self.terminology}/{code}/inverseAssociations")

    def get_roles(self, code: str) -> list[dict]:
        return self._get(f"/concept/{self.terminology}/{code}/roles")

    def get_inverse_roles(self, code: str) -> list[dict]:
        return self._get(f"/concept/{self.terminology}/{code}/inverseRoles")

    def get_maps(self, code: str) -> list[dict]:
        return self._get(f"/concept/{self.terminology}/{code}/maps")

    def get_history(self, code: str) -> list[dict]:
        return self._get(f"/concept/{self.terminology}/{code}/history")

    # -- search -------------------------------------------------------------

    def search(
        self,
        term: str,
        *,
        type: str | None = None,
        include: str = "minimal",
        from_record: int = 0,
        page_size: int = 25,
        concept_status: str | None = None,
        property: str | None = None,
        value: str | None = None,
        definition_source: str | None = None,
        definition_type: str | None = None,
        synonym_source: str | None = None,
        synonym_type: str | None = None,
        term_type: str | None = None,
        subset: str | None = None,
    ) -> dict:
        return self._get(
            "/concept/search",
            {
                "terminology": self.terminology,
                "term": term,
                "type": type,
                "include": include,
                "fromRecord": from_record,
                "pageSize": page_size,
                "conceptStatus": concept_status,
                "property": property,
                "value": value,
                "definitionSource": definition_source,
                "definitionType": definition_type,
                "synonymSource": synonym_source,
                "synonymType": synonym_type,
                "termType": term_type,
                "subset": subset,
            },
        )

    # -- subsets ------------------------------------------------------------

    def get_subsets(self, *, include: str = "minimal") -> list[dict]:
        return self._get(f"/subset/{self.terminology}", {"include": include})

    def get_subset(self, code: str, *, include: str = "summary") -> dict:
        return self._get(f"/subset/{self.terminology}/{code}", {"include": include})

    def get_subset_members(
        self,
        code: str,
        *,
        from_record: int = 0,
        page_size: int = 25,
        include: str = "minimal",
    ) -> list[dict]:
        return self._get(
            f"/subset/{self.terminology}/{code}/members",
            {"fromRecord": from_record, "pageSize": page_size, "include": include},
        )

    # -- mapsets ------------------------------------------------------------

    def get_mapsets(self, *, include: str = "minimal") -> list[dict]:
        return self._get("/mapset", {"include": include})

    def get_mapset(self, code: str, *, include: str = "summary") -> dict:
        return self._get(f"/mapset/{code}", {"include": include})

    def get_mapset_mappings(
        self,
        code: str,
        *,
        from_record: int = 0,
        page_size: int = 25,
    ) -> dict:
        return self._get(
            f"/mapset/{code}/maps",
            {"fromRecord": from_record, "pageSize": page_size},
        )

    # -- metadata -----------------------------------------------------------

    def get_properties(self, *, include: str = "minimal") -> list[dict]:
        return self._get(f"/metadata/{self.terminology}/properties", {"include": include})

    def get_property(self, code_or_label: str, *, include: str = "summary") -> dict:
        return self._get(
            f"/metadata/{self.terminology}/property/{code_or_label}", {"include": include}
        )

    def get_roles_metadata(self, *, include: str = "minimal") -> list[dict]:
        return self._get(f"/metadata/{self.terminology}/roles", {"include": include})

    def get_associations_metadata(self, *, include: str = "minimal") -> list[dict]:
        return self._get(f"/metadata/{self.terminology}/associations", {"include": include})

    def get_term_types(self) -> list[dict]:
        return self._get(f"/metadata/{self.terminology}/termTypes")

    def get_definition_sources(self) -> list[dict]:
        return self._get(f"/metadata/{self.terminology}/definitionSources")

    def get_synonym_sources(self) -> list[dict]:
        return self._get(f"/metadata/{self.terminology}/synonymSources")

    def get_synonym_types(self, *, include: str = "minimal") -> list[dict]:
        return self._get(f"/metadata/{self.terminology}/synonymTypes", {"include": include})

    def get_definition_types(self, *, include: str = "minimal") -> list[dict]:
        return self._get(f"/metadata/{self.terminology}/definitionTypes", {"include": include})


def _clean(params: dict[str, Any] | None) -> dict[str, Any] | None:
    """Remove None values from params dict."""
    if params is None:
        return None
    return {k: v for k, v in params.items() if v is not None}
