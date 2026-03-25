"""AgentSLR: Automating Systematic Literature Reviews with Agentic AI.

Unofficial implementation of AgentSLR (arXiv:2603.22327).
"""

from .config import PipelineConfig, PathogenConfig, LLMConfig, WHO_PRIORITY_PATHOGENS
from .schemas import Article, ScreeningResult, ExtractionResult, QualityAssessment, SynthesisReport
from .agents import LLMClient, BaseAgent
from .harvest import HarvestAgent, create_mock_articles
from .screening import ScreeningAgent
from .extraction import ExtractionAgent
from .quality import QualityAgent
from .synthesis import SynthesisAgent
from .prisma import PRISMAFlow
from .evaluation import precision_recall_f1, cohens_kappa, extraction_f1
from .pipeline import AgentSLRPipeline

__version__ = "0.1.0"
