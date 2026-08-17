import gradio as gr

from dashboard_analytics import get_dashboard_data
from grocery_sql_agent import ask_grocery_ai
from business_analyst import analyze_revenue_opportunities
from market_basket import get_market_basket_analysis
from datetime import date

# ============================================================
# HELPER FUNCTIONS
# ============================================================

def format_currency(value):
    try:
        return f"${float(value):,.2f}"
    except Exception:
        return "$0.00"


def format_number(value):
    try:
        return f"{float(value):,.0f}"
    except Exception:
        return "0"


# ============================================================
# LOAD DASHBOARD
# ============================================================

def load_dashboard():

    try:

        data = get_dashboard_data()

        # ----------------------------------------------------
        # KPI VALUES
        # ----------------------------------------------------

        total_revenue = data.get(
            "total_revenue",
            0
        )

        transactions = data.get(
            "total_transactions",
            0
        )

        units_sold = data.get(
            "total_units_sold",
            0
        )

        gross_profit = data.get(
            "gross_profit",
            0
        )

        gross_margin = data.get(
            "gross_margin",
            0
        )

        # ----------------------------------------------------
        # MONTH-TO-DATE PERIOD
        # ----------------------------------------------------

        period_start = data.get(
            "period_start"
        )

        period_end = data.get(
            "period_end"
        )

        if period_start and period_end:

            period_text = (
                f"{period_start.strftime('%B %d, %Y')} "
                f"→ "
                f"{period_end.strftime('%B %d, %Y')}"
            )

        else:

            period_text = "Current Month-to-Date"

        # ----------------------------------------------------
        # KPI HTML
        # ----------------------------------------------------

        kpi_html = f"""

        <div style="width:100%;">

            <!-- HEADER -->

            <div style="
                background:#ffffff;
                padding:18px 20px;
                border-radius:12px;
                border:1px solid #d1d5db;
                margin-bottom:18px;
            ">

            <div style="
                margin-bottom:8px;
                font-size:24px;
                font-weight:700;
                color:#000000 !important;
            ">
            Store Performance
        </div>

        <div style="
            margin-bottom:22px;
            font-size:16px;
            font-weight:500;
            color:#000000 !important;
        ">
            Month-to-Date:
            <strong style="
                color:#000000 !important;
                font-weight:700;
            ">
                {period_text}
            </strong>
        </div>


            <!-- KPI CARDS -->

            <div style="
                display:grid;
                grid-template-columns:
                    repeat(5, minmax(150px, 1fr));
                gap:16px;
                margin-bottom:20px;
            ">


                <!-- REVENUE -->

                <div style="
                    padding:20px;
                    border-radius:14px;
                    background:#ffffff;
                    border:1px solid #e5e7eb;
                    box-shadow:
                        0 2px 8px rgba(0,0,0,0.05);
                ">

                    <div style="
                        font-size:13px;
                        font-weight:600;
                        color:#4b5563;
                        margin-bottom:8px;
                    ">
                        TOTAL REVENUE
                    </div>

                    <div style="
                        font-size:27px;
                        font-weight:800;
                        color:#111827;
                    ">
                        {format_currency(total_revenue)}
                    </div>

                </div>


                <!-- TRANSACTIONS -->

                <div style="
                    padding:20px;
                    border-radius:14px;
                    background:#ffffff;
                    border:1px solid #e5e7eb;
                    box-shadow:
                        0 2px 8px rgba(0,0,0,0.05);
                ">

                    <div style="
                        font-size:13px;
                        font-weight:600;
                        color:#4b5563;
                        margin-bottom:8px;
                    ">
                        TRANSACTIONS
                    </div>

                    <div style="
                        font-size:27px;
                        font-weight:800;
                        color:#111827;
                    ">
                        {format_number(transactions)}
                    </div>

                </div>


                <!-- UNITS -->

                <div style="
                    padding:20px;
                    border-radius:14px;
                    background:#ffffff;
                    border:1px solid #e5e7eb;
                    box-shadow:
                        0 2px 8px rgba(0,0,0,0.05);
                ">

                    <div style="
                        font-size:13px;
                        font-weight:600;
                        color:#4b5563;
                        margin-bottom:8px;
                    ">
                        UNITS SOLD
                    </div>

                    <div style="
                        font-size:27px;
                        font-weight:800;
                        color:#111827;
                    ">
                        {format_number(units_sold)}
                    </div>

                </div>


                <!-- PROFIT -->

                <div style="
                    padding:20px;
                    border-radius:14px;
                    background:#ffffff;
                    border:1px solid #e5e7eb;
                    box-shadow:
                        0 2px 8px rgba(0,0,0,0.05);
                ">

                    <div style="
                        font-size:13px;
                        font-weight:600;
                        color:#4b5563;
                        margin-bottom:8px;
                    ">
                        GROSS PROFIT
                    </div>

                    <div style="
                        font-size:27px;
                        font-weight:800;
                        color:#111827;
                    ">
                        {format_currency(gross_profit)}
                    </div>

                </div>


                <!-- MARGIN -->

                <div style="
                    padding:20px;
                    border-radius:14px;
                    background:#ffffff;
                    border:1px solid #e5e7eb;
                    box-shadow:
                        0 2px 8px rgba(0,0,0,0.05);
                ">

                    <div style="
                        font-size:13px;
                        font-weight:600;
                        color:#4b5563;
                        margin-bottom:8px;
                    ">
                        GROSS MARGIN
                    </div>

                    <div style="
                        font-size:27px;
                        font-weight:800;
                        color:#111827;
                    ">
                        {float(gross_margin):.2f}%
                    </div>

                </div>

            </div>

        </div>

        """

        return kpi_html

    except Exception as e:

        return f"""
        <div style="
            padding:20px;
            border-radius:12px;
            background:#fef2f2;
            border:1px solid #fecaca;
            color:#991b1b;
        ">

            <h3>Dashboard Error</h3>

            <p>
                Unable to load dashboard data.
            </p>

            <pre>{str(e)}</pre>

        </div>
        """


