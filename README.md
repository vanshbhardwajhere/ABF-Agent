
# 🛡️ ABF-Agent  
### **AI Behavioural Forensics Multi-Agent System for Detecting Manipulation & Fraud in Conversations**

ABF-Agent (AI Behavioural Forensics Agent) is a powerful multi-agent system that combines Machine Learning, LLM reasoning (Gemini), and forensic analysis to detect manipulation, coercion, and fraud patterns in conversations.

---

## 📌 Overview

ABF-Agent analyzes any conversation (WhatsApp, Telegram, Instagram, Email, etc.) and produces:

- Full forensic analysis  
- Executive summary (LLM)  
- ML manipulation scores  
- Behavioural red-flag detection  
- Graph visualization of message flow  
- Markdown forensic report  

This system is ideal for:  
✔ Fraud detection  
✔ Harassment/grooming detection  
✔ Online safety  
✔ Threat intelligence  
✔ Enterprise risk workflows  

---

## 🎯 Key Features

### 🔹 Multi-Agent Architecture
- **IngestAgent** → Cleans + normalizes conversation  
- **ExtractorAgent** → Linguistic + behavioural features  
- **ClassifierAgent** → ML manipulation probability  
- **ManipulationAgent** → Gemini reasoning (JSON output)  
- **ReportAgent** → Final forensic report + graph  

### 🔹 Gemini-Powered Reasoning
Uses **Gemini 2.5 Flash Lite** for:
- Deep psychological reasoning  
- Manipulation & fraud detection  
- Severity classification  
- Executive summaries  

### 🔹 ML Risk Scoring
Uses:
- TF-IDF  
- Logistic Regression  
- Custom preprocessing  

### 🔹 Forensic Outputs
- `report.md`  
- `graph.png`  

---

## 🧠 System Flowchart

```
Input Messages
      │
      ▼
IngestAgent ──► ExtractorAgent (parallel)
      │                    │
      ▼                    ▼
ClassifierAgent ─► ManipulationAgent (LLM)
      │
      ▼
ReportAgent ──► report.md + graph.png
```

---

## 📂 Project Structure

```
abf-agent/
│
├── src/
│   ├── core/
│   │   ├── agent.py
│   │   ├── llm_client.py
│   │   ├── config.py
│   │
│   ├── agents/
│   │   ├── ingest_agent.py
│   │   ├── extractor_agent.py
│   │   ├── classifier_agent.py
│   │   ├── manipulation_agent.py
│   │   ├── report_agent.py
│   │
│   ├── tools/
│   │   ├── pii_detector.py
│   │   ├── graph_visualizer.py
│   │
│   ├── models/
│   │   ├── intent_model.pkl
│   │   ├── vectorizer.pkl
│   │
│   ├── run_demo.py
│
└── outputs/
    ├── report_demo-001.md
    ├── graph_demo-001.png
```

---

## ⚙️ Installation

### 1️⃣ Clone Repo
```
git clone https://github.com/yourusername/abf-agent
cd abf-agent
```

### 2️⃣ Install Dependencies
```
pip install -r requirements.txt
```

### 3️⃣ Create `.env`
```
GEMINI_API_KEY=your_key
USE_LLM=true
```

### 4️⃣ Run Demo
```
python src/run_demo.py
```

---

## 🧪 Example
Generated output includes:

### ✔ Executive Summary  
### ✔ ML risk table  
### ✔ LLM red-flag detection  
### ✔ Visual conversation graph  

---

## 🛠️ Tech Stack
- Gemini 2.5 Flash Lite  
- Python  
- scikit-learn  
- NetworkX  
- Matplotlib  

---

## 🤝 Contributing
Pull requests are welcome!

---

## 📜 License
MIT License.

---

