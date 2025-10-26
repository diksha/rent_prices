"""
Demo script showing investment calculations with sample property data.
This demonstrates how the financial metrics work when rent data is available.
"""

import pandas as pd

# ============================================
# INVESTMENT PARAMETERS (EDIT THESE)
# ============================================
DOWNPAYMENT_PERCENT = 20.0      # % of purchase price
MORTGAGE_RATE_PERCENT = 7.0     # Annual interest rate
MORTGAGE_YEARS = 30             # Loan term in years
PROPERTY_TAX_PERCENT = 1.5      # % of purchase price annually
CLOSING_COST_PERCENT = 3.0      # % of purchase price (one-time)
REHAB_COST_FIXED = 15000        # Fixed dollar amount for rehab
INSURANCE_PERCENT = 0.8         # % of purchase price annually
PROPERTY_MGMT_PERCENT = 8.0     # % of gross rental income
REPAIRS_PERCENT = 1.0           # % of purchase price annually
# ============================================


def calculate_mortgage_payment(principal, annual_rate, years):
    """Calculate monthly mortgage payment using amortization formula."""
    if annual_rate == 0:
        return principal / (years * 12)
    
    monthly_rate = (annual_rate / 100) / 12
    num_payments = years * 12
    
    # Mortgage payment formula: M = P * [r(1+r)^n] / [(1+r)^n - 1]
    payment = principal * (monthly_rate * (1 + monthly_rate)**num_payments) / \
              ((1 + monthly_rate)**num_payments - 1)
    
    return payment


def calculate_investment_metrics(price, monthly_rent, hoa):
    """Calculate comprehensive investment metrics for a property."""
    if monthly_rent <= 0 or price <= 0:
        return None
    
    # Calculate loan details
    downpayment = price * (DOWNPAYMENT_PERCENT / 100)
    loan_amount = price - downpayment
    
    # Calculate monthly mortgage payment
    monthly_mortgage = calculate_mortgage_payment(loan_amount, MORTGAGE_RATE_PERCENT, MORTGAGE_YEARS)
    mortgage_annual = monthly_mortgage * 12
    
    # Calculate annual costs
    property_tax_annual = price * (PROPERTY_TAX_PERCENT / 100)
    insurance_annual = price * (INSURANCE_PERCENT / 100)
    repairs_annual = price * (REPAIRS_PERCENT / 100)
    
    # Calculate gross annual rental income
    annual_rental_income = monthly_rent * 12
    
    # Property management is % of rental income
    property_mgmt_annual = annual_rental_income * (PROPERTY_MGMT_PERCENT / 100)
    
    # HOA is already monthly, convert to annual
    hoa_annual = hoa * 12
    
    # Total annual operating costs
    total_annual_costs = (mortgage_annual + property_tax_annual + insurance_annual + 
                         repairs_annual + property_mgmt_annual + hoa_annual)
    
    # Calculate cash flow
    annual_cash_flow = annual_rental_income - total_annual_costs
    
    # Calculate one-time costs
    closing_costs = price * (CLOSING_COST_PERCENT / 100)
    rehab_costs = REHAB_COST_FIXED
    
    # Total initial investment
    total_initial_investment = downpayment + closing_costs + rehab_costs
    
    # Calculate ROI metrics
    if total_initial_investment > 0:
        cash_on_cash_return = (annual_cash_flow / total_initial_investment) * 100
        roi_percent = cash_on_cash_return
    else:
        cash_on_cash_return = 0
        roi_percent = 0
    
    return {
        'downpayment': round(downpayment, 2),
        'loan_amount': round(loan_amount, 2),
        'mortgage_annual': round(mortgage_annual, 2),
        'property_tax_annual': round(property_tax_annual, 2),
        'insurance_annual': round(insurance_annual, 2),
        'repairs_annual': round(repairs_annual, 2),
        'property_mgmt_annual': round(property_mgmt_annual, 2),
        'hoa_annual': round(hoa_annual, 2),
        'closing_costs': round(closing_costs, 2),
        'rehab_costs': round(rehab_costs, 2),
        'total_annual_costs': round(total_annual_costs, 2),
        'annual_rental_income': round(annual_rental_income, 2),
        'annual_cash_flow': round(annual_cash_flow, 2),
        'total_initial_investment': round(total_initial_investment, 2),
        'cash_on_cash_return': round(cash_on_cash_return, 2),
        'roi_percent': round(roi_percent, 2)
    }


# Sample properties with different scenarios
sample_properties = [
    {'address': '123 Main St', 'price': 175000, 'monthly_rent': 1800, 'hoa': 0},
    {'address': '456 Oak Ave', 'price': 150000, 'monthly_rent': 1600, 'hoa': 50},
    {'address': '789 Pine Rd', 'price': 200000, 'monthly_rent': 2100, 'hoa': 100},
    {'address': '321 Elm Dr', 'price': 125000, 'monthly_rent': 1400, 'hoa': 0},
]

