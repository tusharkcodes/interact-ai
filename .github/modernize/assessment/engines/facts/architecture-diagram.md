# Architecture Diagram

This repository contains an embedded Shopify admin app, a separate FastAPI backend, and Shopify theme app extensions for chat and voice. The diagrams describe the current implementation; the storefront chat and voice widgets are prototypes and are not yet connected to the backend.

## Application Architecture

<!-- mermaid-checked: no \n, no em-dash/en-dash, no {} in labels, subgraphs are id["label"], arrows are -->|"label"|, all subgraphs closed by end, ids unique -->
```mermaid
flowchart TD
    subgraph Channels["Shopify channels"]
        Admin["Shopify Admin"]
        Storefront["Shopify storefront"]
        ThemeWidgets["Chat and voice theme blocks"]
    end
    subgraph WebApp["Embedded app"]
        MerchantUI["React Router merchant UI"]
        AppServer["React Router server routes"]
        ApiClient["App Bridge token and Axios client"]
        SessionDb[("Prisma SQLite sessions")]
    end
    subgraph Backend["Backend services"]
        FastAPI["FastAPI REST API"]
        Auth["Shopify token and internal auth"]
        Business["Agent, document, and chat logic"]
    end
    subgraph Data["Data stores"]
        Postgres[("PostgreSQL via SQLAlchemy")]
        Qdrant[("Qdrant vector store")]
        Redis[("Redis conversation memory")]
        Uploads[("Local document uploads")]
    end
    subgraph Integrations["External integrations"]
        ShopifyAPI["Shopify Admin API and webhooks"]
        Ollama["Ollama embedding service"]
        LLM["Groq or OpenAI compatible API"]
    end

    Admin -->|"embedded admin interface"| MerchantUI
    Storefront -->|"renders theme blocks"| ThemeWidgets
    MerchantUI -->|"dashboard and server routes"| AppServer
    MerchantUI -->|"session token API requests"| ApiClient
    ApiClient -->|"same origin API proxy"| FastAPI
    AppServer -->|"session persistence"| SessionDb
    AppServer -->|"OAuth and GraphQL"| ShopifyAPI
    ShopifyAPI -->|"webhook callbacks"| AppServer
    AppServer -->|"dashboard and internal sync"| FastAPI
    FastAPI -->|"route authentication"| Auth
    Auth -->|"authorized requests"| Business
    Business -->|"tenant records"| Postgres
    Business -->|"vector search and storage"| Qdrant
    Business -->|"conversation state"| Redis
    Business -->|"uploaded source files"| Uploads
    Business -->|"document and query embeddings"| Ollama
    Business -->|"answer generation"| LLM
```

### Technology Stack Summary

| Layer | Technology | Version | Purpose |
|---|---|---|---|
| Merchant UI | React and React Router | React 18.3.1, React Router 7.18.2 | Embedded Shopify admin screens and server routes |
| Shopify integration | Shopify React Router SDK and App Bridge | SDK ^1.2.1, App Bridge React ^4.2.4 | Admin authentication, session tokens, navigation, and webhooks |
| Build and development | Vite and Shopify CLI | Vite ^6.3.6 | Frontend development and widget bundle builds |
| Storefront extensions | React theme app extension | React 18.3.1 | Mounts chat and voice widget bundles in Shopify themes |
| Backend API | Python, FastAPI, and Uvicorn | Python 3.11; FastAPI 0.115.12 observed locally; requirements are unpinned | REST endpoints for dashboard, agents, documents, chat, and internal sync |
| Relational data | PostgreSQL, SQLAlchemy, Alembic, and psycopg | Requirements are unpinned | Shop, agent, knowledge base, and document metadata |
| Shopify session data | Prisma and SQLite | Prisma ^6.16.3 | Shopify app session persistence |
| Vector data | Qdrant | Not pinned | Stores document chunk embeddings for retrieval |
| Conversation state | Redis | Not pinned | Short chat history and rolling summaries |
| AI services | Ollama and an OpenAI-compatible LLM API | Embedding model configured as `nomic-embed-text-v2-moe`; Groq is the default provider | Embeddings, retrieval context, and generated responses |
| Upload storage | Local filesystem | Not applicable | Stores uploaded source documents before and during processing |

