from typing import Literal

from pydantic import BaseModel, Field


class PlannerOutput(BaseModel):
    """Planner Agent: decides what the rest of the pipeline should focus on."""

    execution_plan: list[str] = Field(
        description="Ordered list of steps the pipeline should take to analyze this scenario"
    )
    focus_areas: list[str] = Field(
        description="Business areas most affected by this scenario (e.g. 'inventory', 'revenue')"
    )
    data_requirements: list[str] = Field(
        description="What operational data is needed to analyze this scenario accurately"
    )
    reasoning: str = Field(description="Brief explanation of the plan")


class DataIntelligenceOutput(BaseModel):
    """Data Intelligence Agent: interprets the operational KPIs relevant to this scenario."""

    operational_snapshot: str = Field(
        description="Plain-language summary of current operational state relevant to this scenario"
    )
    key_metrics: list[str] = Field(
        description="The specific metrics/numbers most relevant to evaluating this scenario"
    )
    data_quality_note: str = Field(
        description="Any caveats about data completeness or reliability for this analysis"
    )


class KnowledgeOutput(BaseModel):
    """Knowledge Agent: RAG retrieval over SOPs/policies/contracts/reports."""

    has_relevant_documents: bool = Field(
        description="Whether any relevant documents were found in the knowledge base"
    )
    relevant_policies: list[str] = Field(
        default_factory=list, description="Summarized relevant policy/SOP guidance found, if any"
    )
    citations: list[str] = Field(
        default_factory=list, description="Source document titles cited, if any"
    )
    retrieval_summary: str = Field(
        description="Summary of what was or wasn't found in the knowledge base for this scenario"
    )


class SimulationOutput(BaseModel):
    """Simulation Agent: runs the actual predictive business simulation."""

    projected_outcome: str = Field(description="Plain-language description of the projected outcome")
    revenue_impact_estimate: float = Field(description="Estimated revenue impact in currency units, negative if a loss")
    cost_impact_estimate: float = Field(description="Estimated cost impact in currency units, negative if a saving")
    timeline_days: int = Field(description="Estimated number of days for this scenario to play out")
    assumptions: list[str] = Field(description="Key assumptions made in this simulation")


class RiskAssessmentOutput(BaseModel):
    """Risk Assessment Agent: quantifies business risk."""

    risk_score: float = Field(ge=0, le=100, description="Overall risk score from 0 (none) to 100 (critical)")
    risk_level: Literal["low", "medium", "high", "critical"]
    key_risks: list[str] = Field(description="The specific risks identified")
    dependencies: list[str] = Field(description="What this risk depends on / is coupled to")
    confidence: float = Field(ge=0, le=100, description="Confidence in this risk assessment, 0-100")


class OptimizationOutput(BaseModel):
    """Optimization Agent: suggests concrete improvements."""

    recommendations: list[str] = Field(description="Prioritized, concrete recommendations")
    cost_reduction_ideas: list[str] = Field(default_factory=list)
    resource_optimization_ideas: list[str] = Field(default_factory=list)
    timeline_optimization_ideas: list[str] = Field(default_factory=list)
    priority: Literal["low", "medium", "high"]


class ExecutiveReportOutput(BaseModel):
    """Executive Report Agent: synthesizes everything into the final simulation record."""

    executive_summary: str = Field(description="2-4 sentence executive summary of the whole analysis")
    business_impact_summary: str = Field(description="Detailed business impact narrative")
    overall_risk_score: float = Field(ge=0, le=100)
    operational_health: float = Field(ge=0, le=100, description="Projected operational health score, 0-100")
    revenue_impact: float = Field(description="Final synthesized revenue impact estimate")
    cost_impact: float = Field(description="Final synthesized cost impact estimate")
    top_recommendations: list[str] = Field(description="The top 3-5 recommendations for executives")
    confidence: float = Field(ge=0, le=100, description="Overall confidence in this report, 0-100")
