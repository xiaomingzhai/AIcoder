# Technical Contracts (CONTRACTS.md)
## Multi-Agent AI-Assisted Text & Image Coding Platform

**Version:** 1.0  
**Date:** 2024  
**Architect Agent Output**

---

## 1. API Contract Definitions

### Authentication Endpoints

#### POST `/auth/login`
**Description:** Authenticate user and return JWT token.

**Request Body:**
```json
{
  "email": "string",
  "password": "string"
}
```

**Response (200 OK):**
```json
{
  "access_token": "string",
  "token_type": "bearer",
  "expires_in": 3600,
  "user": {
    "user_id": "uuid",
    "email": "string",
    "name": "string"
  }
}
```

**Response (401 Unauthorized):**
```json
{
  "detail": "Invalid email or password"
}
```

**Security:** Public endpoint, no authentication required.

---

#### POST `/auth/register`
**Description:** Register a new user account.

**Request Body:**
```json
{
  "email": "string",
  "password": "string",
  "name": "string"
}
```

**Response (201 Created):**
```json
{
  "user_id": "uuid",
  "email": "string",
  "name": "string",
  "message": "User created successfully"
}
```

**Response (400 Bad Request):**
```json
{
  "detail": "Email already registered"
}
```

**Security:** Public endpoint.

---

### API Key Management

#### POST `/keys`
**Description:** Upload or update user's GenAI API key (encrypted).

**Headers:**
- `Authorization: Bearer <JWT_TOKEN>`

**Request Body:**
```json
{
  "provider": "openai" | "anthropic" | "google",
  "api_key": "string",
  "test_connection": true
}
```

**Response (200 OK):**
```json
{
  "key_id": "uuid",
  "provider": "string",
  "status": "valid",
  "message": "API key stored and validated successfully"
}
```

**Response (400 Bad Request):**
```json
{
  "detail": "Invalid API key or provider"
}
```

**Security:** 
- Requires JWT authentication
- API key is encrypted using AES-256 before storage
- Test connection validates key with provider before saving

---

#### GET `/keys`
**Description:** Retrieve user's API keys (metadata only, no decrypted keys).

**Headers:**
- `Authorization: Bearer <JWT_TOKEN>`

**Response (200 OK):**
```json
{
  "keys": [
    {
      "key_id": "uuid",
      "provider": "string",
      "created_at": "2024-01-01T00:00:00Z",
      "last_validated": "2024-01-01T00:00:00Z",
      "status": "valid"
    }
  ]
}
```

**Security:** Requires JWT authentication.

---

### Project Management

#### POST `/projects`
**Description:** Create a new project.

**Headers:**
- `Authorization: Bearer <JWT_TOKEN>`

**Request Body:**
```json
{
  "name": "string",
  "description": "string",
  "status": "draft" | "active" | "archived"
}
```

**Response (201 Created):**
```json
{
  "project_id": "uuid",
  "owner_id": "uuid",
  "name": "string",
  "description": "string",
  "status": "string",
  "created_at": "2024-01-01T00:00:00Z"
}
```

**Security:** Requires JWT authentication. User becomes project owner.

---

#### GET `/projects`
**Description:** List all projects accessible to the user.

**Headers:**
- `Authorization: Bearer <JWT_TOKEN>`

**Query Parameters:**
- `status` (optional): Filter by status
- `role` (optional): Filter by user role (owner/coder)

**Response (200 OK):**
```json
{
  "projects": [
    {
      "project_id": "uuid",
      "name": "string",
      "description": "string",
      "status": "string",
      "owner_id": "uuid",
      "owner_name": "string",
      "item_count": 0,
      "coder_count": 0,
      "created_at": "2024-01-01T00:00:00Z"
    }
  ],
  "total": 10
}
```

**Security:** Requires JWT authentication. Returns only projects where user is owner or assigned coder.

---

#### GET `/projects/{project_id}`
**Description:** Get project details.

**Headers:**
- `Authorization: Bearer <JWT_TOKEN>`