### Data Storage & External Services

The frontend stores Shopify sessions in SQLite through Prisma. The FastAPI backend uses SQLAlchemy with PostgreSQL for shop and AI feature metadata, stores uploaded files on the local filesystem, and stores vectors in Qdrant. Redis backs chat history and summaries. Document and query embeddings use Ollama; chat generation uses the configured OpenAI-compatible LLM endpoint, with Groq as the default. Shopify Admin API calls and webhooks are handled by the embedded app server. The repository does not show the storefront chat or voice prototypes calling the backend yet.

### Key Architectural Decisions

- The embedded admin app obtains Shopify session tokens in the browser. App API calls send those tokens to FastAPI, which validates the shop identity; server-to-server installation and privacy sync uses a separate shared secret.
- Persistence is split by responsibility: Prisma SQLite for Shopify sessions, PostgreSQL for application records, Qdrant for vectors, Redis for conversation state, and local files for uploads.
- The document pipeline extracts, cleans, chunks, and embeds uploads before storing vectors. Chat retrieves relevant vectors, builds context, and calls the configured LLM.
- The theme chat and voice extensions currently provide prototype UI behavior only; they are not yet connected to the backend chat endpoint.

## Component Relationships

<!-- mermaid-checked: no \n, no em-dash/en-dash, no {} in labels, subgraphs are id["label"], arrows are -->|"label"|, all subgraphs closed by end, ids unique -->
```mermaid
flowchart LR
    subgraph Presentation["Presentation"]
        cHome["Home dashboard"]
        cAgentUI["Agents and knowledge base UI"]
        cApiClient["Axios client with App Bridge token"]
        cHomeProxy["Dashboard loader proxy"]
        cShopifyServer["Shopify server and webhook handlers"]
        cWidget["Theme widget prototypes"]
    end
    subgraph ApiLogic["API and business logic"]
        cFastAPI["FastAPI router application"]
        cJwtAuth["Shopify JWT tenant auth"]
        cInternalAuth["Internal shared secret auth"]
        cDashboard["Dashboard router"]
        cAgentApi["Agent router"]
        cDocumentApi["Document router"]
        cChatApi["Chat completion router"]
        cInternalApi["Install and privacy sync router"]
        cDocumentPipeline["Document processing pipeline"]
        cRag["RAG retrieval and generation"]
        cConversation["Conversation memory service"]
        cEmbedding["Embedding adapter"]
        cLlmClient["OpenAI compatible LLM adapter"]
    end
    subgraph Persistence["Persistence"]
        cSqlAlchemy["SQLAlchemy models and sessions"]
        cPostgres[("PostgreSQL")]
        cPrisma["Prisma session adapter"]
        cSqlite[("SQLite session database")]
        cFiles[("Local upload storage")]
        cQdrant[("Qdrant vectors")]
        cRedis[("Redis chat state")]
    end

    cHome -->|"fetches dashboard data"| cHomeProxy
    cAgentUI -->|"uses authenticated API client"| cApiClient
    cApiClient -->|"REST through same origin proxy"| cFastAPI
    cHomeProxy -->|"forwards Shopify token"| cFastAPI
    cShopifyServer -->|"stores Shopify sessions"| cPrisma
    cPrisma -->|"persists sessions"| cSqlite
    cShopifyServer -->|"installation and privacy sync"| cInternalApi
    cFastAPI -->|"dispatches requests"| cDashboard
    cFastAPI -->|"dispatches requests"| cAgentApi
    cFastAPI -->|"dispatches requests"| cDocumentApi
    cFastAPI -->|"dispatches requests"| cChatApi
    cFastAPI -->|"dispatches requests"| cInternalAuth
    cInternalAuth -->|"guards internal routes"| cInternalApi
    cJwtAuth -.->|"guards dashboard"| cDashboard
    cJwtAuth -.->|"guards agent APIs"| cAgentApi
    cJwtAuth -.->|"guards document APIs"| cDocumentApi
    cJwtAuth -.->|"guards chat APIs"| cChatApi
    cJwtAuth -->|"resolves shop record"| cSqlAlchemy
    cDashboard -->|"queries"| cSqlAlchemy
    cAgentApi -->|"reads and writes"| cSqlAlchemy
    cDocumentApi -->|"persists metadata"| cSqlAlchemy
    cDocumentApi -->|"processes uploads"| cDocumentPipeline
    cDocumentPipeline -->|"reads and updates"| cSqlAlchemy
    cDocumentPipeline -->|"stores source files"| cFiles
    cDocumentPipeline -->|"creates vectors"| cEmbedding
    cEmbedding -->|"writes embeddings"| cQdrant
    cChatApi -->|"loads agent configuration"| cSqlAlchemy
    cChatApi -->|"loads conversation context"| cConversation
    cConversation -->|"reads and writes memory"| cRedis
    cChatApi -->|"retrieves context and generates answer"| cRag
    cRag -->|"embeds query"| cEmbedding
    cRag -->|"searches vectors"| cQdrant
    cRag -->|"requests response"| cLlmClient
    cInternalApi -->|"updates shop records"| cSqlAlchemy
```

