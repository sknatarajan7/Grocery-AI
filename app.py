import gradio as gr

from grocery_sql_agent import (
    generate_sql,
    validate_sql,
    generate_answer
)

from sql_executor import execute_query


# ============================================================
# GROCERY AI PIPELINE
# ============================================================

def analyze_question(question):

    if not question or not question.strip():
        return (
            "Please enter a question.",
            "",
            ""
        )

    question = question.strip()

    # --------------------------------------------------------
    # 1. Generate SQL
    # --------------------------------------------------------

    try:

        sql = generate_sql(question)

    except Exception as e:

        return (
            f"❌ SQL generation failed:\n\n{e}",
            "",
            ""
        )

    # --------------------------------------------------------
    # 2. Validate SQL
    # --------------------------------------------------------

    if not validate_sql(sql):

        return (
            "❌ The generated SQL failed the safety validation.",
            sql,
            ""
        )

    # --------------------------------------------------------
    # 3. Execute SQL
    # --------------------------------------------------------

    try:

        results = execute_query(sql)

    except Exception as e:

        return (
            f"❌ SQL execution failed:\n\n{e}",
            sql,
            ""
        )

    # --------------------------------------------------------
    # 4. Generate Business Answer
    # --------------------------------------------------------

    try:

        answer = generate_answer(
            question,
            results
        )

    except Exception as e:

        return (
            f"❌ Business answer generation failed:\n\n{e}",
            sql,
            str(results)
        )

    # --------------------------------------------------------
    # 5. Return results
    # --------------------------------------------------------

    return (
        answer,
        sql,
        str(results)
    )


# ============================================================
# GRADIO UI
# ============================================================

with gr.Blocks(
    title="Grocery AI"
) as app:

    gr.Markdown(
        """
        # 🛒 Grocery AI
        ### AI-Powered Grocery Store Business Intelligence

        Ask questions about sales, products, inventory,
        purchases, expiry, payroll and expenses.
        """
    )

    question = gr.Textbox(
        label="Ask your business question",
        placeholder="Example: What were my total sales in July 2026?",
        lines=3
    )

    analyze_button = gr.Button(
        "🔍 Analyze",
        variant="primary"
    )

    gr.Markdown("## 🤖 AI Answer")

    answer = gr.Markdown()

    gr.Markdown("## 🔍 Generated SQL")

    sql_output = gr.Code(
        language="sql",
        label="Oracle SQL"
    )

    gr.Markdown("## 📊 Database Results")

    database_output = gr.Textbox(
        label="Query Results",
        lines=8
    )

    analyze_button.click(
        fn=analyze_question,
        inputs=question,
        outputs=[
            answer,
            sql_output,
            database_output
        ]
    )

    question.submit(
        fn=analyze_question,
        inputs=question,
        outputs=[
            answer,
            sql_output,
            database_output
        ]
    )


# ============================================================
# START APPLICATION
# ============================================================

if __name__ == "__main__":

    app.launch()