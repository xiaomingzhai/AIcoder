# Product Requirements Document (PRD)
## Multi-Agent AI-Assisted Text & Image Coding Platform

**Version:** 1.0  
**Date:** 2024  
**Status:** In Development

---

## User Story

**As a** research team lead or individual researcher,  
**I want** a comprehensive, secure, and scalable platform that enables AI-assisted coding of text and image data with multi-agent orchestration, human validation workflows, and rigorous evaluation metrics,  
**So that** I can efficiently conduct high-quality qualitative research with inter-rater reliability tracking, gold standard validation, and reproducible coding workflows.

---

## Acceptance Criteria (AC)

### AC1: System Architecture & Infrastructure
- **AC1.1:** The system implements a microservices-like architecture with clear separation between Frontend (SPA), Backend API Gateway, Asynchronous Task Queue (Worker), Database (PostgreSQL), and Object Storage (S3/GCS).
- **AC1.2:** Frontend is built with React and Next.js for SSR/routing capabilities.
- **AC1.3:** Backend API is implemented using FastAPI (Python) with async support.
- **AC1.4:** Asynchronous processing uses Celery with Redis as message broker.
- **AC1.5:** Database uses PostgreSQL with JSONB support for flexible data structures.
- **AC1.6:** Object storage integration (AWS S3 or GCP Cloud Storage) is functional for file storage.

### AC2: Authentication & Security
- **AC2.1:** User authentication implements OAuth 2.0/JWT tokens.
- **AC2.2:** API keys are encrypted at rest using AES-256 encryption with a Key Encryption Key (KEK) stored in a secure secret manager.
- **AC2.3:** API keys are decrypted only just-in-time in worker memory during API calls and immediately discarded.
- **AC2.4:** API key validation is performed upon upload/update to confirm validity and provider.
- **AC2.5:** All external GenAI API calls use user-provided keys only (no platform-wide keys).

### AC3: Database Schema & Data Model
- **AC3.1:** All specified database tables are implemented with correct relationships:
  - `User`, `Project`, `ProjectCoder`, `CodingScheme`, `CodeDefinition`
  - `DataItem`, `AIAgent`, `CodingOutput`, `AssignedCode`
  - `EvaluationMetric`, `APIKey`
- **AC3.2:** Foreign key relationships are properly enforced.
- **AC3.3:** `CodingOutput` table tracks `source_type` ('human', 'ai', 'human_override') and `source_id` for audit trails.
- **AC3.4:** `AssignedCode` table stores confidence scores (0.0-1.0), rationales, spans_json (text), and regions_json (image).

### AC4: Project Management & Data Upload
- **AC4.1:** Users can create, read, update, and delete projects via API endpoints.
- **AC4.2:** Users can upload data files (CSV/XLSX/Images) with column mapping and preview functionality.
- **AC4.3:** Uploaded files are stored in object storage and metadata is persisted in `DataItem` table.
- **AC4.4:** Users can mark specific `DataItem`s as gold standards (`is_gold_standard=true`).
- **AC4.5:** Project owners can assign coders to projects with specific roles via `ProjectCoder` table.

### AC5: Coding Scheme Management
- **AC5.1:** Users can create and manage `CodingScheme` definitions with hierarchical structure (stored as `hierarchy_json`).
- **AC5.2:** Users can define individual `CodeDefinition` entries with name, modality (text/image), and description.
- **AC5.3:** Coding schemes can be edited and versioned (future extension consideration).

### AC6: AI Agent Configuration & Multi-Agent Pipeline
- **AC6.1:** Users can create and configure `AIAgent` entries with:
  - Name, role, modality (text/image)
  - Prompt template with dynamic variables (e.g., `{coding_scheme_json}`, `{data_item_content}`)
  - Output structure specification (JSON schema)
- **AC6.2:** Users can define agent pipelines (DAG or ordered list) stored in project metadata.
- **AC6.3:** Agent types supported: Primary Coder, Validation Agent, Confidence Evaluator, Refinement Agent.
- **AC6.4:** Agent pipeline execution respects dependencies (agents wait for prerequisite agents to complete).

### AC7: AI Coding Workflow
- **AC7.1:** API endpoint `/run/{pid}` triggers asynchronous AI coding pipeline via Celery queue.
- **AC7.2:** Worker task iterates over `DataItem`s and executes defined `AIAgent` pipeline sequentially/parallel as configured.
- **AC7.3:** Prompt construction dynamically fills template with:
  - Agent role and scope
  - Code definitions (name, description, examples)
  - Raw `DataItem` content (text or image URL)
  - Required JSON output structure
  - Confidence score instruction (0.0-1.0)
- **AC7.4:** External GenAI API calls are made using user's decrypted API key:
  - Text: LLM API (GPT-4, Claude)
  - Image: Multimodal/Vision API (GPT-4o, Gemini Pro Vision)
- **AC7.5:** AI output is validated against expected JSON structure and persisted in `CodingOutput` and `AssignedCode` tables.
- **AC7.6:** Each agent's output is linked to the specific `AIAgent` used via `source_id`.

### AC8: Human Coding Interface
- **AC8.1:** Text coding UI displays text items with code selection from `CodingScheme` panel.
- **AC8.2:** Text selection tool allows creation of span annotations stored as `[[start, end]]` indices in `spans_json`.
- **AC8.3:** Image coding UI provides integrated image viewer with annotation tools (bounding boxes/polygons).
- **AC8.4:** Drawing on image with selected code creates region annotations stored in `regions_json`.
- **AC8.5:** Hybrid validation mode displays AI-assigned codes (initially without rationale) for human confirmation/edit/override.
- **AC8.6:** Human overrides create new `CodingOutput` with `source_type='human_override'` while preserving original AI output.
- **AC8.7:** All human submissions are immutable records with `source_type='human'`, `source_id=user_id`, and `timestamp`.