# ============================================================
# GENERAL AI QUESTION
# ============================================================

def ask_ai(question):

    if not question or not question.strip():

        return "Please enter a question."

    try:

        result = ask_grocery_ai(
            question.strip()
        )

        if result is None:

            return "No answer was returned by Grocery AI."

        return result

    except Exception as e:

        return (
            "## AI Error\n\n"
            "Something went wrong while processing "
            "your request.\n\n"
            "**Error details:**\n\n"
            f"{str(e)}"
        )


# ============================================================
# IMPROVE REVENUE
# ============================================================

def quick_revenue():

    try:

        answer = analyze_revenue_opportunities()

        if answer is None:

            return "No revenue analysis was returned."

        return answer

    except Exception as e:

        return (
            "## AI Error\n\n"
            "Revenue analysis failed.\n\n"
            f"**Error:** {str(e)}"
        )


# ============================================================
# PRODUCT BUNDLES
# ============================================================

def quick_bundles():

    try:

        results = get_market_basket_analysis(
            "2026-07-01",
            "2026-08-01",
            top_n=10
        )

        if not results:

            return (
                "## Product Bundle Opportunities\n\n"
                "No strong product bundle relationships "
                "were found."
            )

        output = (
            "## Product Bundle Opportunities\n\n"
            "These product combinations showed meaningful "
            "co-occurrence in July 2026.\n\n"
        )

        for i, result in enumerate(results, 1):

            output += f"""
### {i}. {result['product_a']} + {result['product_b']}

- **Bought together:** {result['pair_transactions']} transactions
- **Support:** {result['support']}
- **Confidence A → B:** {result['confidence_a_to_b']}
- **Confidence B → A:** {result['confidence_b_to_a']}
- **Lift:** {result['lift']}

**Business opportunity:**  
Test cross-selling, product placement, or a bundle
offer for these products.

---

"""

        return output

    except Exception as e:

        return (
            "## AI Error\n\n"
            "Product bundle analysis failed.\n\n"
            f"**Error:** {str(e)}"
        )


