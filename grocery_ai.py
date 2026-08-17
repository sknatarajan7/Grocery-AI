import gradio as gr
import subprocess
import sys

from grocery_sql_agent import ask_grocery_ai


# ============================================================
# GROCERY AI - GRADIO APPLICATION
# ============================================================


# ============================================================
# NORMAL SQL AGENT QUESTION
# ============================================================

def answer_question(question):
    """
    Send a normal business question to the Grocery SQL Agent.
    """

    if not question or not question.strip():
        return "Please enter a question."

    try:

        result = ask_grocery_ai(question.strip())

        if result is None:
            return "❌ Grocery AI did not return an answer."

        return str(result)

    except Exception as e:

        return f"""
❌ Grocery AI encountered an error.

{str(e)}
"""


# ============================================================
# RUN DEDICATED ANALYTICS MODULE
# ============================================================
def run_analytics_script(script_name):
    """
    Execute a dedicated analytics Python script and
    return its output to the Gradio UI.

    Forces UTF-8 encoding so Windows CP1252 does not
    fail when analytics scripts print Unicode characters.
    """

    try:

        result = subprocess.run(
            [sys.executable, "-X", "utf8", script_name],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env={
                **__import__("os").environ,
                "PYTHONIOENCODING": "utf-8",
                "PYTHONUTF8": "1"
            }
        )

        if result.returncode != 0:

            error_message = result.stderr.strip()

            if not error_message:
                error_message = result.stdout.strip()

            return f"""
❌ Analytics execution failed.

Script: {script_name}

{error_message}
"""

        output = result.stdout.strip()

        if not output:

            return f"""
⚠️ {script_name} executed successfully,
but returned no output.
"""

        return output

    except Exception as e:

        return f"""
❌ Failed to execute analytics module.

Script: {script_name}

Error:
{str(e)}
"""


# ============================================================
# DEDICATED BUSINESS ANALYTICS
# ============================================================


def improve_revenue():
    """
    Revenue improvement analysis.

    Uses:
        business_analyst.py
    """

    return run_analytics_script(
        "business_analyst.py"
    )


def product_bundles():
    """
    Market basket / product bundle analysis.

    Uses:
        market_basket.py
    """

    return run_analytics_script(
        "market_basket.py"
    )


def expiry_analysis():
    """
    Expiry and business decision analysis.

    Uses:
        business_decision_engine.py
    """

    return run_analytics_script(
        "business_decision_engine.py"
    )


def executive_dashboard():
    """
    Executive dashboard analytics.

    Uses:
        dashboard_analytics.py
    """

    return run_analytics_script(
        "dashboard_analytics.py"
    )


# ============================================================
# QUICK QUESTIONS
# ============================================================


def july_sales():
    return answer_question(
        "What were my total sales in July 2026?"
    )


def top_products():
    return answer_question(
        "What are my top 5 products by revenue?"
    )


def inventory_reorder():
    return answer_question(
        "Do I have any products that need to be reordered?"
    )


# ============================================================
# GRADIO UI
# ============================================================

with gr.Blocks(
    title="Grocery AI"
) as app:

    # ========================================================
    # HEADER
    # ========================================================

    gr.Markdown(
        """
# 🛒 Grocery AI

### AI Business Intelligence Assistant

Ask questions about your grocery store's:

**Sales • Revenue • Profit • Products • Inventory • Expiry •
Market Basket • Business Opportunities**
"""
    )

    gr.Markdown("---")

    # ========================================================
    # ASK GROCERY AI
    # ========================================================

    gr.Markdown(
        "## 💬 Ask Grocery AI"
    )

    question = gr.Textbox(
        label="Your Question",
        placeholder=(
            "Example: What were my total sales in July 2026?"
        ),
        lines=3
    )

    ask_button = gr.Button(
        "🤖 Ask Grocery AI",
        variant="primary"
    )

    # ========================================================
    # ANSWER BOX
    # ========================================================

    answer = gr.Textbox(
        label="🤖 Grocery AI Answer",
        lines=20,
        interactive=False
    )

    # ========================================================
    # ASK BUTTON
    # ========================================================

    ask_button.click(
        fn=answer_question,
        inputs=question,
        outputs=answer
    )

    # ========================================================
    # ENTER KEY
    # ========================================================

    question.submit(
        fn=answer_question,
        inputs=question,
        outputs=answer
    )

    gr.Markdown("---")

    # ========================================================
    # QUICK QUESTIONS
    # ========================================================

    gr.Markdown(
        "## 🚀 Quick Questions"
    )

    # ========================================================
    # ROW 1
    # ========================================================

    with gr.Row():

        sales_button = gr.Button(
            "📊 July Sales"
        )

        top_products_button = gr.Button(
            "🏆 Top Products"
        )

        inventory_button = gr.Button(
            "📦 Reorder Products"
        )

    # ========================================================
    # ROW 2
    # ========================================================

    with gr.Row():

        expiry_button = gr.Button(
            "⚠️ Expiring Products"
        )

        revenue_button = gr.Button(
            "💰 Improve Revenue"
        )

        basket_button = gr.Button(
            "🛒 Product Bundles"
        )

    # ========================================================
    # ROW 3
    # ========================================================

    with gr.Row():

        dashboard_button = gr.Button(
            "📈 Executive Dashboard",
            variant="primary"
        )

    # ========================================================
    # BUTTON ACTIONS
    # ========================================================

    # --------------------------------------------------------
    # July Sales
    # --------------------------------------------------------

    sales_button.click(
        fn=july_sales,
        inputs=None,
        outputs=answer
    )

    # --------------------------------------------------------
    # Top Products
    # --------------------------------------------------------

    top_products_button.click(
        fn=top_products,
        inputs=None,
        outputs=answer
    )

    # --------------------------------------------------------
    # Inventory / Reorder
    # --------------------------------------------------------

    inventory_button.click(
        fn=inventory_reorder,
        inputs=None,
        outputs=answer
    )

    # --------------------------------------------------------
    # Expiry Analysis
    #
    # IMPORTANT:
    # Do NOT send this through the SQL Agent.
    # --------------------------------------------------------

    expiry_button.click(
        fn=expiry_analysis,
        inputs=None,
        outputs=answer
    )

    # --------------------------------------------------------
    # Revenue Improvement
    #
    # IMPORTANT:
    # Do NOT send this through the SQL Agent.
    # --------------------------------------------------------

    revenue_button.click(
        fn=improve_revenue,
        inputs=None,
        outputs=answer
    )

    # --------------------------------------------------------
    # Product Bundles
    #
    # IMPORTANT:
    # Do NOT send this through the SQL Agent.
    # --------------------------------------------------------

    basket_button.click(
        fn=product_bundles,
        inputs=None,
        outputs=answer
    )

    # --------------------------------------------------------
    # Executive Dashboard
    # --------------------------------------------------------

    dashboard_button.click(
        fn=executive_dashboard,
        inputs=None,
        outputs=answer
    )


# ============================================================
# START APPLICATION
# ============================================================

if __name__ == "__main__":

    print("=" * 70)
    print("GROCERY AI")
    print("=" * 70)

    print(
        "Starting Gradio application..."
    )

    print(
        "Open the URL shown below in your browser."
    )

    print("=" * 70)

    app.launch(
        server_name="127.0.0.1",
        server_port=7860,
        inbrowser=True,
        theme=gr.themes.Soft()
    )