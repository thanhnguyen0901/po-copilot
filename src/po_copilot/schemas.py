"""Shared Pydantic contracts across ERP/MES/TMS tools, RAG, LangGraph, A2A, and Web UI."""

from __future__ import annotations

from datetime import date, datetime, timezone
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field, model_validator


class UserRole(StrEnum):
    BUYER = "buyer"
    PLANNER = "planner"


class SOPStatus(StrEnum):
    ACTIVE = "active"
    EXPIRED = "expired"


class ProposalStatus(StrEnum):
    DRAFT = "Draft"
    BLOCKED = "Blocked"
    PENDING_APPROVAL = "Pending Approval"
    REVALIDATION_REQUIRED = "Revalidation Required"
    APPROVED = "Approved"
    REJECTED = "Rejected"


class DecisionAction(StrEnum):
    APPROVE = "approve"
    REJECT = "reject"


class PORecord(BaseModel):
    po_id: str
    sku: str
    item_name: str
    ordered_qty: int = Field(ge=0)
    received_qty: int = Field(ge=0)
    source_version: str


class InventoryRecord(BaseModel):
    sku: str
    item_name: str
    on_hand_qty: int = Field(ge=0)
    as_of: datetime
    source_version: str


class MESRecord(BaseModel):
    sku: str
    recent_daily_consumption: list[int] = Field(min_length=1)
    daily_capacity: int = Field(gt=0)
    source_version: str

    @property
    def avg_daily_demand(self) -> float:
        return sum(self.recent_daily_consumption) / len(self.recent_daily_consumption)


class TMSRecord(BaseModel):
    po_id: str
    delivery_status: str
    original_delivery_date: date
    confirmed_new_delivery_date: date | None = None
    source_version: str


class SourceSnapshot(BaseModel):
    po: PORecord
    inventory: InventoryRecord
    mes: MESRecord
    tms: TMSRecord
    source_version: str


class SOPCitation(BaseModel):
    sop_id: str
    title: str
    version: str
    section: str
    status: SOPStatus
    excerpt: str
    source_location: str | None = None


class DailyForecastRow(BaseModel):
    day: date
    starting_inventory: int
    incoming_qty: int = 0
    demand_qty: int
    completed_orders: int
    ending_inventory: int
    backlogged_orders: int


class ScenarioInput(BaseModel):
    name: str
    deliveries: dict[date, int] = Field(default_factory=dict)
    is_assumption: bool = True


class ScenarioResult(BaseModel):
    scenario_name: str
    is_assumption: bool = True
    daily_rows: list[DailyForecastRow]
    final_backlog: int = Field(ge=0)
    stockout_date: date | None = None
    capacity_bottleneck: bool = False


class StructuredPlanOutput(BaseModel):
    po_id: str
    summary: str
    recommended_scenario: str
    scenarios: list[ScenarioResult] = Field(default_factory=list)
    citations: list[SOPCitation] = Field(default_factory=list)
    missing_data: list[str] = Field(default_factory=list)
    unverified_sources: list[str] = Field(default_factory=list)


class ChatRequest(BaseModel):
    session_id: str
    message: str = Field(min_length=1)


class ChatResponse(BaseModel):
    session_id: str
    trace_id: str
    answer: str
    active_po_id: str | None = None
    plan: StructuredPlanOutput | None = None
    citations: list[SOPCitation] = Field(default_factory=list)
    unverified_sources: list[str] = Field(default_factory=list)


class VerificationResult(BaseModel):
    passed: bool
    reasons: list[str] = Field(default_factory=list)
    checked_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ApprovalDecision(BaseModel):
    action: DecisionAction
    planner_id: str
    reason: str | None = None
    decided_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    @model_validator(mode="after")
    def validate_reject_reason(self) -> ApprovalDecision:
        if self.action == DecisionAction.REJECT and not (self.reason and self.reason.strip()):
            raise ValueError("Rejection requires a non-empty reason (FR-07 / BR-05).")
        return self


class ProposalVersion(BaseModel):
    proposal_id: str
    version: int = Field(ge=1)
    po_id: str
    created_by: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    status: ProposalStatus = ProposalStatus.DRAFT
    source_snapshot: SourceSnapshot
    scenarios: list[ScenarioResult] = Field(default_factory=list)
    sop_citations: list[SOPCitation] = Field(default_factory=list)
    recommended_action: str
    notification_draft: str
    verification: VerificationResult | None = None
    plan_file_path: str | None = None
    decision: ApprovalDecision | None = None


class AgentHandoffEnvelope(BaseModel):
    """A2A message envelope enforcing Trace ID, PO ID, and source version parity (NFR-02)."""

    trace_id: str = Field(min_length=1)
    po_id: str = Field(min_length=1)
    source_version: str = Field(min_length=1)
    sender: str = Field(min_length=1)
    receiver: str = Field(min_length=1)
    payload: dict[str, Any] = Field(default_factory=dict)
