\# PROJECT.md



\# Vanguard

\### Conversational SIEM Assistant for Investigation \& Automated Threat Reporting



\---



\# Project Objective



Modern Security Information and Event Management (SIEM) platforms such as \*\*Elastic Security\*\* and \*\*Wazuh\*\* provide powerful log collection, threat detection, and correlation capabilities. However, interacting with these platforms requires analysts to understand \*\*KQL (Kibana Query Language)\*\* or \*\*Elasticsearch DSL\*\*, making investigations difficult for junior analysts, IT administrators, students, and organizations without experienced SOC teams.



\*\*Vanguard\*\* is an AI-powered conversational assistant that acts as an intelligent middleware between users and ELK-based SIEMs.



Instead of manually writing complex queries, users can simply ask questions in natural language, such as:



> "Show failed VPN logins from yesterday."



or



> "Generate a malware summary for the last 30 days."



The assistant understands the user's intent, translates it into optimized Elasticsearch DSL/KQL queries, retrieves the relevant data from Elastic SIEM or Wazuh, and presents the results as conversational responses, tables, visual dashboards, and professional investigation reports.



The primary objective is to reduce investigation time, improve analyst productivity, lower the learning curve for SIEM platforms, and make security investigations accessible to both experienced analysts and beginners.



\---



\# Problem Statement



Security analysts spend significant time:



\- Learning Elasticsearch DSL / KQL

\- Searching through thousands of security events

\- Writing repetitive queries

\- Switching between dashboards

\- Creating investigation reports manually



Organizations with small security teams often lack personnel with advanced SIEM expertise.



Vanguard eliminates these barriers by providing an intelligent conversational interface capable of understanding security investigations in plain English.



\---



\# Target Audience



\- Security Operations Centers (SOCs)

\- Cybersecurity Analysts (L1 / L2)

\- Incident Response Teams

\- Managed Security Service Providers (MSSPs)

\- Small \& Medium Businesses (SMBs)

\- IT Administrators

\- Students learning SOC Operations

\- Cybersecurity Trainers \& Educational Labs



\---



\# Key Features



\## Conversational Investigations



Users can investigate security events using natural language.



Examples



\- Show failed logins yesterday

\- Show malware detections this week

\- List suspicious PowerShell executions

\- Which machines generated the most alerts today?

\- Show ransomware alerts from last month



\---



\## Natural Language → Elasticsearch DSL / KQL



The AI automatically converts natural language into optimized Elasticsearch DSL or KQL queries.



Users never need to learn query syntax.



\---



\## Multi-turn Context Awareness



The assistant remembers previous conversation context.



Example



User



> Show failed logins yesterday



User



> Only VPN users



User



> Show only India



The assistant automatically combines all filters into a single optimized query.



\---



\## Intelligent Clarification



Instead of generating incorrect queries, the assistant asks clarifying questions.



Example



User



> Show unusual activity



Assistant



> Are you referring to authentication anomalies, malware detections, privilege escalation events, or network anomalies?



\---



\## Investigation Summaries



Instead of returning raw logs, the assistant summarizes investigations.



Example



\- Total alerts

\- Top affected hosts

\- Most targeted users

\- Peak attack times

\- Top attacker IPs

\- Most common malware families



\---



\## Explain Generated Queries



Users can inspect the generated Elasticsearch DSL/KQL query.



This increases transparency and helps analysts learn SIEM queries.



Example



> Here's the Elasticsearch query I generated...



\---



\## Automated Threat Reports



Generate professional investigation reports with one prompt.



Examples



\- Weekly SOC Summary

\- Malware Investigation Report

\- Failed Authentication Report

\- Executive Security Summary

\- Incident Timeline



Reports include:



\- Executive Summary

\- Findings

\- Statistics

\- Charts

\- Tables

\- Recommendations



Export formats:



\- PDF

\- HTML



\---



\## Interactive Charts



Automatically generate charts such as:



\- Alerts over time

\- Severity distribution

\- Top source IPs

\- Top attacked hosts

\- Malware distribution

