# 🛒 Grocery-AI

### AI-Powered Grocery Store Business Intelligence Platform

Grocery-AI is an AI-powered business intelligence application designed to help grocery store owners understand their business through **natural-language questions and data-driven analytics**.

The application connects to an **Oracle Database** containing grocery store operational data and uses AI-powered SQL generation, analytics, and business decision logic to turn raw business data into actionable insights.

Instead of manually writing SQL queries or navigating multiple reports, a store owner can ask questions such as:

> **"What were my total sales in July 2026?"**

> **"What are my top 5 products by revenue?"**

> **"Which products are about to expire?"**

> **"Which products need to be reordered?"**

> **"Which category generates the most revenue?"**

Grocery-AI analyzes the underlying Oracle data and provides business-oriented answers.

---

## 🚀 Key Features

### 🤖 Natural Language Business Queries

Ask business questions in plain English instead of writing SQL.

Examples:

* What were my sales this month?
* What were my sales last month?
* What are my top 5 products?
* Which product sells the least?
* Which category generates the most revenue?
* Which products need to be reordered?
* What products are expiring soon?
* How much did I spend on purchases?
* What are my employee payroll expenses?

---

### 🧠 AI-Powered SQL Agent

The application translates natural-language questions into Oracle SQL queries.

**Workflow:**

```text
User Question
      ↓
AI / SQL Agent
      ↓
Schema Context
      ↓
Oracle SQL Generation
      ↓
SQL Execution
      ↓
Business Result
      ↓
AI Explanation
```

The SQL agent is designed to understand the grocery store database structure and generate queries against the appropriate tables.

---

### 📊 Sales & Revenue Analytics

Analyze store performance across different time periods.

Capabilities include:

* Daily sales
* Monthly sales
* Revenue analysis
* Product revenue
* Category revenue
* Sales trends
* Best-selling products
* Worst-selling products

---

### 📦 Inventory Analytics

Monitor inventory and identify products that may require attention.

Examples:

* Low-stock products
* Reorder candidates
* Inventory availability
* Product-level inventory analysis

---

### ⏰ Expiry Tracking

Identify products that are approaching their expiry date.

This can help grocery store owners:

* Reduce product waste
* Create promotions
* Prioritize inventory movement
* Identify products requiring immediate attention

---

### 🛍️ Product Analytics

Analyze product-level performance using:

* Units sold
* Revenue
* Product rankings
* Category performance
* Best-selling products
* Worst-selling products

---

### 🧺 Market Basket Analysis

Grocery-AI includes market basket analysis to identify products that are frequently purchased together.

The analysis includes metrics such as:

* Support
* Confidence
* Lift

Example:

```text
Basmati Rice 10lb
        +
Wheat Flour 5lb

Support     : 0.008
Confidence  : 0.1351
Lift        : 2.279
```

These relationships can be used to support:

* Product bundling
* Cross-selling
* Store placement
* Promotions
* Recommendation strategies

---

### 💡 Business Decision Engine

The project goes beyond simply returning database results.

The business decision layer can transform analytics into actionable recommendations.

For example:

```text
Low Sales Product
        ↓
Identify Product
        ↓
Analyze Historical Performance
        ↓
Generate Business Recommendation
        ↓
Promotion / Discount / Visibility Strategy
```

Potential recommendations include:

* Promotions
* Discounts
* Product bundles
* Loyalty incentives
* Increased product visibility
* Inventory actions

---

## 🗄️ Oracle Database

Grocery-AI uses **Oracle Database** as the operational data store.

The database contains multiple business domains including:

```text
STORE
SUPPLIERS
PRODUCTS
EMPLOYEES
SALES
SALE_ITEMS
INVENTORY
PURCHASES
PURCHASE_ITEMS
EXPIRY_TRACKING
PAYROLL
EXPENSES
```

### Current Dataset

The project includes a realistic grocery store dataset containing approximately:

| Entity          | Records |
| --------------- | ------: |
| Store           |       1 |
| Suppliers       |       7 |
| Products        |      28 |
| Employees       |      10 |
| Sales           |   8,725 |
| Sale Items      |  38,548 |
| Inventory       |      28 |
| Purchases       |     113 |
| Purchase Items  |     363 |
| Expiry Tracking |       8 |
| Payroll         |     170 |
| Expenses        |     114 |

This provides enough data to demonstrate realistic business intelligence and AI-driven analysis.

---

## 🏗️ Architecture

