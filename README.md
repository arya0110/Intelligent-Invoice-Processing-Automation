

\# Intelligent Invoice Processing \& Approval Automation



\*\*An end-to-end business process automation project built using Python, n8n, Flask, SQLite and Streamlit.\*\*



\[!\[Python](https://img.shields.io/badge/Python-3.13-blue)]()

\[!\[Flask](https://img.shields.io/badge/API-Flask-black)]()

\[!\[n8n](https://img.shields.io/badge/Automation-n8n-orange)]()

\[!\[SQLite](https://img.shields.io/badge/Database-SQLite-blue)]()

\[!\[Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-red)]()

\[!\[Pytest](https://img.shields.io/badge/Testing-pytest-green)]()



\## Project Overview



Manual invoice processing often involves repetitive data entry,

financial verification, duplicate detection and exception handling.



This project demonstrates an automated invoice-processing pipeline

that extracts information from PDF invoices, validates financial

data, detects duplicates, stores records and routes invoices

according to their validation results.



\## Dashboard Preview



!\[Invoice Automation Dashboard](screenshots/01\_dashboard\_overview.png)



\## Key Features



\- PDF invoice text extraction using pypdf.

\- Supplier and invoice information identification.

\- Configurable VAT-rate validation.

\- VAT calculation and invoice-total verification.

\- Duplicate invoice detection.

\- Missing-field detection.

\- Automated three-way invoice routing.

\- REST API integration using Flask.

\- SQLite database and processing audit logs.

\- Interactive Streamlit dashboard.

\- CSV invoice register export.

\- Automated validation testing using pytest.

\- Repeat-request handling for previously processed files.



\## System Architecture



```mermaid

flowchart TD

&#x20;   A\[Incoming PDF Invoice] --> B\[n8n Local File Trigger]

&#x20;   B --> C\[Flask REST API]

&#x20;   C --> D\[Python PDF Extraction]

&#x20;   D --> E\[Invoice Validation Engine]

&#x20;   E --> F\[SQLite Database]

&#x20;   E --> G\[n8n Switch]

&#x20;   G --> H\[APPROVED]

&#x20;   G --> I\[DUPLICATE]

&#x20;   G --> J\[MANUAL REVIEW]

&#x20;   H --> K\[processed]

&#x20;   I --> L\[rejected]

&#x20;   J --> M\[manual\_review]

&#x20;   F --> N\[Streamlit Dashboard]

```



\## Technology Stack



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



\## Invoice Validation



The system applies configurable business rules to identify:



| Validation | Example |

|---|---|

| Missing supplier | Supplier name unavailable |

| Missing invoice number | Invoice identifier unavailable |

| Duplicate invoice | Same supplier and invoice number |

| VAT mismatch | Incorrect calculated VAT |

| Total mismatch | Incorrect net plus VAT |

| Invalid VAT rate | Rate outside configured allowlist |



Invoices are routed into three categories:



\- \*\*APPROVED:\*\* processed/

\- \*\*DUPLICATE:\*\* rejected/

\- \*\*MANUAL\_REVIEW:\*\* manual\_review/



\## Dashboard Features



\### System Overview



!\[Dashboard Overview](screenshots/01\_dashboard\_overview.png)



\### Invoice Register



!\[Invoice Register](screenshots/02\_invoice\_register.png)



\### Exception Management



!\[Exception Management](screenshots/03\_exception\_management.png)



\### Processing Audit Trail



!\[Audit Trail](screenshots/04\_audit\_trail.png)



\## n8n Automation



The workflow monitors an incoming folder, calls the Flask processing API,

routes invoices based on validation status and moves files to their

respective destination folders.



!\[n8n Workflow](screenshots/05\_n8n\_workflow.png)



\### Successful Execution



!\[Workflow Execution](screenshots/06\_successful\_execution.png)



\## Automated Testing



The initial pytest validation suite contains seven unit tests.



| Test Case | Result |

|---|---|

| Valid invoice approval | PASS |

| Duplicate detection | PASS |

| Missing supplier | PASS |

| Missing invoice number | PASS |

| Incorrect VAT calculation | PASS |

| Incorrect invoice total | PASS |

| Invalid VAT rate | PASS |



\*\*Recorded result: 7 passed.\*\*



!\[Pytest Results](screenshots/07\_pytest\_results.png)



\## Installation and Setup



\### 1. Clone the repository



```bash

git clone https://github.com/arya0110/Intelligent-Invoice-Processing-Automation.git

cd Intelligent-Invoice-Processing-Automation

```



\### 2. Create a virtual environment



```bash

python -m venv .venv

```



Activate on Windows:



```cmd

.venv\\Scripts\\activate

```



\### 3. Install dependencies



```bash

pip install -r requirements.txt

```



\### 4. Generate sample invoices



```bash

python scripts/generate\_invoices.py

```



\### 5. Extract invoice information



```bash

python scripts/extract\_invoices.py

```



\### 6. Validate invoices



```bash

python scripts/validate\_invoices.py

```



\### 7. Initialize the database



```bash

python scripts/database\_manager.py

```



\### 8. Start the Flask API



```bash

python scripts/app.py

```



\### 9. Launch the dashboard



In another terminal:



```bash

streamlit run dashboard/app.py

```



\### 10. Run automated tests



```bash

python -m pytest tests/ -v

```



\## Project Structure



```text

Invoice-Processing-Automation/

├── dashboard/

│   └── app.py

├── database/

├── docs/

├── incoming/

├── invoices/

├── manual\_review/

├── processed/

├── rejected/

├── screenshots/

├── scripts/

│   ├── app.py

│   ├── database\_manager.py

│   ├── extract\_invoices.py

│   ├── generate\_invoices.py

│   └── validate\_invoices.py

├── tests/

│   └── test\_validation.py

├── workflows/

├── .gitignore

├── README.md

└── requirements.txt

```



\## Technical Scope and Limitations



\- Uses synthetic training invoices and fictional supplier data.

\- PDF extraction currently targets text-based PDFs; scanned documents

&#x20; require OCR.

\- VAT rates are configured project validation rules, not a complete

&#x20; German tax-compliance engine.

\- Flask runs locally using its development server.

\- Production deployment would require additional security,

&#x20; authentication, monitoring and operational controls.

\- Seven initial unit tests cover the core validation rules;

&#x20; API and integration testing can be extended.



\## Author



\*\*Arya Rahul Jagtap\*\*



GitHub: https://github.com/arya0110



Project Repository:



https://github.com/arya0110/Intelligent-Invoice-Processing-Automation