# ============================================================
# EXPIRY
# ============================================================

def quick_expiry():

    return ask_ai(
        "What products are expiring soon and what "
        "should I do about them?"
    )


# ============================================================
# REORDER
# ============================================================

def quick_reorder():

    return ask_ai(
        "Do I have any products that need to be reordered?"
    )


# ============================================================
# TOP PRODUCTS
# ============================================================

def quick_top_products():

    return ask_ai(
        "What are my top 5 products by revenue?"
    )


# ============================================================
# SALES
# ============================================================

def quick_sales():

    return ask_ai(
        "What were my total sales in July 2026?"
    )


# ============================================================
# MAIN GRADIO APPLICATION
# ============================================================

with gr.Blocks(
    title="Grocery AI Executive Dashboard"
) as app:

    # ========================================================
    # HEADER
    # ========================================================

    gr.Markdown(
        """
        # 🛒 Grocery AI

        ## Executive Business Dashboard

        **AI-powered business intelligence for your grocery store**

        Monitor revenue, profit, products, inventory,
        expiry risks and discover opportunities to
        increase sales.
        """
    )


    # ========================================================
    # STORE PERFORMANCE
    # ========================================================

    dashboard_output = gr.HTML(
        value=load_dashboard()
    )


    refresh_button = gr.Button(
        "Refresh Dashboard"
    )

    refresh_button.click(
        fn=load_dashboard,
        outputs=dashboard_output
    )


    # ========================================================
    # QUICK BUSINESS ACTIONS
    # ========================================================

    gr.Markdown(
        """
        ## Business Intelligence
        """
    )


    with gr.Row():

        revenue_button = gr.Button(
            "Improve Revenue",
            variant="primary"
        )

        basket_button = gr.Button(
            "Product Bundles"
        )

        expiry_button = gr.Button(
            "Expiring Products"
        )


    with gr.Row():

        reorder_button = gr.Button(
            "Reorder Products"
        )

        top_products_button = gr.Button(
            "Top Products"
        )

        sales_button = gr.Button(
            "July Sales"
        )


    # ========================================================
    # AI ANSWER
    # ========================================================

    gr.Markdown(
        """
        ## AI Business Insights
        """
    )


    answer = gr.Markdown(
        value="Select a business action above to generate an analysis."
    )


    # ========================================================
    # BUTTON CONNECTIONS
    # ========================================================

    revenue_button.click(
        fn=quick_revenue,
        inputs=[],
        outputs=answer
    )


    basket_button.click(
        fn=quick_bundles,
        inputs=[],
        outputs=answer
    )


    expiry_button.click(
        fn=quick_expiry,
        inputs=[],
        outputs=answer
    )


    reorder_button.click(
        fn=quick_reorder,
        inputs=[],
        outputs=answer
    )


    top_products_button.click(
        fn=quick_top_products,
        inputs=[],
        outputs=answer
    )


    sales_button.click(
        fn=quick_sales,
        inputs=[],
        outputs=answer
    )


    # ========================================================
    # ASK GROCERY AI
    # ========================================================

    gr.Markdown(
        """
        ## Ask Grocery AI
        """
    )


    question = gr.Textbox(
        label="Ask a business question",
        placeholder=(
            "Example: Which products are generating "
            "the most gross profit?"
        ),
        lines=2
    )


    ask_button = gr.Button(
        "Ask Grocery AI",
        variant="primary"
    )


    ask_button.click(
        fn=ask_ai,
        inputs=question,
        outputs=answer
    )


    question.submit(
        fn=ask_ai,
        inputs=question,
        outputs=answer
    )


# ============================================================
# START APPLICATION
# ============================================================

if __name__ == "__main__":

    print("=" * 70)
    print("GROCERY AI EXECUTIVE DASHBOARD")
    print("=" * 70)
    print("Starting Gradio application...")
    print("Open the browser window.")
    print("=" * 70)

    app.launch(
        server_name="127.0.0.1",
        server_port=7860,
        inbrowser=True
    )