```text
                    ┌─────────────────────┐
                    │       User          │
                    │ Natural Language    │
                    │     Question        │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │    Grocery-AI       │
                    │   Application/UI    │
                    └──────────┬──────────┘
                               │
              ┌────────────────┼────────────────┐
              │                │                │
              ▼                ▼                ▼
       ┌────────────┐   ┌──────────────┐  ┌──────────────┐
       │ SQL Agent  │   │   Analytics  │  │   Business   │
       │            │   │    Engine    │  │   Decision   │
       └─────┬──────┘   └──────┬───────┘  └──────────────┘
             │                 │
             └────────┬────────┘
                      ▼
              ┌───────────────┐
              │ Oracle Database│
              │               │
              │ Sales         │
              │ Inventory     │
              │ Products      │
              │ Purchases     │
              │ Payroll       │
              │ Expenses      │
              │ Expiry        │
              └───────────────┘
```

---

## 🧩 Project Structure

```text
Grocery-AI/
│
├── app.py
│
├── grocery_ai.py
├── grocery_sql_agent.py
├── oracle_connection.py
├── sql_executor.py
├── schema_context.py
│
├── business_analyst.py
├── business_decision_engine.py
│
├── dashboard_analytics.py
├── grocery_dashboard.py
├── inventory_analytics.py
├── product_analytics.py
├── market_basket.py
│
├── importoracledb.py
├── llm_test.py
│
├── queries_testing.txt
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 🛠️ Technology Stack

| Technology             | Purpose                                           |
| ---------------------- | ------------------------------------------------- |
| Python                 | Application and analytics                         |
| Oracle Database        | Business data storage                             |
| LangChain              | AI/LLM orchestration                              |
| LLM                    | Natural-language understanding and SQL generation |
| Gradio                 | User interface                                    |
| Pandas                 | Data analysis                                     |
| SQL                    | Business data querying                            |
| Market Basket Analysis | Product association analysis                      |

---

## 📈 Example Business Questions

Grocery-AI can answer questions such as:

### Sales

```text
What were my total sales in July 2026?
```

### Product Performance

```text
What are my top 5 products by revenue?
```

### Category Analysis

```text
Which product category generates the most revenue?
```

### Inventory

```text
Which products need to be reordered?
```

### Expiry

```text
Which products are expiring within the next 10 days?
```

### Product Performance

```text
What was the worst-selling product in July 2026?
```

### Business Recommendations

```text
What promotions can I run to improve revenue?
```

---

## 🔐 Configuration

Database credentials and API keys should **never be committed to GitHub**.

Use environment variables or a local `.env` file for sensitive configuration.

Example:

```text
ORACLE_USER=your_username
ORACLE_PASSWORD=your_password
ORACLE_DSN=your_database_connection
API_KEY=your_api_key
```

The `.env` file should remain excluded through `.gitignore`.

---

## ⚙️ Installation

Clone the repository:

```bash
git clone https://github.com/sknatarajan7/Grocery-AI.git
cd Grocery-AI
```

Create a virtual environment:

### Windows

```powershell
python -m venv .venv
.venv\Scripts\activate
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Configure your Oracle database connection and required AI/LLM credentials using environment variables.

---

## ▶️ Running the Application

After configuring the environment:

```powershell
python app.py
```

The application launches the Grocery-AI interface where users can interact with the system using natural-language business questions.

---

## 🔮 Future Enhancements

Planned enhancements include:

* AI-powered executive dashboard
* Automated daily business reports
* Sales forecasting
* Inventory demand forecasting
* Automated reorder recommendations
* Supplier performance analysis
* Profit and margin analysis
* Customer segmentation
* Promotion optimization
* AI-generated management summaries
* Multi-agent business analysis
* Automated anomaly detection
* Advanced recommendation engine
* Integration with additional business systems

---

## 🎯 Project Goal

The long-term goal of Grocery-AI is to build an **AI-powered business back office for small and medium-sized grocery stores**.

The vision is to allow a business owner to interact with their business data conversationally:

```text
                 ┌─────────────────────┐
                 │    Store Owner      │
                 └──────────┬──────────┘
                            │
                    "How is my store
                     performing?"
                            │
                            ▼
                 ┌─────────────────────┐
                 │     Grocery-AI      │
                 └──────────┬──────────┘
                            │
              ┌─────────────┼─────────────┐
              ▼             ▼             ▼
           Sales        Inventory      Expenses
              │             │             │
              └─────────────┼─────────────┘
                            ▼
                  Business Intelligence
                            │
                            ▼
                    AI Recommendations
```

Instead of requiring a business owner to understand databases, SQL, or analytics, Grocery-AI aims to make business intelligence accessible through **natural-language conversations and actionable AI recommendations**.

---

## 📌 Project Status

**Active Development**

The current version includes:

* Oracle grocery store database
* Natural-language SQL agent
* Sales analytics
* Product analytics
* Inventory analytics
* Expiry tracking
* Business analysis
* Business decision engine
* Market basket analysis
* Gradio-based application

More AI-powered business intelligence capabilities will be added as the project evolves.

---

## 👨‍💻 Author

**Saravana Kumar Natarajan**

GitHub: [@sknatarajan7](https://github.com/sknatarajan7)

---

⭐ If you find this project useful, consider giving the repository a star.