### AC9: Evaluation & Metrics Computation
- **AC9.1:** Evaluation tasks run asynchronously via Celery queue to prevent API timeouts.
- **AC9.2:** Human-Human IRR calculation:
  - Pairwise Cohen's κ
  - Multi-coder Fleiss' κ and Krippendorff's α
  - Based on all `CodingOutput` where `source_type='human'`
- **AC9.3:** Human-AI Agreement calculation:
  - Cohen's κ and percent agreement
  - Compares human coder vs. final AI agent output
- **AC9.4:** Gold Standard Accuracy calculation:
  - Precision, Recall, F1-Score, Confusion Matrix
  - Compares all coders/agents vs. `DataItem` where `is_gold_standard=true`
- **AC9.5:** Confidence-weighted metrics:
  - Incorporates `confidence` score into evaluation
  - Correlation of confidence vs. accuracy
- **AC9.6:** All computed metrics are stored in `EvaluationMetric` table.

### AC10: Visualization & Reporting
- **AC10.1:** API endpoint `/evaluation/{pid}` retrieves pre-computed evaluation results.
- **AC10.2:** Frontend displays:
  - Agreement heatmaps (pairwise κ matrix)
  - Confusion matrices (per agent/coder vs. gold standard)
  - Confidence distribution histograms
- **AC10.3:** Export functionality generates research reports in PDF/XLSX format.
- **AC10.4:** API endpoint `/export/{pid}/data` triggers/retrieves data export files.

### AC11: Backend API Endpoints
- **AC11.1:** `/auth/login` - POST - Authenticate user, return JWT (public)
- **AC11.2:** `/keys` - POST - Upload/update user's GenAI API key (encrypted, auth required)
- **AC11.3:** `/projects` - POST, GET - CRUD for projects (auth required)
- **AC11.4:** `/data/upload` - POST - Handle file upload and start preprocessing task (project owner/admin)
- **AC11.5:** `/schemes/{pid}` - GET, POST - CRUD for Coding Schemes/Definitions (project owner/admin)
- **AC11.6:** `/agents/{pid}` - GET, POST, PUT - Configure AI agents and pipelines (project owner/admin)
- **AC11.7:** `/run/{pid}` - POST - Trigger asynchronous AI coding pipeline (project owner/admin)
- **AC11.8:** `/code/{item_id}` - POST - Submit human coding output (human coder)
- **AC11.9:** `/evaluation/{pid}` - GET - Retrieve computed IRR and accuracy metrics (auth required)
- **AC11.10:** `/export/{pid}/data` - GET - Trigger/retrieve data export file (project owner/admin)

### AC12: Chatbot Assistant
- **AC12.1:** Chatbot provides scheme refinement suggestions based on `CodingScheme` and sample data summaries.
- **AC12.2:** Chatbot assists with prompt debugging using agent role, current prompt, and disagreement examples.
- **AC12.3:** Chatbot explains discrepancies between human coders and AI agents with rationales.
- **AC12.4:** Chatbot suggests multi-agent pipeline configurations based on project requirements.
- **AC12.5:** Chatbot session has contextual awareness (Project ID, Agent/Scheme Definitions, Summaries) but never accesses raw full dataset content.

### AC13: Data Integrity & Audit
- **AC13.1:** All coding outputs are timestamped for audit trails.
- **AC13.2:** Original AI outputs are preserved even when human overrides occur.
- **AC13.3:** All inter-rater reliability calculations are based on independent, point-in-time submissions.

### AC14: Error Handling & Resilience
- **AC14.1:** Failed AI API calls are logged and retried with exponential backoff (configurable retry limit).
- **AC14.2:** Worker tasks handle partial failures gracefully (some items succeed, others fail).
- **AC14.3:** User receives notifications/status updates for long-running tasks.
- **AC14.4:** Invalid JSON outputs from AI are logged and marked as failed (user can review and retry).

### AC15: Performance & Scalability
- **AC15.1:** System handles concurrent users and multiple projects.
- **AC15.2:** Asynchronous task queue prevents API timeouts for long-running operations.
- **AC15.3:** Database queries are optimized with proper indexing on foreign keys and frequently queried fields.
- **AC15.4:** Object storage integration efficiently handles large file uploads and retrievals.

---

## Technical Constraints

- **Security:** All API keys must be encrypted at rest and decrypted only in-memory during use.
- **Scalability:** System must support multiple concurrent projects and users.
- **Data Privacy:** Chatbot never accesses raw full dataset content, only summaries and metadata.
- **Reproducibility:** All coding outputs and configurations must be immutable and timestamped for research reproducibility.

---

## Out of Scope (Future Extensions)

- Active Learning Engine for fine-tuning private models
- Version Control for Schemes (Git-like versioning)
- Federated Identity Management (SAML/OpenID Connect)
- Budget & Usage Tracking for API key usage

---

## Success Metrics

- System successfully processes text and image coding tasks with multi-agent pipelines
- Human coders can validate and override AI outputs with full audit trail
- Evaluation metrics (IRR, accuracy) are computed correctly and displayed
- API key security is maintained (encrypted at rest, decrypted only in-memory)
- System handles large datasets (1000+ items) without performance degradation

