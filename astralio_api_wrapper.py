"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                    ASTRALIO v2.1 - FASTAPI WRAPPER                           ║
║              Production-Ready REST API for Lovable Deployment                ║
║                                                                              ║
║  This FastAPI wrapper exposes the ASTRALIO v2.1 Evaluation Engine as a      ║
║  complete REST API with full documentation, error handling, and CORS        ║
║  support for seamless integration with Lovable and other frontends.         ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, validator
from typing import Dict, List, Optional, Any
from datetime import datetime
import json
import logging
from enum import Enum

# Import the ASTRALIO v2.1 system
from ASTRALIO_v2_1_ENHANCED_SYSTEM import (
    ASTRALIOv21EvaluationEngine,
    CompanyArchetype,
    PatternMatcher,
    ScoringWeights,
    BenchmarkingEngine,
    FinancialModelingEngine,
    FounderProfile,
    ValidationAnalyzer,
    CompetitiveIntelligenceEngine,
    ActionPlanGenerator,
    ENHANCED_COMPANY_DATABASE,
)

# ============================================================================
# LOGGING SETUP
# ============================================================================

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============================================================================
# PYDANTIC MODELS (Request/Response Schemas)
# ============================================================================

class ProductTypeEnum(str, Enum):
    """Supported product types"""
    B2B_SAAS = "b2b_saas"
    CONSUMER_AI = "consumer_ai"
    CREATIVE_VISUAL = "creative_visual"
    API_FIRST = "api_first"


class StageEnum(str, Enum):
    """Product development stages"""
    IDEA = "idea"
    MVP = "mvp"
    BETA = "beta"
    LAUNCHED = "launched"


class MarketConditionEnum(str, Enum):
    """Market conditions"""
    BULL_MARKET = "bull_market"
    BEAR_MARKET = "bear_market"
    CROWDED = "crowded"
    EMERGING = "emerging"
    NORMAL = "normal"


class NetworkStrengthEnum(str, Enum):
    """Founder network strength"""
    WEAK = "weak"
    MODERATE = "moderate"
    STRONG = "strong"


class AudienceTypeEnum(str, Enum):
    """Validation audience type"""
    TARGET = "target"
    MIXED = "mixed"
    WRONG = "wrong"


class QuestionTypeEnum(str, Enum):
    """Validation question type"""
    PROBLEM_FOCUSED = "problem_focused"
    MIXED = "mixed"
    SOLUTION_FOCUSED = "solution_focused"


class SampleDiversityEnum(str, Enum):
    """Sample diversity level"""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


# ============================================================================
# REQUEST MODELS
# ============================================================================

class MetricsRequest(BaseModel):
    """User metrics for benchmarking"""
    cac: float = Field(..., description="Customer Acquisition Cost", ge=0)
    ltv: float = Field(..., description="Lifetime Value", ge=0)
    churn_rate: float = Field(..., description="Monthly churn rate", ge=0, le=1)
    conversion_rate: float = Field(..., description="Free-to-paid conversion rate", ge=0, le=1)
    time_to_pmf_months: Optional[int] = Field(None, description="Months to PMF", ge=0)


class FinancialDataRequest(BaseModel):
    """Financial data for modeling"""
    initial_mrr: float = Field(..., description="Initial Monthly Recurring Revenue", ge=0)
    monthly_growth_rate: float = Field(..., description="Monthly growth rate", ge=-1, le=1)
    churn_rate: float = Field(..., description="Monthly churn rate", ge=0, le=1)
    ltv_to_cac_ratio: float = Field(..., description="LTV to CAC ratio", ge=0)
    runway_months: float = Field(..., description="Current runway in months", ge=0)


