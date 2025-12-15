# Design Specification (DESIGN_SPEC.md)
## Multi-Agent AI-Assisted Text & Image Coding Platform

**Version:** 1.0  
**Date:** 2024  
**Designer Agent Output**

---

## 1. Design System Foundation

**Design System:** Modern, research-grade interface using Tailwind CSS with a clean, professional aesthetic.

**Color Palette:**
- Primary: `blue-600` (trust, professionalism)
- Secondary: `indigo-500` (innovation, AI)
- Success: `green-600` (validation, accuracy)
- Warning: `yellow-500` (attention, review needed)
- Error: `red-600` (conflicts, failures)
- Neutral: `gray-50` to `gray-900` (text, backgrounds)
- Code Highlight: `purple-100` (selected codes, annotations)

**Typography:**
- Headings: `font-sans font-bold` (Inter or system sans-serif)
- Body: `font-sans font-normal` (readable, 16px base)
- Code/Mono: `font-mono` (for technical content)

**Spacing & Layout:**
- Container: `max-w-7xl mx-auto px-4 sm:px-6 lg:px-8`
- Card: `bg-white rounded-lg shadow-md p-6`
- Section Gap: `space-y-6` (24px vertical spacing)

---

## 2. User Journey Flows

### Flow 1: Project Setup & Data Upload

**Steps:**
1. **Dashboard Landing** → User sees project list or "Create New Project" button
2. **Create Project** → Modal/form: Project name, description, status (draft/active)
3. **Data Upload Page** → File upload area (drag-and-drop), file type selector (CSV/XLSX/Images)
4. **Column Mapping** → Table preview with dropdown selectors for: Text Column, Image Column, ID Column, Metadata Columns
5. **Preview & Confirm** → Preview first 5 rows, confirm import
6. **Import Processing** → Progress bar, success notification with item count

**Key Interactions:**
- Drag-and-drop file upload with visual feedback
- Real-time preview during column mapping
- Batch upload support (multiple files)

### Flow 2: Coding Scheme Management

**Steps:**
1. **Scheme Editor Page** → Tree view of codes (hierarchical), "Add Code" button
2. **Add/Edit Code Modal** → Form: Code name, modality (text/image/both), description, parent code (for hierarchy)
3. **JSON Import/Export** → Button to upload JSON scheme or download current scheme
4. **Validation** → Real-time validation for mutual exclusivity warnings

**Key Interactions:**
- Drag-and-drop to reorder codes in hierarchy
- Expand/collapse tree nodes
- Inline editing for quick updates

### Flow 3: AI Agent Configuration

**Steps:**
1. **Agent List Page** → Table of existing agents, "Create Agent" button
2. **Agent Creation Form** → Fields: Name, Role (dropdown: Primary Coder/Validation/Confidence Evaluator/Refinement), Modality (text/image/both)
3. **Prompt Builder** → Rich text editor with:
   - Template variable buttons: `{coding_scheme_json}`, `{data_item_content}`, `{agent_role}`, `{code_definitions}`
   - Syntax highlighting for JSON structure
   - Preview panel showing filled template with sample data
4. **Pipeline Designer** → Drag-and-drop canvas:
   - Agent cards (draggable)
   - Connection lines (sequential dependencies)
   - Parallel execution groups (visual grouping)
   - Save pipeline configuration

**Key Interactions:**
- Auto-complete for template variables
- Real-time prompt preview
- Visual pipeline builder with snap-to-grid

### Flow 4: Human Coding Interface (Text)

**Steps:**
1. **Work Queue** → List of assigned items with status (pending/in-progress/completed), filter/search
2. **Text Coding View** → Split screen:
   - **Left Panel (60%):** Text content with highlightable spans
   - **Right Panel (40%):** Code selection panel (hierarchical tree), selected codes list, confidence slider (0.0-1.0), rationale textarea
3. **Annotation Creation** → User selects text → highlights → selects code from panel → creates span annotation
4. **Submission** → "Submit Coding" button → confirmation modal → saves and moves to next item

**Key Interactions:**
- Text selection creates temporary highlight (blue)
- Code selection applies highlight color (purple-100)
- Hover over annotation shows tooltip with code name and confidence
- Keyboard shortcuts: `Ctrl+S` to save, `N` for next item

### Flow 5: Human Coding Interface (Image)

**Steps:**
1. **Image Coding View** → Similar split screen:
   - **Left Panel (60%):** Image viewer with zoom/pan controls, annotation canvas overlay
   - **Right Panel (40%):** Same code selection panel as text
