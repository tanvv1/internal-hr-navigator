# Internal HR Navigator

An AI-powered HR assistant built using the Microsoft Azure AI Foundry SDK and Python. The application helps employees access HR policy information, check leave balances, find employee directory details, and retrieve public holiday information.

## 1. Project Overview

Internal HR Navigator is designed for Northwind Technologies Pvt. Ltd. It provides a conversational interface where employees can ask questions about company policies and workplace-related information.

The application combines:
- **AI Agent:** Understands employee questions and generates responses.
- **HR Function Tools:** Retrieves employee leave balances and department information.
- **Knowledge Retrieval:** Searches uploaded HR policy documents.
- **Web Search:** Retrieves public holiday and statutory information.
- **Conversation Management:** Maintains conversation context and manages conversation history.
- **Evaluation:** Measures response quality, tool selection, latency, and token usage.
- **Telemetry:** Records application traces using OpenTelemetry and Azure Application Insights.

## 2. Project Structure

```text
hr-navigator-evaluation/
│
├── docs/
│   ├── evaluation_report.md
│   ├── Leave_Policy.pdf
│   └── Remote_Work_Guidelines.pdf
│
├── evaluation/
│   ├── dataset/
│   │   └── eval_dataset_from_demo_questions.jsonl
│   ├── results/
│   ├── compare_runs.py
│   └── run_evaluation.py
│
├── hr_navigator/
│   ├── __init__.py
│   ├── agent.py
│   ├── config.py
│   ├── data.py
│   ├── engine.py
│   ├── telemetry.py
│   └── tools.py
│
├── scripts/
│   ├── check_connection.py
│   ├── check_knowledge.py
│   ├── run_demo.py
│   └── run_interactive.py
│
├── tests/
│   └── test_tools.py
│
├── .env
├── .gitignore
├── README.md
└── requirements.txt
```

## 3. Technologies Used

- Python 3.11
- Microsoft Azure AI Foundry
- Azure AI Projects SDK
- Azure Identity
- OpenAI API
- Azure AI Evaluation
- OpenTelemetry
- Azure Monitor and Application Insights
- Pytest
- JSONL for evaluation datasets

## 4. Main Components

### Agent – `hr_navigator/agent.py`

Defines the HR assistant's behaviour, instructions, model configuration, and available tools.

It contains two instruction versions:
- **V1:** Baseline agent instructions.
- **V2:** Refined instructions with improved source usage, privacy rules, and response behaviour.

The agent integrates HR function tools, File Search, and Web Search.

### Configuration – `hr_navigator/config.py`

Loads application settings from the `.env` file, including:
- Azure Foundry project endpoint.
- Model deployment name.
- Vector store ID.
- Employee ID used for the demonstration.

### Employee Data – `hr_navigator/data.py`

Contains the demonstration employee records, leave information, and employee-related data used by the application.

### Conversation Engine – `hr_navigator/engine.py`

Manages agent conversations and execution, including:
- Starting and managing conversations.
- Processing employee questions.
- Executing custom function tools.
- Handling tool calls and retries.
- Managing conversation history.
- Tracking response time and token usage.
- Recording tracing information.

### HR Tools – `hr_navigator/tools.py`

Defines the custom Python functions available to the agent:

**1. `get_leave_balance`**

Retrieves an employee's remaining leave balance for a specified leave type.

**2. `get_employee_directory`**

Retrieves employee information based on department.

The tools apply the application's demonstration access rules to protect employee leave information.

### Telemetry – `hr_navigator/telemetry.py`

Configures OpenTelemetry instrumentation and Azure Monitor integration to record application traces and monitor agent execution.

## 5. HR Knowledge Base

The application uses the following uploaded policy documents:

| Document | Purpose |
|---|---|
| `Leave_Policy.pdf` | Leave entitlements, leave rules, and related policies |
| `Remote_Work_Guidelines.pdf` | Remote work policies, allowances, and workplace guidelines |

These documents are stored in the Azure AI Foundry vector store and accessed through the File Search tool.

## 6. Installation and Setup

### Prerequisites

- Python 3.11
- Microsoft Azure account
- Azure AI Foundry project
- A deployed language model
- Azure CLI
- Access to the configured vector store

### Step 1: Clone or Download the Project

Open the project folder in Visual Studio Code.

### Step 2: Create a Virtual Environment

For Windows PowerShell:

