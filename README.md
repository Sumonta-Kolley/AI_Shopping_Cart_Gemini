<div align="center">
 
# 🛒 SmartCart Studio
 
### A smart shopping cart manager with a modern Streamlit dashboard, a command-line version, billing with coupons, visual analytics and a Google Gemini AI shopping advisor.
 
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Web%20App-FF4B4B?logo=streamlit&logoColor=white)
![Gemini](https://img.shields.io/badge/Google-Gemini%20AI-4285F4?logo=googlegemini&logoColor=white)
![Altair](https://img.shields.io/badge/Altair-Charts-1F77B4)
![Pandas](https://img.shields.io/badge/Pandas-Data-150458?logo=pandas&logoColor=white)
![Level](https://img.shields.io/badge/Level-Beginner%20to%20Intermediate-F5C15D)
 
</div>
 
---
 
## 📑 Table of Contents
 
- [✨ Features](#-features)
- [🧭 How It Works](#-how-it-works)
- [🧰 Tech Stack](#-tech-stack)
- [📂 Project Structure](#-project-structure)
- [🖥️ The Web App (6 Pages)](#️-the-web-app-6-pages)
- [⌨️ The Command-Line App](#️-the-command-line-app)
- [💳 Billing, Coupons and Tax](#-billing-coupons-and-tax)
- [🤖 The Gemini AI Advisor](#-the-gemini-ai-advisor)
- [🚀 Getting Started (Step by Step)](#-getting-started-step-by-step)
- [🧪 Quick Tour](#-quick-tour)
- [⚙️ Customising the Project](#️-customising-the-project)
- [🧯 Troubleshooting](#-troubleshooting)
- [📌 Known Limitations](#-known-limitations)
- [🗺️ Ideas for Improvement](#️-ideas-for-improvement)
- [📄 License](#-license)
 
---
 
## ✨ Features
 
| | Feature | Description |
|---|---|---|
| ➕ | **Add and edit products** | Add items by hand or with one-tap quick-add, then change quantity and price, or remove them. |
| 🛍️ | **Manage the cart** | Search by name, sort, switch between card and table views, and export the cart as a text file. |
| 💳 | **Billing with coupons** | Apply `SAVE10` or `SAVE20`, choose a tax rate and download a text receipt. |
| 📊 | **Visual analytics** | KPI cards, a spend-by-product bar chart and a budget-share donut chart. |
| 🤖 | **Gemini AI advisor** | Analyse your cart, check a budget, compare products, ask questions and build a shopping list. |
| 🛡️ | **Advisory-only AI** | Gemini gives suggestions but never changes your cart. |
| ⌨️ | **Command-line version** | A 25-option menu that uses the same shopping logic. |
| 🧱 | **Clean design** | Business logic, interfaces and AI code live in separate files. |
 
---
 
## 🧭 How It Works
 
```mermaid
flowchart TB
    W["🖥️ streamlit_app.py<br/>Web interface"] --> L
    C["⌨️ cart_dashboard.py + main.py<br/>Command-line menu"] --> L
    L["🧱 cart_operations.py<br/>All cart logic<br/>(lists and functions)"]
    W --> A["🤖 ai_assistant.py<br/>Gemini helper functions"]
    A --> L
    A <--> G["☁️ Google Gemini API"]
```
 
- **One shared brain.** Both the web app and the command-line app call the same functions in `cart_operations.py`.
- **The cart is a list of lists.** Each item is `[product_id, name, price, quantity]`, for example `[101, "Laptop Bag", 1499.0, 1]`.
- **Gemini only reads.** `ai_assistant.py` turns the cart into a text report, sends it to Gemini with a prompt, and shows the reply. It never edits the cart.
 
---
 
## 🧰 Tech Stack
 
| Tool | Used for |
|---|---|
| **Python** | All application logic (plain lists and functions) |
| **Streamlit** | Web interface, navigation, forms and downloads |
| **Pandas** | Tables behind the cart view and charts |
| **Altair** | Bar and donut charts |
| **google-genai** | Calling Google Gemini |
| **python-dotenv** | Loading the API key from `.env` |
 
---
 
## 📂 Project Structure
 
```text
smartcart-studio/
├── streamlit_app.py     # 🖥️ Streamlit web app (6 pages)
├── main.py              # ⌨️ Command-line entry point
├── cart_dashboard.py    # ⌨️ Command-line menu (25 options)
├── cart_operations.py   # 🧱 Shopping cart logic: add, search, bill, coupons, reports
├── ai_assistant.py      # 🤖 Google Gemini helper functions
├── test_gemini.py       # 🧪 Quick check that Gemini works
├── requirements.txt     # 📋 Dependencies
├── .env                 # 🔑 Your API key (create this yourself, never upload it)
├── .gitignore           # 🚫 Keeps .env out of GitHub
├── LICENSE              # 📄 MIT License
└── README.md
```
 
> 📝 If your entry file is called `main_1.py`, rename it to `main.py`.
 
---
 
## 🖥️ The Web App (6 Pages)
 
Use the sidebar to move between pages. The sidebar also shows a live cart summary (total, items, quantity, active coupon) and a **Clear Entire Cart** button with a confirmation step.
 
| Page | What you can do |
|---|---|
| 🏠 **Dashboard** | See key numbers (unique products, total units, subtotal, average price), a coupon progress bar, the cart table and highlights for the highest-priced and most economical items. An empty cart offers **Load Sample Cart**. |
| ➕ **Add Product** | Fill in a form (ID, name, price, quantity), or tap an item in the **Quick-Add Catalog** of six products. |
| 🛍️ **Manage Cart** | Search by name, sort by price or name, switch between **Cards** and **Table**, change quantities with ➖/➕, edit quantity and price, remove items, and export a `.txt` report. |
| 💳 **Billing & Coupons** | Apply a coupon, set the tax rate, see a digital invoice, generate a bill and download the receipt. |
| 📊 **Cart Analytics** | KPI cards, a spend-by-product bar chart, a budget-share donut chart and a low-quantity alert. |
| 🤖 **AI Assistant** | Five Gemini tools in tabs (see below). |
 
---
 
## ⌨️ The Command-Line App
 
Run it with `python main.py` for a menu-driven version with these options:
 
| Group | Options |
|---|---|
| **Add and view** | 1 Add Product · 2 View Cart · 3 Search by ID · 4 Search by Name |
| **Change** | 5 Update Quantity · 6 Update Price · 7 Delete Product · 8 Clear Cart |
| **Billing** | 9 Subtotal · 10 Generate Bill · 11 Apply Coupon |
| **Insights** | 12 Count Products · 13 Most Expensive · 14 Cheapest · 18 Cart Summary · 22 Average Price |
| **Filters** | 19 Products Above Price · 20 Products Below Price · 21 Low Quantity Products |
| **Organise** | 15 Sort by Price · 16 Sort by Name · 17 Reverse Cart · 23 Merge Duplicates |
| **Export / exit** | 24 Export Cart Report · 25 Exit |
 
Number inputs are checked, so typing text where a number is expected asks again instead of crashing.
 
---
 
## 💳 Billing, Coupons and Tax
 
| Coupon | Discount | Minimum cart total |
|---|---|---|
| `SAVE10` | 10% | Rs. 1,000 |
| `SAVE20` | 20% | Rs. 5,000 |
 
**How the final amount is calculated:**
 
```text
Subtotal       = sum of (price × quantity)
Discount       = coupon percentage of the subtotal
Taxable amount = Subtotal − Discount
Tax            = Taxable amount × tax rate (default 5%, slider 0–28% in the web app)
Final amount   = Taxable amount + Tax
```
 
**Worked example (the sample cart, with `SAVE20` and 5% tax):**
 
| Item | Amount |
|---|---|
| Subtotal (5 sample products) | Rs. 7,445.00 |
| Discount (20%) | − Rs. 1,489.00 |
| Tax (5% of Rs. 5,956.00) | Rs. 297.80 |
| **Final payable** | **Rs. 6,253.80** |
 
A progress bar in the web app shows how close you are to unlocking each coupon.
 
---
 
## 🤖 The Gemini AI Advisor
 
The **AI Assistant** page has five tabs. Each one sends your cart report (and your question or budget) to Gemini and shows the answer.
 
| Tab | What it does |
|---|---|
| 🔍 **Analyze Cart** | Summarises your spending, pricey picks, saving ideas and suggestions. |
| 💰 **Budget Advisor** | Checks whether your cart fits a budget you enter and suggests ways to save. |
| ⚖️ **Compare Products** | Compares the products in your cart by price and value (needs at least two). |
| 💬 **Ask Question** | Answers a free-form question about your cart. |
| 📝 **Shopping List** | Suggests categories and estimated price ranges for a budget and a purpose. |
 
**Safety by design:**
- Gemini **only advises** and never changes the cart.
- Prompts tell the model to use the supplied cart information and not to invent product prices. In the shopping-list tab, prices are labelled as estimates.
- If the API key is missing or a request fails, the app shows a clear message instead of crashing.
 
> ⚠️ AI answers can be wrong. Treat them as suggestions, and check real prices yourself.
 
---
 
## 🚀 Getting Started (Step by Step)
 
### ✅ Prerequisites
 
- **Python 3.10 or newer**
- **pip**
- A **Gemini API key** from [Google AI Studio](https://aistudio.google.com/app/apikey). The key is **optional**: everything except the AI Assistant page works without it.
 
---
 
### Step 1 · Get the project
 
```bash
git clone <your-repository-url>
cd smartcart-studio
```
 
Or download the ZIP and extract it.
 
---
 
### Step 2 · Create a virtual environment
 
**Windows (PowerShell)**
 
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```
 
**macOS / Linux**
 
```bash
python3 -m venv .venv
source .venv/bin/activate
```
 
✅ You should see `(.venv)` at the start of your prompt.
 
---
 
### Step 3 · Install dependencies
 
Create a file named `requirements.txt` with these lines:
 
```text
streamlit
pandas
altair
google-genai
python-dotenv
```
 
Then install:
 
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```
 
> The web app uses newer Streamlit features (such as `width="stretch"`, `st.segmented_control` and `st.html`), so use a **recent Streamlit version**. Run `pip install --upgrade streamlit` if you see errors about these.
 
---
 
### Step 4 · Add your API key 🔑 (optional)
 
Create a file named **`.env`** in the project folder with this:
 
```env
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-3.5-flash
```
 
- `GEMINI_MODEL` is optional. If you leave it out, the project uses its built-in default.
- No quotes and no spaces around `=`.
- The file name starts with a dot and has no other extension (not `.env.txt`).
 
> 🔒 **Never upload `.env` to GitHub.** Add it to `.gitignore` first (see the Troubleshooting section).
 
---
 
### Step 5 · Test Gemini (optional) 🧪
 
```bash
python test_gemini.py
```
 
You should see five money-saving shopping tips. If you see "Gemini API key is missing", check your `.env` file.
 
---
 
### Step 6 · Launch the app 🚀
 
**🖥️ Web app (recommended)**
 
```bash
streamlit run streamlit_app.py
```
 
Open the URL Streamlit prints (usually **http://localhost:8501**).
 
**⌨️ Command-line app**
 
```bash
python main.py
```
 
> If `streamlit` isn't found, use `python -m streamlit run streamlit_app.py`.
 
---
 
## 🧪 Quick Tour
 
1. On the **Dashboard**, click **✨ Load Sample Cart**. Five products appear.
2. Open **🛍️ Manage Cart**, search for "mouse", and try the ➖/➕ buttons.
3. Open **💳 Billing & Coupons**, click **Apply SAVE20 (20%)**, and watch the invoice update.
4. Click **⬇️ Download Receipt (.txt)**.
5. Open **📊 Cart Analytics** to see the charts.
6. Open **🤖 AI Assistant** and click **Analyze My Cart** (needs your API key).
 
---
 
## ⚙️ Customising the Project
 
| What to change | Where |
|---|---|
| **Gemini model** | `GEMINI_MODEL` in `.env` |
| **AI creativity and length** | `temperature=0.7` and `max_output_tokens=2000` in `ai_assistant.py` |
| **AI prompts** | The prompt text inside each function of `ai_assistant.py` |
| **Coupons** | `apply_coupon()` in `cart_operations.py` (and the progress-bar text in `streamlit_app.py`) |
| **Default tax rate** | `tax_percentage=5` in `cart_operations.py`, and the slider in the Billing page |
| **Low-quantity limit** | `limit=2` in `low_quantity_products()` |
| **Quick-add products** | `DEMO_CATALOG` in `streamlit_app.py` |
| **Colours and fonts** | `THEME` and `inject_custom_css()` in `streamlit_app.py` |
 
---
 
## 🧯 Troubleshooting
 
| Problem | Fix |
|---|---|
| "Gemini API key is missing. Check your .env file." | Create `.env` next to the Python files with `GEMINI_API_KEY=...`, make sure it isn't named `.env.txt`, then restart the app. |
| "Gemini error: ..." with `API key not valid` | Copy a fresh key from Google AI Studio and check for extra spaces or quotes. |
| "Gemini error: ..." mentioning the model | The model name may not be available to you. Set `GEMINI_MODEL` in `.env` to a current Gemini model. |
| Quota or rate-limit error | Wait a minute and try again, or check your usage limits in Google AI Studio. |
| `ModuleNotFoundError` | Activate your virtual environment and run `pip install -r requirements.txt`. |
| Errors about `width="stretch"`, `segmented_control` or `st.html` | Your Streamlit is too old. Run `pip install --upgrade streamlit`. |
| `python main.py` says the file isn't found | Rename `main_1.py` to `main.py`. |
| The cart disappeared | The web app stores the cart in the browser session. Refreshing the page starts a new cart. |
| An item's price didn't change when added again (command line) | See Known Limitations: adding an existing ID only increases the quantity. |
| `streamlit` not recognised | Use `python -m streamlit run streamlit_app.py`. |
 
### Keep your key private (`.gitignore`)
 
Create a `.gitignore` file containing:
 
```text
.venv/
__pycache__/
*.pyc
.env
```
 
---
 
## 📌 Known Limitations
 
- 💾 **Nothing is saved.** The cart lives in memory (browser session or running program), so it resets on refresh or exit.
- 🔀 **Sorting changes the real cart.** In the web app, choosing a sort order re-orders the cart itself, and "Current Order" can't bring the old order back.
- 🆔 **Command line and duplicate IDs.** Adding a product with an ID already in the cart increases its quantity even if the name or price you typed is different. The web app blocks this case.
- 🎟️ **Two fixed coupons.** Coupon codes and rules are written in the code.
- 🧾 **Text receipts only.** Bills are plain text, not PDF.
- 🤖 **AI is advisory and can be wrong.** It also sends your cart contents to Google's Gemini service.
- 🏷️ **No real product data.** Prices are whatever you type in.
- 🎓 This is a learning project, not a real checkout system. It takes no payments.
 
---
 
## 🗺️ Ideas for Improvement
 
- [ ] Save the cart to a file or SQLite so it survives restarts
- [ ] Download the bill as a PDF
- [ ] Add more coupon types (fixed amount, first-order, expiry dates)
- [ ] Let users upload a product list from CSV
- [ ] Add product categories and a category chart
- [ ] Add a "Remember my budget" setting for the AI tabs
- [ ] Add a chat-style AI assistant with memory
- [ ] Add automated tests for `cart_operations.py`
- [ ] Deploy on Streamlit Community Cloud (store the API key as a secret)
 
---
 
## 📄 License
 
This project is licensed under the [MIT License](LICENSE).
 
---
 
<div align="center">
 
**Built for learning 🎓 · Powered by Streamlit 🎈 and Google Gemini ✨ · Shop smarter, spend wiser 🛒**
 
⭐ If this project helped you, consider giving it a star!
 
</div>
 
