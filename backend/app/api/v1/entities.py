from app.api.v1.crud_factory import build_crud_router
from app.models.core import Department, Employee, Project
from app.models.finance import Budget, BusinessKPI, CloudUsage, RevenueRecord
from app.models.knowledge import KnowledgeDocument, Report
from app.models.supply_chain import InventoryItem, Order, Supplier
from app.schemas.core import (
    DepartmentCreate,
    DepartmentRead,
    DepartmentUpdate,
    EmployeeCreate,
    EmployeeRead,
    EmployeeUpdate,
    ProjectCreate,
    ProjectRead,
    ProjectUpdate,
)
from app.schemas.finance import (
    BudgetCreate,
    BudgetRead,
    BudgetUpdate,
    BusinessKPICreate,
    BusinessKPIRead,
    CloudUsageCreate,
    CloudUsageRead,
    RevenueRecordCreate,
    RevenueRecordRead,
)
from app.schemas.knowledge import (
    KnowledgeDocumentCreate,
    KnowledgeDocumentRead,
    ReportCreate,
    ReportRead,
)
from app.schemas.supply_chain import (
    InventoryItemCreate,
    InventoryItemRead,
    InventoryItemUpdate,
    OrderCreate,
    OrderRead,
    OrderUpdate,
    SupplierCreate,
    SupplierRead,
    SupplierUpdate,
)

departments_router = build_crud_router(
    model=Department,
    create_schema=DepartmentCreate,
    read_schema=DepartmentRead,
    update_schema=DepartmentUpdate,
    prefix="/departments",
    tags=["departments"],
)

employees_router = build_crud_router(
    model=Employee,
    create_schema=EmployeeCreate,
    read_schema=EmployeeRead,
    update_schema=EmployeeUpdate,
    prefix="/employees",
    tags=["employees"],
)

projects_router = build_crud_router(
    model=Project,
    create_schema=ProjectCreate,
    read_schema=ProjectRead,
    update_schema=ProjectUpdate,
    prefix="/projects",
    tags=["projects"],
)

suppliers_router = build_crud_router(
    model=Supplier,
    create_schema=SupplierCreate,
    read_schema=SupplierRead,
    update_schema=SupplierUpdate,
    prefix="/suppliers",
    tags=["suppliers"],
)

inventory_router = build_crud_router(
    model=InventoryItem,
    create_schema=InventoryItemCreate,
    read_schema=InventoryItemRead,
    update_schema=InventoryItemUpdate,
    prefix="/inventory",
    tags=["inventory"],
)

orders_router = build_crud_router(
    model=Order,
    create_schema=OrderCreate,
    read_schema=OrderRead,
    update_schema=OrderUpdate,
    prefix="/orders",
    tags=["orders"],
)

budgets_router = build_crud_router(
    model=Budget,
    create_schema=BudgetCreate,
    read_schema=BudgetRead,
    update_schema=BudgetUpdate,
    prefix="/budgets",
    tags=["budgets"],
)

revenue_router = build_crud_router(
    model=RevenueRecord,
    create_schema=RevenueRecordCreate,
    read_schema=RevenueRecordRead,
    update_schema=None,
    prefix="/revenue",
    tags=["finance"],
)

cloud_usage_router = build_crud_router(
    model=CloudUsage,
    create_schema=CloudUsageCreate,
    read_schema=CloudUsageRead,
    update_schema=None,
    prefix="/cloud-usage",
    tags=["finance"],
)

kpis_router = build_crud_router(
    model=BusinessKPI,
    create_schema=BusinessKPICreate,
    read_schema=BusinessKPIRead,
    update_schema=None,
    prefix="/kpis",
    tags=["finance"],
)

knowledge_documents_router = build_crud_router(
    model=KnowledgeDocument,
    create_schema=KnowledgeDocumentCreate,
    read_schema=KnowledgeDocumentRead,
    update_schema=None,
    prefix="/knowledge-documents",
    tags=["knowledge"],
)

reports_router = build_crud_router(
    model=Report,
    create_schema=ReportCreate,
    read_schema=ReportRead,
    update_schema=None,
    prefix="/reports",
    tags=["reports"],
    delete_roles=("admin",),
)
