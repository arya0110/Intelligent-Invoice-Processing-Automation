

\# Intelligent Invoice Processing \& Approval Automation



An end-to-end business process automation system that extracts

invoice information, validates financial data, detects duplicates,

and routes invoices using Python, Flask, n8n and SQLite.



\## Project Overview



This project automates key accounts-payable processing tasks.



It combines document extraction, deterministic validation rules,

workflow automation, database management and interactive reporting.



\## Key Features



\- Automated PDF invoice text extraction

\- Supplier and invoice information identification

\- VAT calculation verification

\- Invoice total validation

\- Duplicate invoice detection

\- Missing information detection

\- Three-way invoice routing

\- Automatic file management

\- REST API integration

\- SQLite database and processing audit logs

\- Interactive Streamlit dashboard

\- Automated unit testing using pytest



\## Technology Stack



| Technology | Purpose |

|---|---|

| Python | Core processing |

| Flask | REST API |

| n8n | Workflow automation |

| SQLite | Data storage |

| Streamlit | Management dashboard |

| pypdf | PDF extraction |

| ReportLab | Synthetic invoice generation |

| Pandas | Data analysis |

| Pytest | Automated testing |



\## Architecture



PDF Invoice

&#x20;   |

&#x20;   v

Local File Trigger (n8n)

&#x20;   |

&#x20;   v

Flask REST API

&#x20;   |

&#x20;   v

Python PDF Extraction

&#x20;   |

&#x20;   v

Invoice Validation Engine

&#x20;   |

&#x20;   v

SQLite Database

&#x20;   |

&#x20;   v

n8n Switch Routing

&#x20;   |

&#x20;   +---- APPROVED ------> processed/

&#x20;   |

&#x20;   +---- DUPLICATE -----> rejected/

&#x20;   |

&#x20;   +---- MANUAL REVIEW -> manual\_review/

&#x20;   |

&#x20;   v

Streamlit Management Dashboard



\## Validation Rules



\- Required field validation

\- Duplicate invoice detection

\- Configured VAT rate validation

\- VAT calculation verification

\- Invoice total verification



\## Test Results



The initial automated validation suite contains

7 unit tests covering core business rules.



Latest recorded result: 7 passed.



\## Installation



1\. Clone the repository.

2\. Create a Python virtual environment.

3\. Install dependencies:



&#x20;  pip install -r requirements.txt



4\. Generate the synthetic invoices:



&#x20;  python scripts/generate\_invoices.py



5\. Extract invoice information:



&#x20;  python scripts/extract\_invoices.py



6\. Validate invoices:



&#x20;  python scripts/validate\_invoices.py



7\. Initialize the database:



&#x20;  python scripts/database\_manager.py



8\. Start the Flask API:



&#x20;  python scripts/app.py



9\. Launch the dashboard:



&#x20;  streamlit run dashboard/app.py



10\. Run automated tests:



&#x20;   python -m pytest tests/ -v



\## Test Data



All generated invoices contain fictional supplier and customer

information. They are intended exclusively for software testing

and demonstration.



\## Project Status



Functional local prototype.



The Flask development server is intended for local demonstration,

not production deployment.



\## Author



Arya Rahul Jagtap



Personal project — Business Process Automation



