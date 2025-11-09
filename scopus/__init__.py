import os

import requests


SCOPUS_API_KEY = os.environ["SCOPUS_API_KEY"]


class ScopusDoc:
    def __init__(self, data: dict):
        self.data = data

    @property
    def doi(self) -> str:
        return self.data["prism:doi"]

    @property
    def scopus_id(self) -> str:
        return self.data["dc:identifier"].split(":")[-1]

    @property
    def url(self) -> str:
        return f"https://www.scopus.com/pages/publications/{self.scopus_id}"


def get_by_doi(doi: str) -> ScopusDoc | None:
    """
    Fetch a Scopus document by its DOI using the Elsevier Scopus Search API.

    Parameters:
        doi (str): The DOI of the document to look up.

    Returns:
        ScopusDoc | None: A ScopusDoc instance if exactly one document
        matches the DOI; otherwise None.

    Raises:
        RuntimeError: If the API request fails or returns a non‑200 status.
    """

    url = f"https://api.elsevier.com/content/search/scopus?query=DOI({doi})"

    headers = {"Accept": "application/json", "X-ELS-APIKey": SCOPUS_API_KEY}
    response = requests.get(url, headers=headers)

    if response.status_code == 200:
        data = response.json()
        if int(data["search-results"]["opensearch:totalResults"]) == 1:
            entry =  ScopusDoc(data["search-results"]["entry"][0])
            assert entry.doi.lower() == doi.lower()
            return entry
        else:
            return None
    else:
        raise RuntimeError(f"Error: {response.status_code}, {response.text}")