print("\n" + "="*100)
print("INVESTMENT ANALYSIS DEMO")
print("="*100)
print(f"\nInvestment Parameters:")
print(f"  • Down Payment: {DOWNPAYMENT_PERCENT}%")
print(f"  • Mortgage Rate: {MORTGAGE_RATE_PERCENT}% ({MORTGAGE_YEARS} years)")
print(f"  • Property Tax: {PROPERTY_TAX_PERCENT}% of purchase price")
print(f"  • Insurance: {INSURANCE_PERCENT}% of purchase price")
print(f"  • Repairs: {REPAIRS_PERCENT}% of purchase price")
print(f"  • Property Management: {PROPERTY_MGMT_PERCENT}% of rental income")
print(f"  • Closing Costs: {CLOSING_COST_PERCENT}% of purchase price")
print(f"  • Rehab Costs: ${REHAB_COST_FIXED:,}")
print("="*100)

results = []
for prop in sample_properties:
    metrics = calculate_investment_metrics(prop['price'], prop['monthly_rent'], prop['hoa'])
    
    prop_data = {
        'address': prop['address'],
        'price': prop['price'],
        'rent_monthly': prop['monthly_rent'],
        'hoa_monthly': prop['hoa']
    }
    
    if metrics:
        prop_data.update(metrics)
    
    results.append(prop_data)
    
    # Print detailed breakdown for each property
    print(f"\n{prop['address']}")
    print(f"  Purchase Price: ${prop['price']:,}")
    print(f"  Monthly Rent: ${prop['monthly_rent']:,}")
    print(f"  Monthly HOA: ${prop['hoa']:,}")
    print("\n  INITIAL INVESTMENT:")
    print(f"    • Down Payment ({DOWNPAYMENT_PERCENT}%): ${metrics['downpayment']:,.2f}")
    print(f"    • Closing Costs ({CLOSING_COST_PERCENT}%): ${metrics['closing_costs']:,.2f}")
    print(f"    • Rehab Costs: ${metrics['rehab_costs']:,.2f}")
    print(f"    • TOTAL INITIAL INVESTMENT: ${metrics['total_initial_investment']:,.2f}")
    
    print(f"\n  FINANCING:")
    print(f"    • Loan Amount: ${metrics['loan_amount']:,.2f}")
    print(f"    • Annual Mortgage Payment: ${metrics['mortgage_annual']:,.2f} (${metrics['mortgage_annual']/12:,.2f}/month)")
    
    print(f"\n  ANNUAL COSTS:")
    print(f"    • Mortgage (P&I): ${metrics['mortgage_annual']:,.2f}")
    print(f"    • Property Tax ({PROPERTY_TAX_PERCENT}%): ${metrics['property_tax_annual']:,.2f}")
    print(f"    • Insurance ({INSURANCE_PERCENT}%): ${metrics['insurance_annual']:,.2f}")
    print(f"    • Repairs ({REPAIRS_PERCENT}%): ${metrics['repairs_annual']:,.2f}")
    print(f"    • Property Management ({PROPERTY_MGMT_PERCENT}%): ${metrics['property_mgmt_annual']:,.2f}")
    print(f"    • HOA: ${metrics['hoa_annual']:,.2f}")
    print(f"    • TOTAL ANNUAL COSTS: ${metrics['total_annual_costs']:,.2f}")
    
    print(f"\n  CASH FLOW ANALYSIS:")
    print(f"    • Annual Rental Income: ${metrics['annual_rental_income']:,.2f}")
    print(f"    • Annual Costs: ${metrics['total_annual_costs']:,.2f}")
    print(f"    • ANNUAL CASH FLOW: ${metrics['annual_cash_flow']:,.2f}")
    print(f"    • Monthly Cash Flow: ${metrics['annual_cash_flow']/12:,.2f}")
    
    print(f"\n  RETURN ON INVESTMENT:")
    print(f"    • Cash-on-Cash Return: {metrics['cash_on_cash_return']:.2f}%")
    print(f"    • ROI: {metrics['roi_percent']:.2f}%")
    print("-"*100)

# Create DataFrame and sort by cash-on-cash return
df = pd.DataFrame(results)
df_sorted = df.sort_values('cash_on_cash_return', ascending=False)

print("\n" + "="*100)
print("PROPERTIES RANKED BY CASH-ON-CASH RETURN")
print("="*100)
print(df_sorted[['address', 'price', 'rent_monthly', 'annual_cash_flow', 
                 'total_initial_investment', 'cash_on_cash_return']].to_string(index=False))
print("="*100)

# Save to CSV
output_file = 'demo_investment_analysis.csv'
df_sorted.to_csv(output_file, index=False)
print(f"\n✓ Full analysis saved to {output_file}")