```powershell
py -3.11 -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file in the project root.

Add the following configuration:

```env
FOUNDRY_PROJECT_ENDPOINT=your_foundry_project_endpoint
FOUNDRY_MODEL_DEPLOYMENT_NAME=gpt-4.1-mini
VECTOR_STORE_ID=your_vector_store_id
USE_WEB_SEARCH=true
```

Use the actual endpoint and vector store ID from your Azure AI Foundry project.

Do not share or upload your actual `.env` file because it may contain private configuration.

### Step 5: Authenticate with Azure

```powershell
az login
```

Sign in using the Azure account that has access to your Foundry project.

## 7. Running the Application

Run all commands from the project root directory.

### Check Azure Connection

```powershell
python -m scripts.check_connection
```

This script checks the connection to the configured Azure AI Foundry project.

### Check Knowledge Base

```powershell
python -m scripts.check_knowledge
```

This script checks the configured vector store and its available files.

### Run Demo Mode

```powershell
python -m scripts.run_demo
```

Runs a predefined demonstration covering HR questions, leave balance retrieval, employee directory lookup, policy search, web search, and access restrictions.

### Run Interactive Mode

```powershell
python -m scripts.run_interactive
```

Starts an interactive session where employees can enter their own HR-related questions.

Type `exit` to end the session.

## 8. Evaluation

The evaluation component measures the performance of the HR assistant using a predefined dataset.

### Evaluation Dataset

The dataset is stored at:

`evaluation/dataset/eval_dataset_from_demo_questions.jsonl`

It contains 11 benchmark questions, along with expected answers, context, and expected tool usage.

### Run V1 Evaluation

```powershell
python -m evaluation.run_evaluation --tag v1-baseline --instructions v1
```

### Run V2 Evaluation

```powershell
python -m evaluation.run_evaluation --tag v2-refined --instructions v2
```

### Compare Evaluation Results

```powershell
python -m evaluation.compare_runs v1-baseline v2-refined
```

### Evaluation Metrics

The evaluation measures:

| Metric | Description |
|---|---|
| Groundedness | Measures whether responses are supported by the provided context |
| Relevance | Measures how well responses address the questions |
| Similarity | Compares generated answers with expected answers |
| Tool Selection Accuracy | Measures whether the correct tools were selected |
| Latency | Measures response execution time |
| Token Usage | Tracks input and output token consumption |
| Errors | Tracks failed or unsuccessful requests |

Evaluation results are saved in the `evaluation/results/` directory.

Generated artifacts include per-question results, summary metrics, and Markdown reports.

## 9. Automated Testing

The project uses Pytest to verify the functionality of the HR tools.

Run the tests using:

```powershell
python -m pytest -v
```

The tests cover:
- Retrieving an employee's own leave balance.
- Employee ID validation.
- Preventing unauthorized access to another employee's leave balance.
- HR access to employee information.
- Handling unknown employees.
- Validating leave types.
- Retrieving department information.
- Handling unknown tools and invalid tool arguments.

## 10. Monitoring and Tracing

The application integrates OpenTelemetry with Azure Application Insights.

It records information such as:
- Agent execution traces.
- Model response time.
- Tool execution time.
- Token usage.
- Tool calls and execution details.
- Application errors.

To enable tracing during an evaluation run, use the `--trace` option:

```powershell
python -m evaluation.run_evaluation --tag v2-traced --instructions v2 --trace
```

To view traces:

1. Open the Microsoft Azure AI Foundry portal.
2. Open the configured project.
3. Navigate to **Observe → Traces**.
4. Select the required date range.
5. Open a trace to inspect its details.

Application Insights must be connected to the Foundry project for cloud trace collection.

## 11. Security and Privacy

The application includes demonstration access restrictions for employee leave information.

- Regular employees can access their own leave balance.
- The demonstration HR user can access other employees' leave balances.
- Unauthorized access attempts are denied.
- The assistant is instructed not to invent employee information or HR policies.
- Questions outside the HR domain are politely declined.

**Note:** The application currently uses demonstration employee data and a configured employee ID. It does not implement production-grade user authentication. All employee records and company policies used in the project are illustrative.

Application Insights traces may contain prompts, responses, and tool information. Appropriate access permissions and data-handling practices should be maintained.

## 12. Important Notes

- Run Python commands from the project root directory.
- Ensure the virtual environment is activated before installing or running dependencies.
- Verify the Azure endpoint, model deployment, and vector store ID in `.env`.
- The evaluation process requires access to the configured Azure evaluation services.
- Public holiday and statutory information should be verified against official sources.
- Azure services, model usage, evaluation, and telemetry may incur charges.

## 13. Conclusion

Internal HR Navigator demonstrates how an AI-powered assistant can combine language models, custom Python tools, document-based knowledge retrieval, web search, conversation management, evaluation, and monitoring.

The modular structure separates configuration, agent creation, employee data, tool execution, conversation handling, and telemetry, making the application easier to understand, maintain, test, and extend.
