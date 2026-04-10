from orchestrator.main_flow import run_case

SCENARIOS = {
    1: "Our organization should have access to a feature but it is not available",
    2: "We are paying but features are locked",
    3: "My personal access token works but fails for org resources",
    4: "GitHub API is failing, maybe rate limit issue",
    5: "Users cannot login using SAML SSO",
    6: "We have repeated authentication issues not resolved",
    7: "GitHub is broken for our org",
    8: "Billing issue causing API workflows to fail"
}


if __name__ == "__main__":
    import sys

    scenario_id = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    case_input = SCENARIOS.get(scenario_id)

    result = run_case(case_input)

    print("\n=== FINAL OUTPUT ===\n")
    print(result)