2. **Annotation Tools** → Toolbar: Rectangle tool, Polygon tool, Freehand tool, Erase tool
3. **Region Creation** → User selects tool → draws on image → selects code → creates region annotation
4. **Region Management** → Click region to edit/delete, shows code label on hover

**Key Interactions:**
- Drawing tools with visual feedback (preview before commit)
- Region selection highlights boundary
- Zoom/pan preserves annotation positions
- Export annotation as JSON (for debugging)

### Flow 6: Hybrid Validation Mode

**Steps:**
1. **Validation View** → Similar to coding view but with additional panel:
   - **AI Output Panel (Top):** Shows AI-assigned codes (collapsed by default, expandable)
   - **Human Override Panel (Bottom):** Human coding interface
2. **AI Code Display** → Shows codes without rationale initially, "Show Rationale" button per code
3. **Override Actions** → Buttons: "Confirm", "Edit", "Override" for each AI code
4. **Submission** → Creates `CodingOutput` with `source_type='human_override'`

**Key Interactions:**
- Side-by-side comparison of AI vs. Human codes
- Visual indicators for agreements (green check) and conflicts (red X)
- One-click "Accept All" for high-confidence AI outputs

### Flow 7: Evaluation & Reporting

**Steps:**
1. **Evaluation Dashboard** → Tabs: "IRR Metrics", "Accuracy Metrics", "Confidence Analysis"
2. **IRR Metrics Tab** → Agreement heatmap (matrix), pairwise κ table, multi-coder statistics
3. **Accuracy Metrics Tab** → Confusion matrices (per agent/coder), Precision/Recall/F1 table, gold standard comparison
4. **Confidence Analysis Tab** → Histogram of confidence scores, correlation chart (confidence vs. accuracy)
5. **Export** → "Export Report" button → Modal: Format (PDF/XLSX), Include raw data checkbox → Download

**Key Interactions:**
- Interactive heatmaps (hover for values)
- Filterable tables (by agent, coder, date range)
- Real-time metric updates (polling or WebSocket)

### Flow 8: Chatbot Assistant

**Steps:**
1. **Chatbot Panel** → Collapsible sidebar (right side), chat input at bottom
2. **Contextual Suggestions** → Pre-filled prompts based on current page:
   - "Refine coding scheme" (on scheme page)
   - "Debug agent prompt" (on agent page)
   - "Explain discrepancy" (on evaluation page)
3. **Chat Interface** → Message bubbles (user/assistant), typing indicator, code blocks with syntax highlighting
4. **Context Awareness** → Chatbot has access to current project ID, scheme definitions, agent configs (but not raw data)

**Key Interactions:**
- Auto-scroll to latest message
- Copy code snippets from responses
- "Apply Suggestion" buttons for actionable recommendations

---

## 3. Component Structure

### Core Layout Components

```
<AppLayout>
  <Header />           // Navigation, user menu, notifications
  <Sidebar />          // Project navigation (optional)
  <MainContent />      // Page-specific content
  <ChatbotPanel />     // Collapsible assistant (optional)
</AppLayout>
```

### Project Management Components

```
<ProjectList />
  <ProjectCard />      // Project summary card
  <CreateProjectModal />

<ProjectDetail />
  <ProjectHeader />    // Title, status, actions
  <ProjectTabs />      // Data, Schemes, Agents, Coding, Evaluation
```

### Data Upload Components

```
<DataUploadPage />
  <FileUploadZone />   // Drag-and-drop area
  <FilePreview />      // Table preview
  <ColumnMapper />     // Dropdown selectors
  <ImportProgress />   // Progress bar with status
```

### Coding Scheme Components

```
<SchemeEditor />
  <SchemeTree />       // Hierarchical code tree
  <CodeNode />         // Individual code with expand/collapse
  <CodeFormModal />    // Add/edit code form
  <SchemeImportExport /> // JSON upload/download
```

### AI Agent Components

```
<AgentList />
  <AgentCard />        // Agent summary
  <CreateAgentModal />

<AgentConfigForm />
  <AgentBasicInfo />   // Name, role, modality
  <PromptBuilder />    // Rich text editor with variables
  <PromptPreview />    // Filled template preview
  <OutputStructureEditor /> // JSON schema editor

<PipelineDesigner />
  <PipelineCanvas />   // Drag-and-drop area
  <AgentNode />        // Draggable agent card
  <ConnectionLine />   // Dependency visualization
  <ExecutionGroup />   // Parallel execution grouping
```

