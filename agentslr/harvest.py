"""Article retrieval (harvest) agent.

Searches PubMed via Entrez API and retrieves article metadata.
Supports mock mode for testing.
"""

import json
from typing import Callable, List, Optional
from .schemas import Article
from .config import PathogenConfig


class HarvestAgent:
    """Retrieves articles from PubMed based on search queries."""

    def __init__(self, fetch_fn: Optional[Callable] = None):
        """Initialize harvest agent.

        Args:
            fetch_fn: Custom fetch function for testing.
                If None, uses PubMed Entrez API.
        """
        self._fetch_fn = fetch_fn

    def search(self, config: PathogenConfig) -> List[Article]:
        """Search for articles matching the pathogen configuration.

        Args:
            config: Pathogen-specific search configuration.

        Returns:
            List of retrieved Article objects.
        """
        if self._fetch_fn:
            return self._fetch_fn(config.search_query, config.max_articles)
        return self._search_pubmed(config.search_query, config.max_articles)

    def _search_pubmed(self, query: str, max_results: int) -> List[Article]:
        """Search PubMed via Entrez API."""
        try:
            from Bio import Entrez
            Entrez.email = "agentslr@example.com"

            handle = Entrez.esearch(db="pubmed", term=query, retmax=max_results)
            results = Entrez.read(handle)
            handle.close()

            pmids = results["IdList"]
            if not pmids:
                return []

            handle = Entrez.efetch(db="pubmed", id=pmids, rettype="xml")
            records = Entrez.read(handle)
            handle.close()

            articles = []
            for record in records.get("PubmedArticle", []):
                article = self._parse_pubmed_record(record)
                if article:
                    articles.append(article)

            return articles[:max_results]

        except ImportError:
            raise RuntimeError(
                "biopython required for PubMed search. "
                "Install with: pip install biopython"
            )

    def _parse_pubmed_record(self, record: dict) -> Optional[Article]:
        """Parse a PubMed XML record into an Article."""
        try:
            medline = record.get("MedlineCitation", {})
            article_data = medline.get("Article", {})

            pmid = str(medline.get("PMID", ""))
            title = str(article_data.get("ArticleTitle", ""))

            abstract_parts = article_data.get("Abstract", {}).get("AbstractText", [])
            abstract = " ".join(str(p) for p in abstract_parts)

            authors = []
            for author in article_data.get("AuthorList", []):
                last = author.get("LastName", "")
                first = author.get("ForeName", "")
                if last:
                    authors.append(f"{last} {first}".strip())

            journal = str(article_data.get("Journal", {}).get("Title", ""))

            year = 0
            pub_date = article_data.get("Journal", {}).get("JournalIssue", {}).get("PubDate", {})
            if "Year" in pub_date:
                try:
                    year = int(pub_date["Year"])
                except (ValueError, TypeError):
                    pass

            return Article(
                pmid=pmid, title=title, authors=authors,
                abstract=abstract, journal=journal, year=year,
            )
        except Exception:
            return None


def create_mock_articles(pathogen: str, count: int = 10) -> List[Article]:
    """Create mock articles for testing."""
    articles = []
    for i in range(count):
        articles.append(Article(
            pmid=f"PM{i:06d}",
            title=f"Epidemiology of {pathogen} in sub-Saharan Africa: study {i+1}",
            authors=[f"Author{j}" for j in range(3)],
            abstract=(
                f"Background: {pathogen.capitalize()} remains a significant public health "
                f"threat. Methods: We conducted a retrospective cohort study of {100+i*10} "
                f"confirmed cases. Results: The case fatality rate was {20+i}%. The mean "
                f"incubation period was {5+i} days. Conclusions: Enhanced surveillance "
                f"is needed for {pathogen} control."
            ),
            journal="Lancet Infectious Diseases",
            year=2020 + (i % 6),
            doi=f"10.1234/test.{i:04d}",
        ))
    return articles