### Component Inventory

| Component | Layer | Type | Responsibility |
|---|---|---|---|
| Home dashboard | Presentation | React page and components | Displays dashboard cards and requests dashboard data |
| Agents and knowledge base UI | Presentation | React components | Lists agents, creates agents, manages knowledge bases, and exposes the chat playground |
| Axios client | Presentation | HTTP client and interceptor | Adds the Shopify App Bridge session token to API requests |
| Dashboard loader proxy | Presentation | React Router resource route | Authenticates the admin request and forwards its bearer token to FastAPI |
| Shopify server and webhook handlers | Presentation and integration | Shopify SDK server routes | Handles embedded app authentication, session storage, Shopify Admin calls, lifecycle sync, and webhook callbacks |
| Theme widget prototypes | Storefront | Shopify theme app extension | Mounts chat and voice UI; current interactions are demo-only |
| FastAPI router application | API | ASGI application | Mounts the backend REST routers and initializes the Qdrant collection |
| Shopify JWT tenant auth | API cross-cutting | FastAPI dependency | Verifies the Shopify ID token and resolves its shop record |
| Internal shared secret auth | API cross-cutting | FastAPI dependency | Protects server-to-server shop and privacy synchronization endpoints |
| Dashboard router | API | FastAPI router | Returns dashboard data and store installation counts |
| Agent router | API and business logic | FastAPI router | Creates and lists shop-scoped agents and resolves LLM settings |
| Document router | API and business logic | FastAPI router | Accepts uploads, manages knowledge bases, and exposes document status |
| Document processing pipeline | Business logic | Processing service | Extracts, cleans, chunks, embeds, and indexes uploaded documents |
| Chat completion router | API and business logic | FastAPI router | Validates agent state, manages conversation context, and delegates response generation |
| RAG service | Business logic | Retrieval and generation service | Embeds queries, retrieves shop-scoped context, and builds LLM responses |
| Conversation memory service | Business logic | Redis-backed service | Stores recent turns and rolling conversation summaries |
| Embedding adapter | Integration | Ollama client | Creates document and query embeddings |
| OpenAI-compatible LLM adapter | Integration | LLM client | Sends chat completion requests to the configured provider |
| SQLAlchemy models and sessions | Data access | ORM and session factory | Reads and writes shops, agents, knowledge bases, and document metadata |
| Prisma session adapter | Data access | ORM adapter | Persists Shopify authentication sessions |
| PostgreSQL | Data store | Relational database | Stores backend business records |
| SQLite session database | Data store | Relational database | Stores Shopify app sessions in the current Prisma schema |
| Local upload storage | Data store | Filesystem | Stores source documents for processing |
| Qdrant | Data store | Vector database | Stores and searches knowledge base embeddings |
| Redis | Data store | Key-value store | Stores chat turns, summary state, counters, and locks |