### Human Coding Components

```
<CodingWorkQueue />
  <ItemList />         // Assigned items
  <ItemCard />         // Item summary with status

<TextCodingView />
  <TextDisplay />      // Highlightable text content
  <TextSpan />         // Annotated span
  <CodePanel />        // Code selection tree
  <SelectedCodesList /> // Applied codes with confidence
  <RationaleInput />   // Textarea for rationale

<ImageCodingView />
  <ImageViewer />      // Zoom/pan image display
  <AnnotationCanvas /> // Overlay for regions
  <AnnotationToolbar /> // Drawing tools
  <RegionAnnotation /> // Individual region
  <CodePanel />        // Same as text coding

<HybridValidationView />
  <AIOutputPanel />    // AI codes (collapsed)
  <AICodeItem />       // Individual AI code
  <HumanOverridePanel /> // Human coding interface
  <ComparisonIndicator /> // Agreement/conflict visual
```

### Evaluation Components

```
<EvaluationDashboard />
  <MetricTabs />       // IRR, Accuracy, Confidence
  <AgreementHeatmap /> // Matrix visualization
  <ConfusionMatrix />  // Table/grid visualization
  <ConfidenceHistogram /> // Chart component
  <MetricTable />      // Tabular data
  <ExportModal />      // Export options
```

### Chatbot Components

```
<ChatbotPanel />
  <ChatHeader />       // Title, minimize button
  <ChatMessages />     // Message list
  <ChatMessage />      // Individual message bubble
  <ChatInput />        // Input with send button
  <ContextualSuggestions /> // Pre-filled prompts
```

### Shared/Utility Components

```
<Button />             // Primary, secondary, danger variants
<Modal />              // Reusable modal wrapper
<Table />              // Data table with sorting/filtering
<Card />               // Content card wrapper
<Badge />              // Status badges
<Spinner />            // Loading indicator
<Toast />              // Notification toast
<ConfirmDialog />      // Confirmation modal
```

---

## 4. Visual Mockups (Text-Based)

### Screen 1: Dashboard / Project List