\- Geographic attack locations (if available)

\- Authentication trends



\---



\## Schema Awareness



The assistant understands Elastic/Wazuh index mappings.



Instead of guessing field names, it retrieves schema information before building queries, improving accuracy across different SIEM deployments.



\---



\## Secure Middleware Architecture



The assistant acts only as a middleware layer.



It does \*\*not\*\* modify Elastic SIEM or Wazuh.



Communication occurs exclusively through official REST APIs.



\---



\# Technology Stack



\## Frontend



\- Next.js

\- React

\- TypeScript

\- Tailwind CSS

\- shadcn/ui



\---



\## Backend



\- FastAPI

\- Python



\---



\## AI



\- Gemini API



\---



\## Agent Framework



OpenAI Agents SDK



Future scalability:



\- LangGraph (for multi-agent workflows)



\---



\## Memory



Short-term conversational memory



Stores:



\- Previous filters

\- Time ranges

\- Selected hosts

\- Investigation context



\---



\## SIEM Integration



\- Elasticsearch REST API

\- Elastic Security

\- Wazuh



\---



\## Function Calling Tools



\### Elasticsearch Query Tool



Executes generated Elasticsearch DSL queries.



\---



\### Schema Lookup Tool



Retrieves index mappings and field metadata.



\---



\### Report Generation Tool



Creates structured investigation reports.



\---



\### Chart Generation Tool



Builds graphs and visualizations from aggregated SIEM data.



\---



\## Database (Optional)



PostgreSQL



Used for:



\- Saved investigations

\- Conversation history

\- Generated reports

\- User preferences



\---



\## Deployment



Docker



Deployable to:



\- Cloud VM

\- Railway

\- Render



\---



\# High-Level Architecture



User



↓



Next.js Chat Interface



↓



FastAPI Backend



↓



AI Agent (Gemini)



↓



Tool Calling



├── Elasticsearch Query Tool



├── Schema Lookup Tool



├── Report Generator



└── Chart Generator



↓



Elastic Security / Wazuh



↓



Elasticsearch



↓



Formatted AI Response



↓



Tables • Charts • Reports



\---



\# Core Workflow



1\. User asks a question in natural language.

2\. AI identifies the user's intent.

3\. Previous conversation context is retrieved.

4\. Schema Lookup Tool identifies relevant fields.

5\. AI generates optimized Elasticsearch DSL/KQL.

6\. Elasticsearch Query Tool executes the query.

7\. Results are aggregated.

8\. AI summarizes findings.

9\. Charts and tables are generated.

10\. Report can be exported as PDF or HTML.



\---



\# Example Investigation



User



> Show failed login attempts yesterday.



↓



AI generates Elasticsearch DSL.



↓



Elastic returns authentication events.



↓



AI responds



\- 143 failed logins

\- 12 affected hosts

\- Peak attack time: 02:13 AM

\- Top attacking country: Russia

\- Most targeted account: Administrator



↓



User



> Only VPN users.



↓



Context is retained.



↓



New query is generated automatically.



\---



\# Why This Project?



Current SIEM platforms are extremely powerful but often require specialized knowledge of Elasticsearch queries.



Vanguard lowers this barrier by enabling conversational investigations, automated reporting, and AI-assisted threat analysis, allowing security teams to focus on incident response rather than query syntax.



The project demonstrates how modern AI agents can augment existing security tools without replacing or modifying them, making enterprise-grade security operations more accessible, efficient, and scalable.



\---



\# Future Scope



\- Support additional SIEM platforms (Splunk, Microsoft Sentinel, QRadar)

\- Multi-agent investigation workflows

\- Retrieval-Augmented Generation (RAG) over security documentation

\- MITRE ATT\&CK technique mapping

\- IOC enrichment using threat intelligence feeds

\- Alert triage and prioritization

\- Playbook recommendations

\- Slack / Microsoft Teams integration

\- Voice-based SOC assistant

\- Real-time alert monitoring and proactive notifications

\- Role-based access control (RBAC)

\- Investigation history and collaborative case management

