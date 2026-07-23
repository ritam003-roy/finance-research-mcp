"""SEC XBRL mappings and shared financial constants."""

from models.financial_models import MetricDefinition


ANNUAL_MINIMUM_DAYS = 330
ANNUAL_MAXIMUM_DAYS = 380
DAYS_PER_YEAR = 365.0

FINANCIAL_METRICS: tuple[MetricDefinition, ...] = (
    MetricDefinition("revenue", ("RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet", "Revenues"), "duration"),
    MetricDefinition("net_income", ("NetIncomeLoss",), "duration"),
    MetricDefinition("operating_income", ("OperatingIncomeLoss",), "duration"),
    MetricDefinition("gross_profit", ("GrossProfit",), "duration"),
    MetricDefinition("ebit", ("OperatingIncomeLoss",), "duration"),
    MetricDefinition("depreciation_amortization", ("DepreciationDepletionAndAmortization", "DepreciationDepletionAndAmortizationPropertyPlantAndEquipment"), "duration"),
    MetricDefinition("eps", ("EarningsPerShareBasic",), "duration", ("USD/shares", "USD / shares")),
    MetricDefinition("diluted_eps", ("EarningsPerShareDiluted",), "duration", ("USD/shares", "USD / shares")),
    MetricDefinition("operating_cash_flow", ("NetCashProvidedByUsedInOperatingActivities",), "duration"),
    MetricDefinition("capex", ("PaymentsToAcquirePropertyPlantAndEquipment",), "duration"),
    MetricDefinition("cash", ("CashAndCashEquivalentsAtCarryingValue", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents"), "instant"),
    MetricDefinition("debt_current", ("LongTermDebtCurrent", "ShortTermBorrowings", "DebtCurrent"), "instant"),
    MetricDefinition("debt_noncurrent", ("LongTermDebtNoncurrent", "LongTermDebt"), "instant"),
    MetricDefinition("current_assets", ("AssetsCurrent",), "instant"),
    MetricDefinition("current_liabilities", ("LiabilitiesCurrent",), "instant"),
    MetricDefinition("total_assets", ("Assets",), "instant"),
    MetricDefinition("total_liabilities", ("Liabilities",), "instant"),
    MetricDefinition("shareholders_equity", ("StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"), "instant"),
    MetricDefinition("inventory", ("InventoryNet",), "instant"),
    MetricDefinition("accounts_receivable", ("AccountsReceivableNetCurrent", "AccountsNotesReceivableNetCurrent"), "instant"),
    MetricDefinition("accounts_payable", ("AccountsPayableCurrent",), "instant"),
    MetricDefinition("interest_expense", ("InterestExpenseNonoperating", "InterestExpenseDebt"), "duration"),
)

METRIC_BY_NAME = {metric.name: metric for metric in FINANCIAL_METRICS}