**Response (200 OK):**
```json
{
  "project_id": "uuid",
  "name": "string",
  "description": "string",
  "status": "string",
  "owner_id": "uuid",
  "metadata": {
    "agent_pipeline": [],
    "settings": {}
  },
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

**Security:** Requires JWT authentication and project access.

---

#### PUT `/projects/{project_id}`
**Description:** Update project details.

**Headers:**
- `Authorization: Bearer <JWT_TOKEN>`

**Request Body:**
```json
{
  "name": "string",
  "description": "string",
  "status": "string",
  "metadata": {}
}
```

**Response (200 OK):**
```json
{
  "project_id": "uuid",
  "name": "string",
  "description": "string",
  "status": "string",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

**Security:** Requires JWT authentication and project owner/admin role.

---

#### DELETE `/projects/{project_id}`
**Description:** Delete a project (soft delete recommended).

**Headers:**
- `Authorization: Bearer <JWT_TOKEN>`

**Response (204 No Content)**

**Security:** Requires JWT authentication and project owner role.

---

### Data Upload & Management

#### POST `/data/upload`
**Description:** Handle file upload and start preprocessing task.

**Headers:**
- `Authorization: Bearer <JWT_TOKEN>`
- `Content-Type: multipart/form-data`

**Request Body (Form Data):**
- `file`: File (CSV/XLSX/Images)
- `project_id`: string (UUID)
- `column_mapping`: JSON string
  ```json
  {
    "text_column": "response_text",
    "image_column": "image_url",
    "id_column": "item_id",
    "metadata_columns": ["timestamp", "source"]
  }
  ```
- `options`: JSON string
  ```json
  {
    "skip_duplicates": true,
    "batch_size": 100
  }
  ```

**Response (202 Accepted):**
```json
{
  "task_id": "uuid",
  "status": "processing",
  "message": "Upload accepted, processing started",
  "estimated_items": 0
}
```

**Security:** Requires JWT authentication and project owner/admin role.

---

#### GET `/data/upload/{task_id}/status`
**Description:** Check upload/preprocessing task status.

**Headers:**
- `Authorization: Bearer <JWT_TOKEN>`

**Response (200 OK):**
```json
{
  "task_id": "uuid",
  "status": "processing" | "completed" | "failed",
  "progress": {
    "total": 1000,
    "processed": 750,
    "failed": 5,
    "percentage": 75.0
  },
  "result": {
    "items_created": 750,
    "errors": []
  }
}
```

**Security:** Requires JWT authentication and project access.

---

#### GET `/projects/{project_id}/data`
**Description:** List data items in a project.

**Headers:**
- `Authorization: Bearer <JWT_TOKEN>`

**Query Parameters:**
- `modality` (optional): Filter by "text" or "image"
- `is_gold_standard` (optional): Filter by boolean
- `page` (optional): Page number (default: 1)
- `page_size` (optional): Items per page (default: 50)

**Response (200 OK):**
```json
{
  "items": [
    {
      "item_id": "uuid",
      "project_id": "uuid",
      "modality": "text" | "image",
      "content_text": "string" | null,
      "storage_url": "string" | null,
      "is_gold_standard": false,
      "metadata": {},
      "created_at": "2024-01-01T00:00:00Z"
    }
  ],
  "pagination": {
    "page": 1,
    "page_size": 50,
    "total": 1000,
    "total_pages": 20
  }
}
```

**Security:** Requires JWT authentication and project access.

---

### Coding Scheme Management

#### GET `/schemes/{project_id}`
**Description:** Get coding scheme for a project.

**Headers:**
- `Authorization: Bearer <JWT_TOKEN>`

**Response (200 OK):**
```json
{
  "scheme_id": "uuid",
  "project_id": "uuid",
  "name": "string",
  "hierarchy_json": {
    "codes": [
      {
        "code_id": "uuid",
        "name": "string",
        "modality": "text" | "image" | "both",
        "description": "string",
        "children": []
      }
    ]
  },
  "code_definitions": [
    {
      "code_id": "uuid",
      "scheme_id": "uuid",
      "name": "string",
      "modality": "string",
      "description": "string",
      "examples": []
    }
  ],
  "created_at": "2024-01-01T00:00:00Z"
}
```

**Security:** Requires JWT authentication and project access.

---

#### POST `/schemes/{project_id}`
**Description:** Create or update coding scheme.

**Headers:**
- `Authorization: Bearer <JWT_TOKEN>`

**Request Body:**
```json
{
  "name": "string",
  "hierarchy_json": {
    "codes": []
  },
  "code_definitions": [
    {
      "name": "string",
      "modality": "text" | "image" | "both",
      "description": "string",
      "examples": []
    }
  ]
}
```

**Response (200 OK):**
```json
{
  "scheme_id": "uuid",
  "project_id": "uuid",
  "name": "string",
  "message": "Coding scheme saved successfully"
}
```

**Security:** Requires JWT authentication and project owner/admin role.

---

### AI Agent Configuration

#### GET `/agents/{project_id}`
**Description:** List all AI agents for a project.

**Headers:**
- `Authorization: Bearer <JWT_TOKEN>`

**Response (200 OK):**
```json
{
  "agents": [
    {
      "agent_id": "uuid",
      "project_id": "uuid",
      "name": "string",
      "role": "primary_coder" | "validation" | "confidence_evaluator" | "refinement",
      "modality": "text" | "image" | "both",
      "prompt_template": "string",
      "output_structure": {},
      "created_at": "2024-01-01T00:00:00Z"
    }
  ]
}
```

**Security:** Requires JWT authentication and project access.

---

#### POST `/agents/{project_id}`
**Description:** Create a new AI agent.

**Headers:**
- `Authorization: Bearer <JWT_TOKEN>`

**Request Body:**
```json
{
  "name": "string",
  "role": "primary_coder" | "validation" | "confidence_evaluator" | "refinement",
  "modality": "text" | "image" | "both",
  "prompt_template": "string",
  "output_structure": {
    "type": "object",
    "properties": {
      "codes": {
        "type": "array",
        "items": {
          "type": "object",
          "properties": {
            "code": {"type": "string"},
            "confidence": {"type": "number", "minimum": 0, "maximum": 1},
            "spans": {"type": "array"},
            "regions": {"type": "array"},
            "note": {"type": "string"}
          }
        }
      }
    }
  }
}
```

**Response (201 Created):**
```json
{
  "agent_id": "uuid",
  "name": "string",
  "message": "Agent created successfully"
}
```

**Security:** Requires JWT authentication and project owner/admin role.

---

#### PUT `/agents/{project_id}/{agent_id}`
**Description:** Update an AI agent.

**Headers:**
- `Authorization: Bearer <JWT_TOKEN>`

**Request Body:** Same as POST `/agents/{project_id}`

**Response (200 OK):**
```json
{
  "agent_id": "uuid",
  "name": "string",
  "message": "Agent updated successfully"
}
```

**Security:** Requires JWT authentication and project owner/admin role.

---

#### POST `/agents/{project_id}/pipeline`
**Description:** Update agent pipeline configuration (DAG or ordered list).

**Headers:**
- `Authorization: Bearer <JWT_TOKEN>`

**Request Body:**
```json
{
  "pipeline": {
    "type": "sequential" | "dag",
    "agents": [
      {
        "agent_id": "uuid",
        "order": 1,
        "dependencies": []
      },
      {
        "agent_id": "uuid",
        "order": 2,
        "dependencies": ["uuid"] // agent_id of prerequisite
      }
    ],
    "parallel_groups": [
      {
        "group_id": "group1",
        "agent_ids": ["uuid", "uuid"]
      }
    ]
  }
}
```

**Response (200 OK):**
```json
{
  "message": "Pipeline configuration saved",
  "pipeline": {}
}
```

**Security:** Requires JWT authentication and project owner/admin role.

---

### AI Coding Execution

#### POST `/run/{project_id}`
**Description:** Trigger asynchronous AI coding pipeline.

**Headers:**
- `Authorization: Bearer <JWT_TOKEN>`

**Request Body:**
```json
{
  "item_ids": ["uuid"] | null, // null = all items
  "agent_ids": ["uuid"] | null, // null = use pipeline
  "options": {
    "batch_size": 10,
    "max_retries": 3,
    "continue_on_error": true
  }
}
```

**Response (202 Accepted):**
```json
{
  "task_id": "uuid",
  "status": "queued",
  "message": "AI coding task queued",
  "estimated_items": 100
}
```

**Security:** Requires JWT authentication and project owner/admin role.

---

#### GET `/run/{project_id}/{task_id}/status`
**Description:** Check AI coding task status.

**Headers:**
- `Authorization: Bearer <JWT_TOKEN>`

**Response (200 OK):**
```json
{
  "task_id": "uuid",
  "status": "queued" | "processing" | "completed" | "failed",
  "progress": {
    "total": 1000,
    "processed": 750,
    "failed": 5,
    "percentage": 75.0
  },
  "results": {
    "outputs_created": 750,
    "errors": []
  }
}
```

**Security:** Requires JWT authentication and project access.

---

### Human Coding

#### POST `/code/{item_id}`
**Description:** Submit human coding output.

**Headers:**
- `Authorization: Bearer <JWT_TOKEN>`

**Request Body:**
```json
{
  "assigned_codes": [
    {
      "code_id": "uuid",
      "confidence": 0.85,
      "rationale": "string",
      "spans_json": [[15, 30], [85, 110]], // for text
      "regions_json": [ // for images
        {
          "type": "rectangle",
          "coordinates": [[x1, y1], [x2, y2]]
        }
      ]
    }
  ],
  "source_type": "human" | "human_override",
  "ai_output_id": "uuid" | null // if human_override, reference original AI output
}
```

**Response (201 Created):**
```json
{
  "output_id": "uuid",
  "item_id": "uuid",
  "source_type": "string",
  "assigned_codes_count": 2,
  "message": "Coding submitted successfully"
}
```

**Security:** Requires JWT authentication and user must be assigned as coder for the project.

---

#### GET `/code/{item_id}/outputs`
**Description:** Get all coding outputs for an item (human and AI).

**Headers:**
- `Authorization: Bearer <JWT_TOKEN>`

**Response (200 OK):**
```json
{
  "item_id": "uuid",
  "outputs": [
    {
      "output_id": "uuid",
      "source_type": "ai" | "human" | "human_override",
      "source_id": "uuid",
      "source_name": "string",
      "timestamp": "2024-01-01T00:00:00Z",
      "assigned_codes": [
        {
          "assigned_code_id": "uuid",
          "code_id": "uuid",
          "code_name": "string",
          "confidence": 0.85,
          "rationale": "string",
          "spans_json": [],
          "regions_json": []
        }
      ]
    }
  ]
}
```

**Security:** Requires JWT authentication and project access.

---

### Evaluation & Metrics

#### GET `/evaluation/{project_id}`
**Description:** Retrieve computed IRR and accuracy metrics.

**Headers:**
- `Authorization: Bearer <JWT_TOKEN>`

**Query Parameters:**
- `metric_type` (optional): Filter by "irr", "accuracy", "confidence"
- `comparison_group` (optional): Filter by specific group

**Response (200 OK):**
```json
{
  "project_id": "uuid",
  "metrics": [
    {
      "metric_id": "uuid",
      "metric_name": "cohens_kappa",
      "metric_type": "irr",
      "value": 0.85,
      "comparison_group": "human_vs_human",
      "details": {
        "coder_a": "uuid",
        "coder_b": "uuid",
        "agreement_matrix": {}
      },
      "timestamp": "2024-01-01T00:00:00Z"
    },
    {
      "metric_id": "uuid",
      "metric_name": "f1_score",
      "metric_type": "accuracy",
      "value": 0.92,
      "comparison_group": "ai_vs_gold_standard",
      "details": {
        "agent_id": "uuid",
        "precision": 0.90,
        "recall": 0.94,
        "confusion_matrix": {}
      },
      "timestamp": "2024-01-01T00:00:00Z"
    }
  ],
  "summary": {
    "total_coders": 3,
    "total_agents": 2,
    "total_items": 1000,
    "computed_at": "2024-01-01T00:00:00Z"
  }
}
```

**Security:** Requires JWT authentication and project access.

---

#### POST `/evaluation/{project_id}/compute`
**Description:** Trigger computation of evaluation metrics (async task).

**Headers:**
- `Authorization: Bearer <JWT_TOKEN>`

**Request Body:**
```json
{
  "metric_types": ["irr", "accuracy", "confidence"],
  "options": {
    "include_gold_standard": true,
    "include_ai_outputs": true,
    "include_human_outputs": true
  }
}
```

**Response (202 Accepted):**
```json
{
  "task_id": "uuid",
  "status": "queued",
  "message": "Evaluation computation queued"
}
```

**Security:** Requires JWT authentication and project owner/admin role.

---

### Export

#### GET `/export/{project_id}/data`
**Description:** Trigger or retrieve data export file.

**Headers:**
- `Authorization: Bearer <JWT_TOKEN>`

**Query Parameters:**
- `format`: "csv" | "xlsx" | "json"
- `include_codes`: boolean (default: true)
- `include_metrics`: boolean (default: false)

**Response (200 OK):**
```json
{
  "export_id": "uuid",
  "status": "ready" | "processing",
  "download_url": "string" | null,
  "expires_at": "2024-01-01T00:00:00Z"
}
```

**Security:** Requires JWT authentication and project owner/admin role.

---

#### GET `/export/{project_id}/report`
**Description:** Generate and download research report (PDF/XLSX).

**Headers:**
- `Authorization: Bearer <JWT_TOKEN>`

**Query Parameters:**
- `format`: "pdf" | "xlsx"
- `include_charts`: boolean (default: true)

**Response (200 OK):**
- File download (Content-Type: application/pdf or application/vnd.openxmlformats-officedocument.spreadsheetml.sheet)

**Security:** Requires JWT authentication and project owner/admin role.

---

### Chatbot Assistant

#### POST `/chatbot/{project_id}/chat`
**Description:** Send message to chatbot assistant.

**Headers:**
- `Authorization: Bearer <JWT_TOKEN>`

**Request Body:**
```json
{
  "message": "string",
  "context": {
    "page": "scheme_editor" | "agent_config" | "evaluation",
    "item_id": "uuid" | null,
    "agent_id": "uuid" | null
  }
}
```

**Response (200 OK):**
```json
{
  "response": "string",
  "suggestions": [
    {
      "type": "refine_scheme" | "debug_prompt" | "explain_discrepancy",
      "action": "string",
      "data": {}
    }
  ]
}
```

**Security:** Requires JWT authentication and project access. Chatbot has access to project metadata but not raw data.

---

## 2. Database Schema (PostgreSQL)

### Users Table

```sql
CREATE TABLE users (
    user_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    name VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_users_email ON users(email);
```

### Projects Table

```sql
CREATE TABLE projects (
    project_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    owner_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    status VARCHAR(50) DEFAULT 'draft', -- 'draft', 'active', 'archived'
    metadata JSONB DEFAULT '{}', -- Stores agent_pipeline, settings, etc.
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_projects_owner ON projects(owner_id);
CREATE INDEX idx_projects_status ON projects(status);
```

### Project Coders Table (M:M relationship)

```sql
CREATE TABLE project_coders (
    project_coder_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    role VARCHAR(50) DEFAULT 'coder', -- 'coder', 'admin'
    assigned_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(project_id, user_id)
);

CREATE INDEX idx_project_coders_project ON project_coders(project_id);
CREATE INDEX idx_project_coders_user ON project_coders(user_id);
```

### Coding Schemes Table

```sql
CREATE TABLE coding_schemes (
    scheme_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    hierarchy_json JSONB NOT NULL DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_coding_schemes_project ON coding_schemes(project_id);
```

### Code Definitions Table

```sql
CREATE TABLE code_definitions (
    code_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    scheme_id UUID NOT NULL REFERENCES coding_schemes(scheme_id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    modality VARCHAR(50) NOT NULL, -- 'text', 'image', 'both'
    description TEXT,
    examples JSONB DEFAULT '[]',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(scheme_id, name)
);

CREATE INDEX idx_code_definitions_scheme ON code_definitions(scheme_id);
CREATE INDEX idx_code_definitions_modality ON code_definitions(modality);
```

### Data Items Table

```sql
CREATE TABLE data_items (
    item_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
    modality VARCHAR(50) NOT NULL, -- 'text', 'image'
    content_text TEXT, -- For text items
    storage_url VARCHAR(500), -- For images or large text files in object storage
    is_gold_standard BOOLEAN DEFAULT FALSE,
    metadata JSONB DEFAULT '{}', -- Additional metadata from upload
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_data_items_project ON data_items(project_id);
CREATE INDEX idx_data_items_modality ON data_items(modality);
CREATE INDEX idx_data_items_gold_standard ON data_items(is_gold_standard);
CREATE INDEX idx_data_items_created ON data_items(created_at);
```

### AI Agents Table

```sql
CREATE TABLE ai_agents (
    agent_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL, -- 'primary_coder', 'validation', 'confidence_evaluator', 'refinement'
    modality VARCHAR(50) NOT NULL, -- 'text', 'image', 'both'
    prompt_template TEXT NOT NULL,
    output_structure JSONB NOT NULL DEFAULT '{}', -- JSON schema
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_ai_agents_project ON ai_agents(project_id);
CREATE INDEX idx_ai_agents_role ON ai_agents(role);
```

### Coding Outputs Table

```sql
CREATE TABLE coding_outputs (
    output_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    item_id UUID NOT NULL REFERENCES data_items(item_id) ON DELETE CASCADE,
    source_type VARCHAR(50) NOT NULL, -- 'human', 'ai', 'human_override'
    source_id UUID NOT NULL, -- user_id or agent_id
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB DEFAULT '{}'
);

CREATE INDEX idx_coding_outputs_item ON coding_outputs(item_id);
CREATE INDEX idx_coding_outputs_source ON coding_outputs(source_type, source_id);
CREATE INDEX idx_coding_outputs_timestamp ON coding_outputs(timestamp);
```

### Assigned Codes Table

```sql
CREATE TABLE assigned_codes (
    assigned_code_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    output_id UUID NOT NULL REFERENCES coding_outputs(output_id) ON DELETE CASCADE,
    code_id UUID NOT NULL REFERENCES code_definitions(code_id) ON DELETE CASCADE,
    confidence DECIMAL(3, 2) CHECK (confidence >= 0.0 AND confidence <= 1.0),
    rationale TEXT,
    spans_json JSONB DEFAULT '[]', -- [[start, end], ...] for text
    regions_json JSONB DEFAULT '[]', -- [{type, coordinates}, ...] for images
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_assigned_codes_output ON assigned_codes(output_id);
CREATE INDEX idx_assigned_codes_code ON assigned_codes(code_id);
CREATE INDEX idx_assigned_codes_confidence ON assigned_codes(confidence);
```

### Evaluation Metrics Table

```sql
CREATE TABLE evaluation_metrics (
    metric_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
    metric_name VARCHAR(100) NOT NULL, -- 'cohens_kappa', 'f1_score', 'precision', etc.
    metric_type VARCHAR(50) NOT NULL, -- 'irr', 'accuracy', 'confidence'
    value DECIMAL(10, 4),
    comparison_group VARCHAR(255), -- 'human_vs_human', 'ai_vs_gold_standard', etc.
    details JSONB DEFAULT '{}', -- Stores matrices, additional data
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_evaluation_metrics_project ON evaluation_metrics(project_id);
CREATE INDEX idx_evaluation_metrics_type ON evaluation_metrics(metric_type);
CREATE INDEX idx_evaluation_metrics_timestamp ON evaluation_metrics(timestamp);
```

### API Keys Table

```sql
CREATE TABLE api_keys (
    key_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    provider VARCHAR(50) NOT NULL, -- 'openai', 'anthropic', 'google'
    encrypted_key TEXT NOT NULL, -- AES-256 encrypted
    last_validated TIMESTAMP WITH TIME ZONE,
    status VARCHAR(50) DEFAULT 'active', -- 'active', 'invalid', 'expired'
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_api_keys_user ON api_keys(user_id);
CREATE INDEX idx_api_keys_provider ON api_keys(provider);
CREATE INDEX idx_api_keys_status ON api_keys(status);
```

### Task Queue Table (for tracking async tasks)

```sql
CREATE TABLE task_queue (
    task_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID REFERENCES projects(project_id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    task_type VARCHAR(50) NOT NULL, -- 'data_upload', 'ai_coding', 'evaluation'
    status VARCHAR(50) DEFAULT 'queued', -- 'queued', 'processing', 'completed', 'failed'
    progress JSONB DEFAULT '{}',
    result JSONB DEFAULT '{}',
    error_message TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP WITH TIME ZONE
);

CREATE INDEX idx_task_queue_project ON task_queue(project_id);
CREATE INDEX idx_task_queue_user ON task_queue(user_id);
CREATE INDEX idx_task_queue_status ON task_queue(status);
CREATE INDEX idx_task_queue_type ON task_queue(task_type);
```

---

## 3. Technical Implementation Plan

### Task 1: Core Infrastructure Setup
**Priority:** High  
**Description:** Set up the foundational infrastructure components.
- Initialize FastAPI application with async support
- Configure PostgreSQL database connection (SQLAlchemy async)
- Set up Celery with Redis broker
- Configure object storage client (S3/GCS)
- Set up JWT authentication middleware
- Implement encryption service for API keys (AES-256 with KEK from secret manager)

**Dependencies:** None  
**Estimated Complexity:** High

---

### Task 2: Database Models & Migrations
**Priority:** High  
**Description:** Create SQLAlchemy ORM models and database migrations.
- Define all table models (User, Project, CodingScheme, DataItem, AIAgent, CodingOutput, AssignedCode, etc.)
- Create Alembic migration scripts
- Set up database indexes and constraints
- Implement soft delete patterns where needed

**Dependencies:** Task 1  
**Estimated Complexity:** Medium

---

### Task 3: Authentication & Authorization
**Priority:** High  
**Description:** Implement security and access control.
- JWT token generation and validation
- Password hashing (bcrypt)
- Role-based access control (RBAC) decorators
- Project ownership and coder assignment validation
- API key encryption/decryption service
- API key validation with external providers

**Dependencies:** Task 2  
**Estimated Complexity:** Medium

---

### Task 4: Core API Endpoints (CRUD Operations)
**Priority:** High  
**Description:** Implement basic CRUD endpoints for projects, schemes, agents, and data.
- Project management endpoints (POST, GET, PUT, DELETE `/projects`)
- Coding scheme endpoints (GET, POST `/schemes/{project_id}`)
- AI agent endpoints (GET, POST, PUT `/agents/{project_id}`)
- Data item endpoints (GET `/projects/{project_id}/data`)
- File upload endpoint with preprocessing task queue (POST `/data/upload`)

**Dependencies:** Task 3  
**Estimated Complexity:** High

---

### Task 5: AI Coding Workflow & Celery Tasks
**Priority:** High  
**Description:** Implement the core AI coding pipeline with async task processing.
- Celery task for AI coding execution (`run_ai_agent_task`)
- Prompt construction service (template filling with dynamic variables)
- GenAI API client abstraction (OpenAI, Anthropic, Google)
- JSON output validation and parsing
- Multi-agent pipeline orchestration (sequential/parallel execution)
- Error handling and retry logic with exponential backoff
- Task status tracking and progress updates

**Dependencies:** Task 4  
**Estimated Complexity:** Very High

---

### Task 6: Human Coding & Validation Endpoints
**Priority:** Medium  
**Description:** Implement human coding submission and hybrid validation.
- Human coding submission endpoint (POST `/code/{item_id}`)
- Coding output retrieval (GET `/code/{item_id}/outputs`)
- Hybrid validation mode support (human_override source_type)
- Span and region annotation validation

**Dependencies:** Task 4  
**Estimated Complexity:** Medium

---

### Task 7: Evaluation Metrics Computation
**Priority:** Medium  
**Description:** Implement evaluation metric calculations.
- Celery task for async metric computation
- IRR calculations (Cohen's κ, Fleiss' κ, Krippendorff's α)
- Accuracy metrics (Precision, Recall, F1-Score)
- Confusion matrix generation
- Confidence-weighted metrics
- Gold standard comparison logic
- Metric storage in EvaluationMetric table

**Dependencies:** Task 5, Task 6  
**Estimated Complexity:** High

---

### Task 8: Export & Reporting
**Priority:** Low  
**Description:** Implement data export and report generation.
- Data export endpoint (GET `/export/{project_id}/data`)
- Report generation (PDF/XLSX) with charts
- Export task queue for large datasets
- File storage in object storage with signed URLs

**Dependencies:** Task 7  
**Estimated Complexity:** Medium

---

### Task 9: Chatbot Assistant Integration
**Priority:** Low  
**Description:** Implement contextual chatbot assistant.
- Chatbot endpoint (POST `/chatbot/{project_id}/chat`)
- Context gathering service (project metadata, scheme definitions, summaries)
- LLM integration for chatbot responses
- Suggestion generation based on context

**Dependencies:** Task 4  
**Estimated Complexity:** Medium

---

## 4. Security Considerations

### Authentication & Authorization
- **JWT Tokens:** Short-lived access tokens (1 hour) with refresh token support
- **Password Security:** Bcrypt hashing with salt rounds >= 12
- **Role-Based Access:** Project owner/admin vs. human coder permissions
- **API Key Security:**
  - Encryption at rest using AES-256
  - KEK stored in AWS KMS / GCP Secrets Manager / HashiCorp Vault
  - Decryption only in worker memory, immediate discard
  - No logging of decrypted keys

### Data Protection
- **Input Validation:** Pydantic models for all request/response validation
- **SQL Injection Prevention:** Parameterized queries via SQLAlchemy
- **XSS Prevention:** Sanitize user inputs, especially in prompt templates
- **CORS Configuration:** Restrict to frontend domain only

### Error Handling
- **Information Disclosure:** Generic error messages to users, detailed logs server-side only
- **Rate Limiting:** Implement rate limiting on API endpoints (especially `/auth/login`)
- **Audit Logging:** Log all authentication attempts, API key usage, and sensitive operations

---

## 5. Performance Considerations

### Database Optimization
- **Indexing:** All foreign keys and frequently queried fields indexed
- **Query Optimization:** Use `select_related` / `joinedload` to prevent N+1 queries
- **Pagination:** All list endpoints support pagination
- **Connection Pooling:** Configure SQLAlchemy connection pool

### Async Processing
- **Celery Workers:** Scale workers based on queue depth
- **Task Prioritization:** Use Celery priority queues for urgent tasks
- **Result Backend:** Redis for task results (with TTL)

### Caching Strategy
- **Project Metadata:** Cache project details, schemes, agents (Redis, TTL: 5 minutes)
- **Evaluation Metrics:** Cache computed metrics (TTL: 1 hour, invalidate on new coding)

---

**End of Technical Contracts**

