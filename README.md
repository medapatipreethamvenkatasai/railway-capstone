\# Railway Track Fault Detection — Capstone Project (Multi-Agent System)



\## Summary

This project demonstrates a multi-agent pipeline (VisionAgent, SafetyAgent, MaintenanceAgent, ReportAgent) built with ADK-style design patterns for railway track fault detection from images. It performs segmentation, severity classification, human-in-the-loop approval for critical incidents, persistent incident storage, report generation (PDF), and observability logging.



\## Repo structure

railway-capstone/

├─ data/

│ ├─ raw/

│ ├─ processed/

│ ├─ reports/

│ └─ incidents.jsonl

├─ models/

├─ notebooks/

│ └─ 06\_demo\_and\_report.ipynb

├─ src/

│ ├─ inference\_tool.py

│ ├─ agents/

│ │ ├─ vision\_agent.py

│ │ ├─ safety\_agent.py

│ │ ├─ maintenance\_agent.py

│ │ └─ report\_agent.py

│ └─ observability.py

├─ requirements.txt

└─ README.md



🚀 Project Overview



Railway infrastructure safety is one of the most important challenges in transportation systems. Faults such as cracks, gaps, misalignment, and broken sleepers can lead to major accidents.



This project demonstrates a multi-agent AI system that:



Detects faults in railway track images



Classifies severity (Low / Medium / Critical)



Pauses for human approval when severity is Critical



Stores historical incidents in persistent memory



Generates professional maintenance reports (PDF)



Logs every important agent event (observability)



This solution showcases how AI Agents + Computer Vision + Human-in-the-loop + Memory can work together to solve a real-world safety problem.



🎯 Key Features (What This Project Demonstrates)



This project integrates 5 core agent concepts required by the Kaggle Capstone:



Feature	Implemented?	Description

Tool Use	✔	VisionAgent uses segmentation model (tool)

Multi-Agent System	✔	VisionAgent, SafetyAgent, MaintenanceAgent, ReportAgent

Long-Running Operation (Human-in-the-loop)	✔	Critical severity pauses pipeline until user approval

Sessions \& Memory	✔	Incidents stored to data/incidents.jsonl

Observability (Logs, Traces)	✔	Event logging through observability.py



🧠 System Architecture



&nbsp;     ┌──────────────┐

&nbsp;     │   Input Img   │

&nbsp;     └───────┬──────┘

&nbsp;             │

&nbsp;  ┌──────────▼───────────┐

&nbsp;  │     VisionAgent       │

&nbsp;  │  (Segmentation Tool)  │

&nbsp;  └──────────┬───────────┘

&nbsp;             │ Detection

&nbsp;  ┌──────────▼───────────┐

&nbsp;  │     SafetyAgent       │

&nbsp;  │ Classify severity     │

&nbsp;  │ If Critical -> pause  │

&nbsp;  └──────────┬───────────┘

&nbsp;             │ Approved?

&nbsp;           Yes ↓

&nbsp;  ┌──────────▼───────────┐

&nbsp;  │  MaintenanceAgent     │

&nbsp;  │ Store incident (memory)│

&nbsp;  └──────────┬───────────┘

&nbsp;             │

&nbsp;  ┌──────────▼───────────┐

&nbsp;  │   ReportAgent         │

&nbsp;  │ Generate PDF Summary  │

&nbsp;  └──────────┬───────────┘

&nbsp;             │

&nbsp;     ┌───────▼────────┐

&nbsp;     │   Final Output  │

&nbsp;     │   PDF + Logs    │

&nbsp;     └─────────────────┘



🛠️ How to Run the Project



1\. Activate virtual environment

cd railway-capstone

venv\\Scripts\\activate



2\. Run the full pipeline

python -m src.run\_pipeline



3\. Open generated report

start data\\reports\\<report\_name>.pdf



4\. View logs

Get-Content data\\agent\_logs.log -Tail 50



📊 Dataset



You can use any images of:



Normal railway tracks



Damaged railway tracks



This project works on 512×512 standardized JPG/JPEG/PNG images.



Place them in:



data/raw/

data/processed/



🤖 Agents Overview



1\. VisionAgent



Uses PyTorch UNet segmentation model



Returns mask, bounding box, confidence, area



2\. SafetyAgent



Computes severity



If Critical → triggers long-running operation



Saves a pending approval in pending\_approvals.jsonl



3\. MaintenanceAgent



Writes incidents to memory (JSONL database)



Generates incident ID



Marks status as "reported" or "approved"



4\. ReportAgent



Creates PDF report



Includes:



image



overlay mask



bbox



severity



timestamp



trace id



📁 Files Explained

File	Description

src/inference\_tool.py	Runs segmentation model on image

src/agents/vision\_agent.py	Agent wrapper for segmentation

src/agents/safety\_agent.py	Severity classification

src/agents/maintenance\_agent.py	Memory, incident store

src/agents/report\_agent.py	PDF generator

src/observability.py	Logs/traces utilities

notebooks/06\_demo\_and\_report.ipynb	Kaggle demo notebook

data/incidents.jsonl	Incident memory

data/pending\_approvals.jsonl	Stores paused decisions

data/reports/\*.pdf	Output reports

🧪 Evaluation



The notebook includes:



1)Sample detections

2)Severity classification results

3)PDF output

4)Log analysis

5)Memory lookup of past incidents

