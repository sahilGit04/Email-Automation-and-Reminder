# 📧 MailFlowX – Email Automation Platform
# 📌 Project Overview

Enterprise Email Automation Platform is a Python-based automation system designed to simulate real-world business communication workflows used by HR teams, sales departments, finance teams, trainers, and operations teams.

The platform automates:
- scheduled reminders
- follow-up emails
- campaign notifications
- webinar alerts
- payment reminders
- onboarding notifications

The project includes:
- automated scheduling system
- email queue management
- analytics tracking
- reporting engine
- multi-template campaign workflows
- Streamlit dashboard for monitoring and visualization

This project demonstrates practical backend automation concepts and operational tooling commonly used in modern organizations.

---

# 🚀 Industry Relevance

Many companies automate repetitive communication tasks to improve:
- operational efficiency
- customer engagement
- internal coordination
- employee productivity

This project simulates workflows used in:
- HR automation systems
- CRM follow-up systems
- training platforms
- finance reminder systems
- productivity tools

---

# ✨ Features

## Core Features
- Automated email scheduling
- SMTP-based email sending
- Personalized email templates
- CSV-based contact management
- Multi-template campaign engine
- Department-specific campaigns
- Retry mechanism for failed emails
- Queue management system
- Logging and monitoring
- CSV report generation

---

## Dashboard Features
- Enterprise-style Streamlit dashboard
- KPI analytics cards
- Department usage analytics
- Campaign performance tracking
- Queue monitoring
- Report downloads
- System logs viewer
- Success vs failure analytics
- Daily email volume trends

---

# 🏢 Department Use Cases

| Department | Use Case |
|---|---|
| HR | Interview reminders, onboarding emails |
| Sales | Lead follow-ups, proposal reminders |
| Finance | Invoice reminders, payroll alerts |
| Training | Webinar notifications, session reminders |
| Operations | Meeting alerts, task reminders |
| Support | Customer feedback requests |

---

# 🧠 System Workflow

```text
Contacts CSV
      ↓
Campaign Configuration
      ↓
Template Selection
      ↓
Queue Generation
      ↓
Scheduler Execution
      ↓
SMTP Email Sending
      ↓
Analytics Tracking
      ↓
Logs + CSV Reports
```

---

# 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core backend development |
| Pandas | CSV processing and analytics |
| Streamlit | Dashboard UI |
| Plotly | Interactive charts |
| SMTP | Email automation |
| Schedule | Task scheduling |
| Dotenv | Environment variable security |
| Logging | Monitoring system |

---

# 📂 Project Structure

```text
enterprise-email-automation-platform/
│
├── analytics/
│   └── analytics.csv
│
├── campaigns/
│   └── campaigns.csv
│
├── dashboard/
│   └── app.py
│
├── data/
│   └── contacts.csv
│
├── logs/
│   └── app.log
│
├── outputs/
│   └── reports.csv
│
├── queue/
│   └── pending_queue.csv
│
├── src/
│   ├── analytics.py
│   ├── email_sender.py
│   ├── queue_manager.py
│   ├── report_generator.py
│   ├── scheduler.py
│   ├── template_manager.py
│   └── utils.py
│
├── templates/
│   ├── hr_template.txt
│   ├── payment_template.txt
│   ├── sales_template.txt
│   └── webinar_template.txt
│
├── .env.example
├── .gitignore
├── main.py
├── README.md
└── requirements.txt
```

---

# ⚙️ Installation Guide

## 1️⃣ Clone Repository

```bash
git clone 
```

---

## 2️⃣ Open Project Folder

```bash
cd enterprise-email-automation-platform
```

---

## 3️⃣ Create Virtual Environment

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### Mac/Linux

```bash
python3 -m venv venv
source venv/bin/activate
```

---

## 4️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

---

# 🔐 Environment Variables

Create a `.env` file in the root directory.

## Example

```env
EMAIL=your_email@gmail.com
PASSWORD=your_gmail_app_password
```

⚠️ Never upload real credentials to GitHub.

---

# ▶️ Running the Project

## Run Backend Scheduler

```bash
python main.py
```

---

## Run Dashboard

```bash
streamlit run dashboard/app.py
```

---

# 📊 Dashboard Modules

## Dashboard
- KPI metrics
- email statistics
- department analytics
- trend visualization

## Campaign Analytics
- campaign-wise performance
- departmental email activity

## Queue Monitor
- pending queue tracking
- processed queue monitoring

## Reports
- downloadable CSV reports
- campaign summaries

## System Logs
- automation execution logs
- failure monitoring

---

# 📈 Analytics Included

The system tracks:
- successful emails
- failed emails
- active campaigns
- department usage
- success rate
- campaign distribution
- email volume trends

---

# 📁 Sample Campaign Types

| Campaign | Department |
|---|---|
| HR Interview Reminder | HR |
| Payroll Notification | Finance |
| Sales Followup | Sales |
| Webinar Alert | Training |
| Daily Standup Alert | Operations |

---

# 📸 Screenshots

## 📊 Dashboard Overview

![Dashboard](images/dashboard.png)

---

## 📈 Campaign Analytics

![Analytics](images/analysis.png)

---

## 🔄 Campaign Workflow

![Workflow](images/campaign_workflow.png)

---

## 📁 Reports Section

![Reports](images/reports.png)
---

# 🔒 Security Practices

- Credentials stored using environment variables
- `.env` excluded using `.gitignore`
- Sensitive files not uploaded
- Dry-run mode supported for safe testing

---

# 📦 Output Files

The system generates:
- analytics CSV
- automation logs
- campaign reports
- queue monitoring files

---

# 🧪 Dry Run Mode

The project supports safe simulation mode.

```python
dry_run=True
```

This allows:
- testing workflows
- generating reports
- validating templates

without sending real emails.

---

# 🧠 Learning Outcomes

Through this project, I learned:

- backend automation systems
- SMTP integration
- workflow orchestration
- queue management
- analytics visualization
- scheduling systems
- modular architecture
- logging and monitoring
- operational tooling
- dashboard development

---

# 📌 Future Improvements

Planned upgrades:
- FastAPI backend
- SQLite/PostgreSQL integration
- Login authentication
- Docker deployment
- Cloud deployment
- Real-time notifications
- Role-based access control
- AI-generated email templates

# 👨‍💻 Author

Sahil

Engineering Student | Python Developer | Automation Enthusiast

---