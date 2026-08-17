from langchain_ollama import OllamaLLM

from market_basket import get_market_basket_analysis
from product_analytics import get_product_analytics


# ============================================================
# LLM CONFIGURATION
# ============================================================

llm = OllamaLLM(
    model="llama3.1:8b",
    temperature=0
)


# ============================================================
# BUSINESS ANALYST
# ============================================================

def analyze_revenue_opportunities():

    print("=" * 70)
    print("BUSINESS ANALYST")
    print("=" * 70)

    # ========================================================
    # 1. PRODUCT ANALYTICS
    # ========================================================

    product_results = get_product_analytics(
        "2026-07-01",
        "2026-08-01",
        top_n=10
    )

    # ========================================================
    # 2. MARKET BASKET
    # ========================================================

    basket_results = get_market_basket_analysis(
        "2026-07-01",
        "2026-08-01",
        top_n=10
    )

    # ========================================================
    # 3. FORMAT PRODUCT EVIDENCE
    # ========================================================

    product_evidence = ""

    for i, product in enumerate(product_results, 1):

        product_evidence += f"""
{i}. {product['product_name']}
   Category: {product['category']}
   Units Sold: {product['units_sold']:.2f}
   Revenue: ${product['revenue']:,.2f}
   Cost: ${product['cost']:,.2f}
   Gross Profit: ${product['gross_profit']:,.2f}
   Gross Margin: {product['gross_margin_percent']:.2f}%
   Selling Price: ${product['selling_price']:.2f}
   Current Inventory: {product['current_quantity']:.2f}
   Reorder Level: {product['reorder_level']:.2f}
"""

    # ========================================================
    # 4. FORMAT MARKET BASKET EVIDENCE
    # ========================================================

    basket_evidence = ""

    for i, result in enumerate(basket_results, 1):

        basket_evidence += f"""
{i}. {result['product_a']} + {result['product_b']}
   Transactions Together: {result['pair_transactions']}
   Support: {result['support']}
   Confidence A→B: {result['confidence_a_to_b']}
   Confidence B→A: {result['confidence_b_to_a']}
   Lift: {result['lift']}
"""

    # ========================================================
    # 5. BUSINESS ANALYST PROMPT
    # ========================================================

    prompt = f"""
You are the senior business analyst for a grocery store.

Your objective is to identify practical opportunities to
increase REVENUE and GROSS PROFIT.

You have two sources of factual evidence.

============================================================
PRODUCT PERFORMANCE — JULY 2026
============================================================

{product_evidence}

============================================================
MARKET BASKET ANALYSIS — JULY 2026
============================================================

{basket_evidence}

============================================================
ANALYSIS RULES
============================================================

1. Use ONLY the supplied data.

2. Do not invent numbers.

3. Do not assume correlation means causation.

4. Market basket lift > 1 means the two products occur
   together more often than expected under independence.

5. Do NOT say customers are "likely" to buy the second
   product unless confidence actually supports that claim.

6. Prefer strategies that can increase BOTH revenue and
   gross profit.

7. Do not automatically recommend discounts.

8. Discounts can reduce gross margin.

9. Consider these strategies:

   - Cross-selling
   - Product placement
   - Bundling
   - Loyalty offers
   - Limited promotions
   - Premium positioning
   - Increasing visibility
   - Checkout placement
   - End-cap placement

10. Consider inventory before recommending a promotion.

11. If inventory is low, recommend replenishment before
    aggressively promoting the product.

12. Clearly distinguish FACT from RECOMMENDATION.

============================================================
IMPORTANT BUSINESS LOGIC
============================================================

High revenue + high margin:
    Strong candidate for increased visibility.

High revenue + lower margin:
    Prefer cross-selling rather than heavy discounts.

Lower revenue + high margin:
    Candidate for better placement or bundling.

Strong market basket relationship:
    Candidate for cross-selling or bundle testing.

Low inventory:
    Replenish before aggressive promotion.

============================================================
OUTPUT FORMAT
============================================================

REVENUE & PROFIT OPPORTUNITIES

1. [Opportunity]

   Evidence:
   - ...
   - ...

   Recommendation:
   ...

   Expected business effect:

   DO NOT provide percentage estimates.

   Instead describe the expected direction qualitatively, for example:

   - Potential to increase basket size
   - Potential to increase units sold
   - Potential to improve product visibility
   - Potential to increase gross profit if incremental sales exceed promotional cost
   - Potential to reduce excess or expiring inventory

   Only provide numerical estimates when they are directly
   supported by the supplied data.  
   ...

2. [Opportunity]

   Evidence:
   - ...
   - ...

   Recommendation:
   ...

   Expected business effect:

   DO NOT provide percentage estimates.

   Instead describe the expected direction qualitatively, for example:

   - Potential to increase basket size
   - Potential to increase units sold
   - Potential to improve product visibility
   - Potential to increase gross profit if incremental sales exceed promotional cost
   - Potential to reduce excess or expiring inventory

   Only provide numerical estimates when they are directly
   supported by the supplied data.  
   ...

3. [Opportunity]

   Evidence:
   - ...
   - ...

   Recommendation:
   ...

   Expected business effect:

   DO NOT provide percentage estimates.

   Instead describe the expected direction qualitatively, for example:

   - Potential to increase basket size
   - Potential to increase units sold
   - Potential to improve product visibility
   - Potential to increase gross profit if incremental sales exceed promotional cost
   - Potential to reduce excess or expiring inventory

   Only provide numerical estimates when they are directly
   supported by the supplied data.  
   ...

============================================================
TOP PRODUCTS TO PROTECT
============================================================

Identify products that are already strong performers and
should NOT be heavily discounted.

============================================================
CROSS-SELLING OPPORTUNITIES
============================================================

Identify the strongest market basket opportunities that
could be tested.

============================================================
TESTING PLAN
============================================================

Give 3 practical experiments.

For each experiment provide:

- What to test
- Products involved
- Duration
- Metric to measure
- What success would look like:

   Define success using measurable comparison against a
   baseline, but DO NOT invent a target percentage.

   Examples:

   - Higher average units sold than the baseline period
   - Higher revenue than the baseline period
   - Higher gross profit than the baseline period
   - Higher average basket value 
   - No significant deterioration in gross margin

Possible metrics:

- Revenue
- Gross profit
- Gross margin
- Units sold
- Average basket size

Do not claim that an experiment will definitely succeed.
"""

    # ========================================================
    # 6. GENERATE ANSWER
    # ========================================================

    print()
    print("=" * 70)
    print("GENERATING BUSINESS ANSWER")
    print("=" * 70)

    answer = llm.invoke(prompt)

    print()
    print("=" * 70)
    print("GROCERY AI BUSINESS ANSWER")
    print("=" * 70)
    print()

    print(answer)

    return answer


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    analyze_revenue_opportunities()