class FounderDataRequest(BaseModel):
    """Founder profile data"""
    founder_type: str = Field(..., description="first_time, serial, or domain_expert")
    has_domain_expertise: bool = Field(default=False)
    is_technical: bool = Field(default=False)
    has_prior_exits: bool = Field(default=False)
    network_strength: NetworkStrengthEnum = Field(default=NetworkStrengthEnum.WEAK)
    has_cofounder: bool = Field(default=False)
    cofounder_complementary: bool = Field(default=False)
    has_fundraising_experience: bool = Field(default=False)
    has_sales_experience: bool = Field(default=False)
    has_product_experience: bool = Field(default=False)


class ValidationDataRequest(BaseModel):
    """Validation quality data"""
    interview_count: int = Field(default=0, description="Number of interviews", ge=0)
    interview_duration_minutes: int = Field(default=30, description="Average interview duration", ge=0)
    audience_type: AudienceTypeEnum = Field(default=AudienceTypeEnum.MIXED)
    question_type: QuestionTypeEnum = Field(default=QuestionTypeEnum.MIXED)
    sample_diversity: SampleDiversityEnum = Field(default=SampleDiversityEnum.LOW)
    product_changes_made: int = Field(default=0, description="Product changes made based on feedback", ge=0)
    market_size_estimate: int = Field(default=0, description="TAM estimate", ge=0)


class ProductEvaluationRequest(BaseModel):
    """Complete product evaluation request"""
    name: str = Field(..., description="Product name", min_length=1, max_length=200)
    product_type: ProductTypeEnum = Field(..., description="Type of product")
    stage: StageEnum = Field(..., description="Development stage")
    market_condition: MarketConditionEnum = Field(default=MarketConditionEnum.NORMAL)
    
    # Optional detailed data
    metrics: Optional[MetricsRequest] = None
    financial_data: Optional[FinancialDataRequest] = None
    founder_data: Optional[FounderDataRequest] = None
    validation_data: Optional[ValidationDataRequest] = None
    weaknesses: Optional[List[str]] = Field(default=None, description="Known weaknesses to address")


class QuickEvaluationRequest(BaseModel):
    """Quick evaluation with minimal data"""
    name: str = Field(..., description="Product name")
    product_type: ProductTypeEnum = Field(..., description="Type of product")
    stage: StageEnum = Field(..., description="Development stage")


# ============================================================================
# RESPONSE MODELS
# ============================================================================

class CompanyPatternResponse(BaseModel):
    """Company pattern matching results"""
    archetype: str
    matching_companies: List[str]
    industry_benchmarks: Dict[str, float]


class AdaptiveWeightsResponse(BaseModel):
    """Adaptive scoring weights"""
    product_type: str
    stage: str
    market_condition: str
    weights: Dict[str, float]


class BenchmarkComparisonResponse(BaseModel):
    """Single benchmark comparison"""
    metric: str
    user_value: float
    industry_median: float
    industry_range: Dict[str, float]
    percentile: float
    assessment: str
    recommendation: str


class FinancialProjectionResponse(BaseModel):
    """Single month financial projection"""
    month: int
    mrr: float
    arr: float
    cumulative_revenue: float
    is_profitable: bool


class FinancialModelingResponse(BaseModel):
    """Financial modeling results"""
    projections_24_months: List[FinancialProjectionResponse]
    sustainability_assessment: str
    runway_status: str


class FounderProfileResponse(BaseModel):
    """Founder profile analysis"""
    success_probability: float
    assessment: str
    skill_gaps: List[str]


class ValidationQualityResponse(BaseModel):
    """Validation quality assessment"""
    audience_correctness: float
    question_quality: float
    sample_size_adequacy: float
    diversity: float
    depth: float
    action_taken: float
    overall_score: float
    assessment: str
    recommendations: List[str]


class CompetitorAnalysisResponse(BaseModel):
    """Single competitor analysis"""
    competitor_name: str
    market_position: str
    strengths: List[str]
    weaknesses: List[str]
    threat_level: str
    growth_trajectory: str


