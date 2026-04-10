import sys
sys.path.insert(0, '.')
from src.tools.tool_functions import check_service_status, check_plan_and_billing

print("=== Service Status ===")
print(check_service_status())

print("\n=== Billing ORG-102 ===")
print(check_plan_and_billing("ORG-102"))