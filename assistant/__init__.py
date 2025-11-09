import asyncio
import csv

from agents import Agent, Runner, function_tool
from pydantic import BaseModel

from crossref import find_doi_by_title
from scopus import get_by_doi


class ReferenceLookupResult(BaseModel):
    doi: str | None
    success: bool
    comment: str | None


@function_tool
def find_doi_by_title_tool(title: str) -> dict:
    it = find_doi_by_title(title)
    return {
            "DOI": it.get("DOI"),
            "title": " ".join(it.get("title", [])).strip() if it.get("title") else None,
            "issued": it.get("issued"),
            "container_title": " ".join(it.get("container-title", [])).strip() if it.get("container-title") else None,
            "type": it.get("type"),
            "score": it.get("score")
        }


agent = Agent(
    name="Crossref search",
    instructions="Find DOI from a title or partial citation using Crossref. If the user gives any reference-like string, you must call this tool. Search by the paper/document title only. Do not search by a conference name or journal name.",
    tools=[find_doi_by_title_tool],
    output_type=ReferenceLookupResult
)


async def main():
    results = []
    with open("references.txt") as f:
        for reference in f:
            print(f"Looking for {reference.strip()}...")
            result = await Runner.run(agent, input=reference.strip())
            doi = result.final_output.doi
            comment = result.final_output.comment
            print(f"Result: {doi}, {comment}")
            scopus_url = ""
            doi_url = ""
            if doi:
                doi_url = f"https://doi.org/{doi}"
                if scopus_doc := get_by_doi(doi):
                    scopus_url = scopus_doc.url
            results.append((reference.strip(), doi_url, scopus_url, comment))

    with open("results.csv", "w") as csvfile:
        csv.writer(csvfile).writerows(results)


if __name__ == "__main__":
    asyncio.run(main())