```
┌─────────────────────────────────────────────────────────────┐
│ Header: [Logo] Multi-Agent Coding Platform    [User Menu]    │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  Projects                                    [+ New Project] │
│  ┌─────────────────────────────────────────────────────┐    │
│  │ Project: "Student Response Analysis"                │    │
│  │ Status: Active | Items: 1,234 | Coders: 3          │    │
│  │ [View] [Settings]                                   │    │
│  └─────────────────────────────────────────────────────┘    │
│  ┌─────────────────────────────────────────────────────┐    │
│  │ Project: "Image Classification Study"               │    │
│  │ Status: Draft | Items: 0 | Coders: 1               │    │
│  │ [View] [Settings]                                   │    │
│  └─────────────────────────────────────────────────────┘    │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

### Screen 2: Text Coding Interface

```
┌─────────────────────────────────────────────────────────────┐
│ Header: [Back] Item 42 of 150    [Save] [Next]             │
├──────────────────────┬──────────────────────────────────────┤
│                      │ Coding Scheme                        │
│  Text Content        │ ┌────────────────────────────────┐  │
│  ─────────────────   │ │ 📁 Content Analysis            │  │
│                      │ │   ✓ Strong Evidence            │  │
│  [Selectable text]   │ │   ✓ Weak Evidence              │  │
│  The student         │ │   ✓ No Evidence                │  │
│  demonstrates        │ │ 📁 Misconceptions              │  │
│  clear understanding │ │   ○ Minor Misconception        │  │
│  of the concept...   │ │   ○ Major Misconception        │  │
│                      │ └────────────────────────────────┘  │
│  [Highlighted span]  │                                      │
│  "clear understanding"│ Selected Codes:                    │
│  (purple background) │ ┌────────────────────────────────┐  │
│                      │ │ Strong Evidence                 │  │
│                      │ │ Confidence: [━━━━━━━━━●] 0.85  │  │
│                      │ │ Rationale: [textarea...]       │  │
│                      │ │ [Remove]                        │  │
│                      │ └────────────────────────────────┘  │
│                      │                                      │
│                      │ [Submit Coding]                     │
└──────────────────────┴──────────────────────────────────────┘
```

### Screen 3: Image Coding Interface

```
┌─────────────────────────────────────────────────────────────┐
│ Header: [Back] Item 23 of 150    [Save] [Next]             │
├──────────────────────┬──────────────────────────────────────┤
│                      │ Annotation Tools                     │
│  Image Viewer        │ [Rectangle] [Polygon] [Freehand]     │
│  ─────────────────   │                                      │
│                      │ Coding Scheme                        │
│  [Zoomable image]    │ ┌────────────────────────────────┐  │
│                      │ │ 📁 Visual Elements             │  │
│  ┌─────────────┐    │ │   ○ Diagram                    │  │
│  │ [Region 1]  │    │ │   ○ Chart                      │  │
│  │ "Diagram"    │    │ │   ○ Text                       │  │
│  └─────────────┘    │ └────────────────────────────────┘  │
│                      │                                      │
│  ┌─────────────┐    │ Selected Regions:                   │
│  │ [Region 2]  │    │ ┌────────────────────────────────┐  │
│  │ "Chart"     │    │ │ Region 1: Diagram              │  │
│  └─────────────┘    │ │ Confidence: [━━━━━━━━━●] 0.90  │  │
│                      │ │ [Edit] [Remove]                 │  │
│                      │ └────────────────────────────────┘  │
│                      │                                      │
│                      │ [Submit Coding]                     │
└──────────────────────┴──────────────────────────────────────┘
```

### Screen 4: AI Agent Pipeline Designer

```
┌─────────────────────────────────────────────────────────────┐
│ Header: Agent Pipeline Configuration                         │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  Pipeline Canvas (Drag & Drop)                               │
│  ┌─────────────────────────────────────────────────────┐    │
│  │                                                       │    │
│  │  ┌──────────────┐                                    │    │
│  │  │ Primary Coder│                                    │    │
│  │  │ (Text)       │                                    │    │
│  │  └──────┬───────┘                                    │    │
│  │         │                                            │    │
│  │  ┌──────▼───────┐  ┌──────────────┐                │    │
│  │  │ Validator    │  │ Confidence   │                │    │
│  │  │ Agent        │  │ Evaluator    │                │    │
│  │  └──────┬───────┘  └──────┬───────┘                │    │
│  │         │                  │                        │    │
│  │         └────────┬─────────┘                        │    │
│  │                  │                                  │    │
│  │         ┌────────▼────────┐                        │    │
│  │         │ Refinement      │                        │    │
│  │         │ Agent           │                        │    │
│  │         └─────────────────┘                        │    │
│  │                                                       │    │
│  └─────────────────────────────────────────────────────┘    │
│                                                               │
│  Agent Library (Drag to add):                                │
│  [Primary Coder] [Validator] [Confidence Evaluator] [Refinement]│
│                                                               │
│  [Save Pipeline] [Test Run]                                 │
└─────────────────────────────────────────────────────────────┘
```

### Screen 5: Evaluation Dashboard

```
┌─────────────────────────────────────────────────────────────┐
│ Header: Evaluation Metrics - Project: "Student Analysis"     │
├─────────────────────────────────────────────────────────────┤
│ Tabs: [IRR Metrics] [Accuracy] [Confidence] [Export]        │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  Agreement Heatmap (Pairwise Cohen's κ)                      │
│  ┌──────────┬──────┬──────┬──────┬──────┐                  │
│  │          │Human1│Human2│AI-A  │AI-B  │                  │
│  ├──────────┼──────┼──────┼──────┼──────┤                  │
│  │ Human1   │ 1.00 │ 0.85 │ 0.78 │ 0.82 │                  │
│  │ Human2   │ 0.85 │ 1.00 │ 0.80 │ 0.79 │                  │
│  │ AI-A     │ 0.78 │ 0.80 │ 1.00 │ 0.88 │                  │
│  │ AI-B     │ 0.82 │ 0.79 │ 0.88 │ 1.00 │                  │
│  └──────────┴──────┴──────┴──────┴──────┘                  │
│                                                               │
│  Confusion Matrix (AI-A vs. Gold Standard)                   │
│  ┌──────────┬──────┬──────┬──────┐                          │
│  │          │Code1 │Code2 │Code3 │                          │
│  ├──────────┼──────┼──────┼──────┤                          │
│  │ Pred: C1 │  45  │  3   │  2   │                          │
│  │ Pred: C2 │  5   │  38  │  4   │                          │
│  │ Pred: C3 │  1   │  2   │  40  │                          │
│  └──────────┴──────┴──────┴──────┘                          │
│                                                               │
│  [Export Report] [Refresh Metrics]                           │
└─────────────────────────────────────────────────────────────┘
```

---

## 5. Styling Guidance (Tailwind CSS)

### Color Classes

```css
/* Primary Actions */
.btn-primary { @apply bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-md font-medium; }
.btn-secondary { @apply bg-gray-200 hover:bg-gray-300 text-gray-800 px-4 py-2 rounded-md; }

/* Status Colors */
.status-active { @apply bg-green-100 text-green-800 px-2 py-1 rounded-full text-sm; }
.status-pending { @apply bg-yellow-100 text-yellow-800 px-2 py-1 rounded-full text-sm; }
.status-error { @apply bg-red-100 text-red-800 px-2 py-1 rounded-full text-sm; }

/* Code Highlighting */
.code-highlight { @apply bg-purple-100 border-purple-300 border-2 rounded px-1; }
.annotation-span { @apply bg-purple-100 border-purple-400 border-dashed border-2 cursor-pointer; }
.annotation-region { @apply border-purple-500 border-2 border-dashed; }
```

### Layout Classes

```css
/* Container */
.container-main { @apply max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8; }

/* Cards */
.card { @apply bg-white rounded-lg shadow-md p-6 border border-gray-200; }
.card-header { @apply border-b border-gray-200 pb-4 mb-4; }

/* Split Panels */
.panel-left { @apply w-3/5 pr-4; }
.panel-right { @apply w-2/5 pl-4 border-l border-gray-200; }

/* Grid Layouts */
.grid-cols-auto { @apply grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4; }
```

### Component-Specific Styles

```css
/* File Upload Zone */
.upload-zone {
  @apply border-2 border-dashed border-gray-300 rounded-lg p-12 text-center;
  @apply hover:border-blue-400 hover:bg-blue-50 transition-colors;
}

/* Code Tree */
.code-tree-node {
  @apply flex items-center py-2 px-3 hover:bg-gray-50 rounded cursor-pointer;
}
.code-tree-node-selected {
  @apply bg-purple-100 border-l-4 border-purple-500;
}

/* Annotation Tools */
.toolbar {
  @apply flex gap-2 p-2 bg-gray-100 rounded-lg mb-4;
}
.tool-button {
  @apply px-4 py-2 bg-white border border-gray-300 rounded hover:bg-gray-50;
}
.tool-button-active {
  @apply bg-blue-600 text-white border-blue-600;
}

/* Chatbot */
.chat-message-user {
  @apply bg-blue-600 text-white rounded-lg p-3 ml-auto max-w-md;
}
.chat-message-assistant {
  @apply bg-gray-100 text-gray-900 rounded-lg p-3 mr-auto max-w-md;
}
```

### Responsive Breakpoints

```css
/* Mobile First */
@media (min-width: 640px) { /* sm */ }
@media (min-width: 768px) { /* md */ }
@media (min-width: 1024px) { /* lg */ }
@media (min-width: 1280px) { /* xl */ }

/* Example: Responsive Split Panel */
.split-panel {
  @apply flex flex-col lg:flex-row;
}
```

### Accessibility

```css
/* Focus States */
.focus-ring {
  @apply focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2;
}

/* Screen Reader Only */
.sr-only {
  @apply absolute w-px h-px p-0 -m-px overflow-hidden whitespace-nowrap border-0;
}
```

---

## 6. Interaction Patterns

### Keyboard Shortcuts

- `Ctrl+S` / `Cmd+S`: Save current coding
- `N`: Next item
- `P`: Previous item
- `Esc`: Close modal/cancel
- `Ctrl+K`: Focus search/command palette
- `?`: Show keyboard shortcuts help

### Loading States

- Skeleton loaders for data tables
- Spinner for API calls (< 2s)
- Progress bar for long operations (> 2s)
- Optimistic UI updates where possible

### Error Handling

- Inline validation errors (red text below fields)
- Toast notifications for API errors
- Retry buttons for failed operations
- Graceful degradation (show partial data if some fails)

### Success Feedback

- Toast notifications for successful saves
- Visual checkmarks for completed items
- Progress indicators for multi-step processes
- Confirmation modals for destructive actions

---

## 7. Accessibility Considerations

- **ARIA Labels:** All interactive elements have descriptive labels
- **Keyboard Navigation:** Full keyboard support for all features
- **Color Contrast:** WCAG AA compliant (4.5:1 for text)
- **Screen Readers:** Semantic HTML, proper heading hierarchy
- **Focus Management:** Visible focus indicators, logical tab order
- **Alt Text:** All images have descriptive alt text

---

**End of Design Specification**

