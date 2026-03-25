"""End-to-end AgentSLR pipeline orchestrator.

Runs the complete PRISMA-compliant systematic review workflow:
Harvest -> Screen (abstract) -> Screen (fulltext) -> Extract -> Assess -> Synthesize
"""

import json
import os
import time
from typing import Callable, List, Optional

from .config import PipelineConfig, PathogenConfig
from .agents import LLMClient
from .harvest import HarvestAgent, create_mock_articles
from .screening import ScreeningAgent
from .extraction import ExtractionAgent
from .quality import QualityAgent
from .synthesis import SynthesisAgent
from .schemas import Article, ScreeningDecision, SynthesisReport
from .prisma import PRISMAFlow


class AgentSLRPipeline:
    """Complete AgentSLR pipeline for automated systematic reviews."""

    def __init__(
        self,
        config: PipelineConfig,
        mock_llm_fn: Optional[Callable] = None,
        mock_harvest_fn: Optional[Callable] = None,
    ):
        self.config = config
        self.client = LLMClient(config.llm, mock_fn=mock_llm_fn)
        self.harvest_agent = HarvestAgent(fetch_fn=mock_harvest_fn)
        self.screening_agent = ScreeningAgent(self.client, config.pathogen)
        self.extraction_agent = ExtractionAgent(self.client, config.pathogen)
        self.quality_agent = QualityAgent(self.client)
        self.synthesis_agent = SynthesisAgent(self.client)
        self.prisma = PRISMAFlow()

    def run(self, research_question: str = "") -> SynthesisReport:
        """Run the complete systematic review pipeline.

        Args:
            research_question: Research question for the review.

        Returns:
            SynthesisReport with all findings.
        """
        if not research_question:
            research_question = (
                f"What are the key epidemiological parameters of "
                f"{self.config.pathogen.name}?"
            )

        print(f"Starting AgentSLR for: {self.config.pathogen.name}")
        print(f"Question: {research_question}")
        t0 = time.time()

        # Stage 1: Harvest
        print("\n[1/5] Harvesting articles...")
        articles = self.harvest_agent.search(self.config.pathogen)
        self.prisma.update_identification(len(articles))
        print(f"  Retrieved: {len(articles)} articles")

        # Stage 2: Abstract screening
        print("\n[2/5] Abstract screening...")
        abstract_results = self.screening_agent.screen_batch(articles, "abstract")
        included_abstracts = [
            (article, result)
            for article, result in zip(articles, abstract_results)
            if result.decision == ScreeningDecision.INCLUDE
        ]
        excluded_count = len(articles) - len(included_abstracts)
        self.prisma.update_abstract_screening(excluded_count)
        print(f"  Included: {len(included_abstracts)}, Excluded: {excluded_count}")

        # Stage 3: Full-text screening
        print("\n[3/5] Full-text screening...")
        ft_articles = [a for a, _ in included_abstracts]
        fulltext_results = self.screening_agent.screen_batch(ft_articles, "fulltext")
        included_fulltext = [
            article
            for article, result in zip(ft_articles, fulltext_results)
            if result.decision == ScreeningDecision.INCLUDE
        ]
        ft_excluded = len(ft_articles) - len(included_fulltext)
        self.prisma.update_fulltext_screening(ft_excluded)
        print(f"  Included: {len(included_fulltext)}, Excluded: {ft_excluded}")

        # Stage 4: Data extraction
        print("\n[4/5] Extracting data...")
        extractions = self.extraction_agent.extract_batch(included_fulltext)
        print(f"  Extracted from {len(extractions)} studies")

        # Stage 5: Quality assessment
        print("\n[4.5/5] Quality assessment...")
        designs = [e.study_design for e in extractions]
        quality = self.quality_agent.assess_batch(included_fulltext, designs)
        print(f"  Assessed {len(quality)} studies")

        # Stage 6: Synthesis
        print("\n[5/5] Synthesizing report...")
        report = self.synthesis_agent.synthesize(
            self.config.pathogen.name, research_question,
            extractions, quality,
            total_retrieved=len(articles),
            total_screened=len(articles),
        )

        elapsed = time.time() - t0
        print(f"\nPipeline complete in {elapsed:.1f}s")
        print(f"PRISMA: {len(articles)} -> {len(included_abstracts)} -> "
              f"{len(included_fulltext)} included")

        return report

    def get_prisma_flow(self) -> PRISMAFlow:
        return self.prisma

    def save_results(self, report: SynthesisReport, output_dir: str):
        """Save pipeline results to disk."""
        os.makedirs(output_dir, exist_ok=True)

        with open(os.path.join(output_dir, "report.json"), "w") as f:
            f.write(report.to_json())

        with open(os.path.join(output_dir, "prisma.txt"), "w") as f:
            f.write(self.prisma.to_text())

        print(f"Results saved to {output_dir}/")
