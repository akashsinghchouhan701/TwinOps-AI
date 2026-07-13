from fastapi import APIRouter

from app.api.v1 import auth, scenarios, simulations
from app.api.v1.entities import (
    budgets_router,
    cloud_usage_router,
    departments_router,
    employees_router,
    inventory_router,
    knowledge_documents_router,
    kpis_router,
    orders_router,
    projects_router,
    reports_router,
    revenue_router,
    suppliers_router,
)

api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(departments_router)
api_router.include_router(employees_router)
api_router.include_router(projects_router)
api_router.include_router(suppliers_router)
api_router.include_router(inventory_router)
api_router.include_router(orders_router)
api_router.include_router(budgets_router)
api_router.include_router(revenue_router)
api_router.include_router(cloud_usage_router)
api_router.include_router(kpis_router)
api_router.include_router(scenarios.router)
api_router.include_router(simulations.router)
api_router.include_router(knowledge_documents_router)
api_router.include_router(reports_router)