class ActionPlanResponse(BaseModel):
    """Action plan phase"""
    phase: str
    actions: List[Dict[str, Any]]
    contingencies: Dict[str, str]
    resources_needed: List[str]
    success_criteria: str


class ProductEvaluationResponse(BaseModel):
    """Complete evaluation response"""
    timestamp: str
    product_name: str
    company_patterns: CompanyPatternResponse
    adaptive_weights: AdaptiveWeightsResponse
    competitive_benchmarking: Optional[Dict[str, BenchmarkComparisonResponse]] = None
    financial_modeling: Optional[FinancialModelingResponse] = None
    founder_profile: Optional[FounderProfileResponse] = None
    validation_quality: Optional[ValidationQualityResponse] = None
    competitive_intelligence: Optional[List[CompetitorAnalysisResponse]] = None
    action_plans: Dict[str, ActionPlanResponse]


class HealthCheckResponse(BaseModel):
    """Health check response"""
    status: str
    version: str
    timestamp: str
    components: Dict[str, str]


class CompanyDatabaseResponse(BaseModel):
    """Company database response"""
    total_companies: int
    companies: List[Dict[str, Any]]
    archetypes: List[str]


# ============================================================================
# FASTAPI APPLICATION
# ============================================================================

app = FastAPI(
    title="ASTRALIO v2.1 - AI Evaluation Engine API",
    description="Strategic advisor for AI founders. Comprehensive product and founder evaluation with benchmarking, financial modeling, and personalized action plans.",
    version="2.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# ============================================================================
# CORS MIDDLEWARE
# ============================================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for Lovable
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# INITIALIZE EVALUATION ENGINE
# ============================================================================

try:
    engine = ASTRALIOv21EvaluationEngine()
    logger.info("✅ ASTRALIO v2.1 Evaluation Engine initialized successfully")
except Exception as e:
    logger.error(f"❌ Failed to initialize evaluation engine: {str(e)}")
    raise

# ============================================================================
# HEALTH & STATUS ENDPOINTS
# ============================================================================

@app.get("/health", response_model=HealthCheckResponse)
async def health_check():
    """
    Health check endpoint to verify API is running and all components are operational.
    
    Returns:
        HealthCheckResponse: Status of API and all components
    """
    return HealthCheckResponse(
        status="healthy",
        version="2.1.0",
        timestamp=datetime.now().isoformat(),
        components={
            "database": "operational",
            "pattern_matcher": "operational",
            "scoring_framework": "operational",
            "benchmarking": "operational",
            "financial_modeling": "operational",
            "founder_analysis": "operational",
            "validation_analyzer": "operational",
            "competitive_intelligence": "operational",
            "action_plans": "operational",
        }
    )


@app.get("/status")
async def status():
    """Get detailed API status"""
    return {
        "status": "running",
        "version": "2.1.0",
        "timestamp": datetime.now().isoformat(),
        "companies_in_database": len(ENHANCED_COMPANY_DATABASE),
        "supported_product_types": [e.value for e in ProductTypeEnum],
        "supported_stages": [e.value for e in StageEnum],
    }


# ============================================================================
# DATABASE ENDPOINTS
# ============================================================================

@app.get("/database/companies", response_model=CompanyDatabaseResponse)
async def get_companies():
    """
    Get all companies in the evaluation database.
    
    Returns:
        CompanyDatabaseResponse: List of all companies with metadata
    """
    companies_list = []
    for company_name, company_data in ENHANCED_COMPANY_DATABASE.items():
        companies_list.append({
            "name": company_data.name,
            "founded_year": company_data.founded_year,
            "archetype": company_data.archetype.value,
            "revenue_arr": company_data.revenue_arr,
            "users": company_data.users,
            "market_share_percent": company_data.market_share_percent,
            "trend": company_data.trend,
        })
    
    archetypes = list(set([c.archetype.value for c in ENHANCED_COMPANY_DATABASE.values()]))
    
    return CompanyDatabaseResponse(
        total_companies=len(ENHANCED_COMPANY_DATABASE),
        companies=companies_list,
        archetypes=archetypes
    )


@app.get("/database/companies/{company_name}")
async def get_company(company_name: str):
    """
    Get detailed information about a specific company.
    
    Args:
        company_name: Name of the company
        
    Returns:
        Detailed company data
    """
    if company_name not in ENHANCED_COMPANY_DATABASE:
        raise HTTPException(
            status_code=404,
            detail=f"Company '{company_name}' not found in database"
        )
    
    company = ENHANCED_COMPANY_DATABASE[company_name]
    return {
        "name": company.name,
        "founded_year": company.founded_year,
        "archetype": company.archetype.value,
        "revenue_arr": company.revenue_arr,
        "revenue_year": company.revenue_year,
        "users": company.users,
        "pricing_tiers": company.pricing_tiers,
        "key_metrics": company.key_metrics,
        "growth_path": company.growth_path,
        "competitive_advantages": company.competitive_advantages,
        "weaknesses": company.weaknesses,
        "market_share_percent": company.market_share_percent,
        "trend": company.trend,
        "cac": company.cac,
        "ltv": company.ltv,
        "churn_rate": company.churn_rate,
        "conversion_rate": company.conversion_rate,
        "time_to_pmf_months": company.time_to_pmf_months,
    }


# ============================================================================
# EVALUATION ENDPOINTS
# ============================================================================

@app.post("/evaluate", response_model=ProductEvaluationResponse)
async def evaluate_product(request: ProductEvaluationRequest):
    """
    Comprehensive product evaluation across all 8 dimensions.
    
    This endpoint performs a complete evaluation including:
    - Company pattern matching
    - Adaptive scoring weights
    - Competitive benchmarking
    - Financial modeling
    - Founder profile analysis
    - Validation quality assessment
    - Competitive intelligence
    - Personalized action plans
    
    Args:
        request: ProductEvaluationRequest with product and founder data
        
    Returns:
        ProductEvaluationResponse: Complete evaluation report
    """
    try:
        logger.info(f"Starting evaluation for product: {request.name}")
        
        # Convert request to dict for engine
        product_data = {
            "name": request.name,
            "product_type": request.product_type.value,
            "stage": request.stage.value,
            "market_condition": request.market_condition.value,
            "weaknesses": request.weaknesses or [],
        }
        
        # Add optional data if provided
        if request.metrics:
            product_data["metrics"] = request.metrics.dict()
        
        if request.financial_data:
            product_data["financial_data"] = request.financial_data.dict()
        
        if request.founder_data:
            product_data["founder_data"] = request.founder_data.dict()
        
        if request.validation_data:
            product_data["validation_data"] = request.validation_data.dict()
        
        # Run evaluation
        report = engine.evaluate_product(product_data)
        
        logger.info(f"✅ Evaluation completed for: {request.name}")
        
        # Transform report to response format
        return ProductEvaluationResponse(
            timestamp=report["timestamp"],
            product_name=report["product_name"],
            company_patterns=CompanyPatternResponse(**report["evaluation_sections"]["company_patterns"]),
            adaptive_weights=AdaptiveWeightsResponse(
                product_type=request.product_type.value,
                stage=request.stage.value,
                market_condition=request.market_condition.value,
                weights=report["evaluation_sections"]["adaptive_weights"]
            ),
            competitive_benchmarking=report["evaluation_sections"].get("competitive_benchmarking"),
            financial_modeling=report["evaluation_sections"].get("financial_modeling"),
            founder_profile=report["evaluation_sections"].get("founder_profile"),
            validation_quality=report["evaluation_sections"].get("validation_quality"),
            competitive_intelligence=report["evaluation_sections"].get("competitive_intelligence"),
            action_plans=report["evaluation_sections"].get("action_plans", {})
        )
        
    except Exception as e:
        logger.error(f"❌ Evaluation failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Evaluation failed: {str(e)}"
        )


@app.post("/evaluate/quick")
async def quick_evaluate(request: QuickEvaluationRequest):
    """
    Quick evaluation with minimal data (company patterns and adaptive weights only).
    
    Args:
        request: QuickEvaluationRequest with basic product info
        
    Returns:
        Quick evaluation results
    """
    try:
        logger.info(f"Starting quick evaluation for: {request.name}")
        
        product_data = {
            "name": request.name,
            "product_type": request.product_type.value,
            "stage": request.stage.value,
            "market_condition": "normal",
            "weaknesses": [],
        }
        
        report = engine.evaluate_product(product_data)
        
        return {
            "product_name": request.name,
            "timestamp": report["timestamp"],
            "company_patterns": report["evaluation_sections"]["company_patterns"],
            "adaptive_weights": report["evaluation_sections"]["adaptive_weights"],
        }
        
    except Exception as e:
        logger.error(f"❌ Quick evaluation failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Quick evaluation failed: {str(e)}"
        )


# ============================================================================
# COMPONENT-SPECIFIC ENDPOINTS
# ============================================================================

@app.post("/benchmarking/compare")
async def compare_metrics(request: MetricsRequest, product_type: ProductTypeEnum = ProductTypeEnum.CONSUMER_AI):
    """
    Compare user metrics against industry benchmarks.
    
    Args:
        request: MetricsRequest with user metrics
        product_type: Type of product for benchmark comparison
        
    Returns:
        Benchmark comparison results
    """
    try:
        archetype = PatternMatcher.get_archetype_from_product_type(product_type.value)
        
        benchmark_report = BenchmarkingEngine.generate_benchmark_report(
            archetype,
            request.dict()
        )
        
        return {
            "product_type": product_type.value,
            "timestamp": datetime.now().isoformat(),
            "benchmarks": {
                metric: {
                    "user_value": comparison.user_value,
                    "industry_median": comparison.industry_median,
                    "industry_range": {
                        "min": comparison.industry_range[0],
                        "max": comparison.industry_range[1]
                    },
                    "percentile": comparison.percentile,
                    "assessment": comparison.assessment,
                    "recommendation": comparison.recommendation,
                }
                for metric, comparison in benchmark_report.items()
            }
        }
        
    except Exception as e:
        logger.error(f"❌ Benchmarking failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Benchmarking failed: {str(e)}"
        )


@app.post("/financial/project")
async def project_financials(request: FinancialDataRequest):
    """
    Project financial metrics for 24 months.
    
    Args:
        request: FinancialDataRequest with financial data
        
    Returns:
        24-month financial projections
    """
    try:
        projections = FinancialModelingEngine.project_revenue(
            request.initial_mrr,
            request.monthly_growth_rate,
            request.churn_rate,
            24
        )
        
        sustainability = FinancialModelingEngine.assess_sustainability(
            request.ltv_to_cac_ratio,
            request.runway_months,
            request.monthly_growth_rate,
            request.churn_rate
        )
        
        return {
            "timestamp": datetime.now().isoformat(),
            "projections": [
                {
                    "month": p.month,
                    "mrr": p.mrr,
                    "arr": p.arr,
                    "cumulative_revenue": p.cumulative_revenue,
                }
                for p in projections
            ],
            "sustainability_assessment": sustainability,
            "runway_status": "Healthy" if request.runway_months >= 12 else "At Risk" if request.runway_months >= 6 else "Critical"
        }
        
    except Exception as e:
        logger.error(f"❌ Financial projection failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Financial projection failed: {str(e)}"
        )


@app.post("/founder/analyze")
async def analyze_founder(request: FounderDataRequest):
    """
    Analyze founder profile and predict success probability.
    
    Args:
        request: FounderDataRequest with founder data
        
    Returns:
        Founder analysis and success probability
    """
    try:
        success_prob, assessment = FounderProfile.calculate_success_probability(
            request.founder_type,
            request.has_domain_expertise,
            request.is_technical,
            request.has_prior_exits,
            request.network_strength.value,
            request.has_cofounder,
            request.cofounder_complementary
        )
        
        gaps = FounderProfile.identify_gaps(
            request.founder_type,
            request.has_domain_expertise,
            request.is_technical,
            request.has_fundraising_experience,
            request.has_sales_experience,
            request.has_product_experience
        )
        
        return {
            "timestamp": datetime.now().isoformat(),
            "success_probability": success_prob,
            "success_percentage": f"{success_prob * 100:.1f}%",
            "assessment": assessment,
            "skill_gaps": gaps,
            "recommendations": [
                f"Address: {gap}" for gap in gaps
            ]
        }
        
    except Exception as e:
        logger.error(f"❌ Founder analysis failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Founder analysis failed: {str(e)}"
        )


@app.post("/validation/assess")
async def assess_validation(request: ValidationDataRequest):
    """
    Assess validation quality and rigor.
    
    Args:
        request: ValidationDataRequest with validation data
        
    Returns:
        Validation quality assessment
    """
    try:
        validation = ValidationAnalyzer.assess_validation_quality(
            request.interview_count,
            request.interview_duration_minutes,
            request.audience_type.value,
            request.question_type.value,
            request.sample_diversity.value,
            request.product_changes_made,
            request.market_size_estimate
        )
        
        return {
            "timestamp": datetime.now().isoformat(),
            "audience_correctness": validation.audience_correctness,
            "question_quality": validation.question_quality,
            "sample_size_adequacy": validation.sample_size_adequacy,
            "diversity": validation.diversity,
            "depth": validation.depth,
            "action_taken": validation.action_taken,
            "overall_score": validation.overall_score,
            "overall_score_out_of_10": f"{validation.overall_score:.1f}/10",
            "assessment": validation.assessment,
            "recommendations": validation.recommendations
        }
        
    except Exception as e:
        logger.error(f"❌ Validation assessment failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Validation assessment failed: {str(e)}"
        )


# ============================================================================
# ROOT ENDPOINT
# ============================================================================

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "name": "ASTRALIO v2.1 - AI Evaluation Engine API",
        "version": "2.1.0",
        "description": "Strategic advisor for AI founders",
        "documentation": "/docs",
        "status": "operational",
        "endpoints": {
            "health": "/health",
            "status": "/status",
            "evaluate": "/evaluate (POST)",
            "quick_evaluate": "/evaluate/quick (POST)",
            "companies": "/database/companies",
            "benchmarking": "/benchmarking/compare (POST)",
            "financial": "/financial/project (POST)",
            "founder": "/founder/analyze (POST)",
            "validation": "/validation/assess (POST)",
        }
    }


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom HTTP exception handler"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "timestamp": datetime.now().isoformat(),
            "status_code": exc.status_code
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """General exception handler"""
    logger.error(f"Unhandled exception: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "detail": str(exc),
            "timestamp": datetime.now().isoformat(),
            "status_code": 500
        }
    )


# ============================================================================
# STARTUP & SHUTDOWN EVENTS
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """Initialize on startup"""
    logger.info("🚀 ASTRALIO v2.1 API starting up...")
    logger.info(f"📊 Loaded {len(ENHANCED_COMPANY_DATABASE)} companies in database")
    logger.info("✅ All components initialized and ready")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("🛑 ASTRALIO v2.1 API shutting down...")


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    
    print("="*80)
    print("ASTRALIO v2.1 - FASTAPI WRAPPER")
    print("="*80)
    print("\n🚀 Starting API server...")
    print("📖 Documentation available at: http://localhost:8000/docs")
    print("🔄 ReDoc available at: http://localhost:8000/redoc")
    print("\n" + "="*80)
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info",
        reload=False
    )
