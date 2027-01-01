# Intelligent Invoice Processing & Approval Automation
![CI](https://github.com/arya0110/Intelligent-Invoice-Processing-Automation/actions/workflows/tests.yml/badge.svg)

**An end-to-end business process automation project built using Python, n8n, Flask, SQLite and Streamlit.**

![Python](https://img.shields.io/badge/Python-3.13-blue)
![Flask](https://img.shields.io/badge/API-Flask-black)
![n8n](https://img.shields.io/badge/Automation-n8n-orange)
![SQLite](https://img.shields.io/badge/Database-SQLite-blue)
![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-red)
![Pytest](https://img.shields.io/badge/Testing-pytest-green)

---

## 1. Project Overview

Manual invoice processing often involves repetitive data entry, financial verification, duplicate detection and exception handling.

This project demonstrates an automated invoice-processing pipeline that extracts information from PDF invoices, validates financial data, detects duplicates, stores records and routes invoices according to their validation results.

The objective is to demonstrate how document processing, workflow automation, database management and software testing can work together in a practical business application.

## 2. Dashboard Preview

The application provides a centralized dashboard for monitoring invoice-processing activities, financial information and exceptions.

![Invoice Automation Dashboard](screenshots/01_dashboard_overview.png)

### Dashboard Highlights

- Invoice processing KPIs
- Approved, duplicate and manual-review counts
- Supplier invoice value analytics
- Searchable invoice register
- Exception management
- Processing audit trail
- CSV invoice register export

## 3. Key Features

- PDF invoice text extraction using pypdf.
- Supplier and invoice information identification.
- Configurable VAT-rate validation.
- VAT calculation and invoice-total verification.
- Duplicate invoice detection using supplier and invoice number.
- Missing-field detection.
- Automated three-way invoice routing.
- REST API integration using Flask.
- SQLite database and processing audit logs.
- Interactive Streamlit dashboard.
- Automatic invoice file movement.
- Repeat-request handling for previously processed invoices.
- Automated validation testing using pytest.

## 4. System Architecture

The system combines Python processing, Flask API communication, n8n workflow orchestration and SQLite persistence.

```mermaid
flowchart TD
    A[Incoming PDF Invoice] --> B[n8n Local File Trigger]
    B --> C[Flask REST API]
    C --> D[Python PDF Extraction]
    D --> E[Invoice Validation Engine]
    E --> F[SQLite Database]
    E --> G[n8n Switch]
    G --> H[APPROVED]
    G --> I[DUPLICATE]
    G --> J[MANUAL REVIEW]
    H --> K[processed]
    I --> L[rejected]
    J --> M[manual_review]
    F --> N[Streamlit Dashboard]
```

## 5. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core processing and validation |
| pypdf | PDF text extraction |
| ReportLab | Synthetic invoice generation |
| Flask | REST API |
| n8n | Workflow automation |
| SQLite | Persistent data storage |
| Streamlit | Management dashboard |
| Pandas | Data analysis |
| Pytest | Automated testing |

## 6. Invoice Validation

The system applies configurable business rules to identify invoice errors and exceptions.

| Validation | Example |
|---|---|
| Missing supplier | Supplier name unavailable |
| Missing invoice number | Invoice identifier unavailable |
| Duplicate invoice | Same supplier and invoice number |
| VAT mismatch | Incorrect calculated VAT |
| Total mismatch | Incorrect net amount plus VAT |
| Invalid VAT rate | Rate outside configured allowlist |

### Automated Routing

Invoices are automatically classified into three categories:

| Validation Status | Destination | Action |
|---|---|---|
| APPROVED | `processed/` | Move approved invoice |
| DUPLICATE | `rejected/` | Isolate duplicate invoice |
| MANUAL_REVIEW | `manual_review/` | Flag for human inspection |

## 7. Dashboard Features

### 7.1 System Overview

Provides an overview of invoice-processing performance through KPI cards and analytics.

![Dashboard Overview](screenshots/01_dashboard_overview.png)

### 7.2 Invoice Register

Displays invoice details, supplier information, invoice numbers, financial values and validation status.

![Invoice Register](screenshots/02_invoice_register.png)

### 7.3 Exception Management

Identifies invoices requiring attention and displays their detected validation issues.

![Exception Management](screenshots/03_exception_management.png)

### 7.4 Processing Audit Trail

Maintains a record of processing events, invoice filenames, detected issues and timestamps.

![Processing Audit Trail](screenshots/04_audit_trail.png)

## 8. n8n Workflow Automation

The n8n workflow monitors the incoming folder and coordinates the invoice-processing pipeline.

Workflow sequence:

1. Detect a newly added PDF.
2. Extract the filename from the incoming file path.
3. Send a processing request to the Flask API.
4. Receive the validation result.
5. Route the invoice through the Switch node.
6. Send the invoice to the appropriate destination.
7. Record processing information in SQLite.

![n8n Workflow](screenshots/05_n8n_workflow.png)

### Successful Workflow Execution

![Successful Execution](screenshots/06_successful_execution.png)



## 9. Automated Testing

The project includes 17 automated tests using pytest, covering
invoice validation, REST API behaviour, error handling,
file management, idempotency and input security validation.

| Test Category | Tests | Result |
|---|---:|---|
| Invoice validation | 7 | PASS |
| REST API and file management | 10 | PASS |
| **Total** | **17** | **17 PASSED** |

### Test Coverage

- Valid invoice approval
- Duplicate invoice detection
- Missing supplier
- Missing invoice number
- Incorrect VAT calculation
- Incorrect invoice total
- Invalid VAT rate
- API health endpoint
- Invalid filename rejection
- Missing invoice handling
- Previously processed invoice handling
- Successful file movement
- Repeated file movement
- Invalid validation status
- Missing request body
- Unsupported file extension
- Path traversal rejection

**Latest local test result: 17 passed in 0.41 seconds.**

![Automated Test Results](screenshots/07_pytest_results.png)

### Continuous Integration

GitHub Actions automatically executes the pytest suite
on pushes and pull requests targeting the main branch.

Run the complete test suite locally:

```bash
python -m pytest tests/ -v
```


## 10. Installation and Setup

### Prerequisites

- Python 3.13
- Node.js
- npm
- n8n
- Git

### Step 1: Clone the repository

```bash
git clone https://github.com/arya0110/Intelligent-Invoice-Processing-Automation.git

cd Intelligent-Invoice-Processing-Automation
```

### Step 2: Create a virtual environment

```bash
python -m venv .venv
```

Activate on Windows:

```cmd
.venv\Scripts\activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Generate sample invoices

```bash
python scripts/generate_invoices.py
```

### Step 5: Extract invoice information

```bash
python scripts/extract_invoices.py
```

### Step 6: Validate invoices

```bash
python scripts/validate_invoices.py
```

### Step 7: Initialize the database

```bash
python scripts/database_manager.py
```

### Step 8: Start the Flask API

```bash
python scripts/app.py
```

The API runs locally at:

`http://127.0.0.1:5000`

Health endpoint:

`http://127.0.0.1:5000/health`

### Step 9: Launch the Streamlit dashboard

Open another terminal, activate the virtual environment and run:

```bash
streamlit run dashboard/app.py
```

The dashboard is available at:

`http://localhost:8501`

### Step 10: Configure n8n

Import the workflow JSON from:

`workflows/invoice_processing_workflow.json`

Configure the Local File Trigger to monitor the project's `incoming` directory.

Keep the Flask API running while executing the workflow.

The exported workflow may require adjustment of local folder paths and HTTP endpoints when used on another computer.

## 11. Project Structure

```text
Invoice-Processing-Automation/
│
├── dashboard/
│   └── app.py
│
├── database/
│
├── docs/
│
├── incoming/
├── invoices/
├── manual_review/
├── processed/
├── rejected/
│
├── screenshots/
│   ├── 01_dashboard_overview.png
│   ├── 02_invoice_register.png
│   ├── 03_exception_management.png
│   ├── 04_audit_trail.png
│   ├── 05_n8n_workflow.png
│   ├── 06_successful_execution.png
│   └── 07_pytest_results.png
│
├── scripts/
│   ├── app.py
│   ├── create_route_test.py
│   ├── database_manager.py
│   ├── extract_invoices.py
│   ├── generate_invoices.py
│   └── validate_invoices.py
│
├── tests/
│   └── test_validation.py
│
├── workflows/
│   └── invoice_processing_workflow.json
│
├── .gitignore
├── README.md
└── requirements.txt
```

## 12. Technical Scope and Limitations

- Uses synthetic training invoices and fictional supplier data.
- PDF extraction currently targets text-based PDFs; scanned documents require OCR.
- VAT rates are configured project validation rules, not a complete German tax-compliance engine.
- Flask runs locally using its development server.
- Production deployment would require additional authentication, security controls, monitoring and operational safeguards.
- The initial automated test suite contains seven validation unit tests. API and broader integration testing can be extended.

## 13. Author

**Arya Rahul Jagtap**

GitHub: [arya0110](https://github.com/arya0110)

### Project Repository

[Intelligent Invoice Processing & Approval Automation](https://github.com/arya0110/Intelligent-Invoice-Processing-Automation)

---

*Developed as a personal project demonstrating Python development, business process automation, REST API integration, data validation, dashboard development and software quality assurance.*
