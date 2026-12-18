# MULTI-TENANT READY AI E-COMMERCE PLATFORM

<!-- A4 report manuscript. Keep hard page breaks for export. -->
<!-- Suggested export: pandoc docs/PBL_PROJECT_REPORT.md -o PBL_Project_Report.pdf --pdf-engine=xelatex -V papersize:a4 -V fontsize=11pt -V geometry:margin=25mm -->

<div align="center">

**BRAINWARE UNIVERSITY**  
**DEPARTMENT OF COMPUTER SCIENCE & ENGINEERING - ARTIFICIAL INTELLIGENCE**

## PROJECT-BASED LEARNING REPORT

### MULTI-TENANT READY AI E-COMMERCE PLATFORM

**Course Name:** [Insert Course Name]  
**Course Code:** [Insert Course Code]  
**Student Name:** [Insert Full Name]  
**Student Code:** [Insert Student Code]  
**Program Name:** B.Tech CSE (Artificial Intelligence)  
**Semester:** [Insert Semester]  
**University Roll No.:** [Insert Roll Number]  
**Registration No.:** [Insert Registration Number]

**Project Repository:** [Insert repository URL]  
**Submission Date:** 16 December 2026

</div>

> **Cover image placeholder:** replace with the official university logo and campus image if required by the department. The supplied template's first page includes these elements.

\newpage

<!-- A4 PAGE 2 -->
<div align="center">

# MULTI-TENANT READY AI E-COMMERCE PLATFORM

## A PROJECT REPORT

Submitted by  
**[Insert Full Name, Student Code, Registration Number and Roll Number]**

in partial fulfilment of the requirements for the degree of

## BACHELOR OF TECHNOLOGY

in  
## COMPUTER SCIENCE AND ENGINEERING (ARTIFICIAL INTELLIGENCE)

**BRAINWARE UNIVERSITY**  
398, Ramkrishnapur Road, Barasat, North 24 Parganas, Kolkata - 700 125

**[Month and Year of Submission]**

</div>

### Declaration and project scope

This report describes the supplied E-Commerce-AI codebase as inspected for this project. Counts identified as a database snapshot or route inventory are observations from the local development environment on the report date; they can change as data and code change. No claim of production scale, revenue improvement, model accuracy, or measured latency is made unless a measurement is explicitly stated. The project is described as **deployment-isolated multi-tenancy**: the same codebase can be customized and deployed separately for different brands. Each brand's deployment must use its own data and infrastructure configuration to provide isolation.

\newpage

<!-- A4 PAGE 3 -->
## ABSTRACT

This project develops a customizable e-commerce platform that allows a store owner to operate a branded online shop using one reusable codebase. The central multi-tenancy idea is deployment-level isolation: each business can deploy its own instance, choose its store name and logo, customize its color theme, configure its AI provider, and connect its own database, Redis service, storage, credentials, and domain. Separate runtime environments and data services provide a clear security boundary between brands. This differs from a shared SaaS database in which many tenants share tables and require tenant identifiers and row-level filtering.

The application combines a server-rendered React storefront with a Python FastAPI backend. It supports browsing, search, product details, guest carts and wishlists, authentication, checkout, orders, coupons, and an administrative workspace for product, brand, theme, and AI management. The AI shopping assistant uses catalog retrieval to ground recommendations in current product records. A process-local searchable catalog map tokenizes names, categories, and descriptions, expands selected synonyms, scores field matches, and refreshes after catalog changes. When lexical retrieval has no match, a Sentence Transformers embedding model and FAISS index provide semantic retrieval, with a keyword fallback if vector dependencies are unavailable. Retrieved product identifiers are resolved back to database rows so the assistant receives current price and stock values.

The admin product form also provides AI-assisted description drafting from a product name, category, and optional feature keywords. Generated text is returned to the form for human review before the normal product-save workflow. The AI provider settings support Gemini Auto/fallback configuration and Groq, and provider credentials are encrypted before persistence.

The local data snapshot contained 552 products in 19 categories, 3 user accounts, 2 coupons, 1 rating, and no orders at inspection time. The FastAPI OpenAPI document exposed 53 paths and 73 method operations. These are inventory counts, not load or accuracy benchmarks. The report follows the supplied lab-report format and documents objectives, background, methodology, architecture, results, evaluation criteria, limitations, screenshot placeholders, and future work.

**Keywords:** E-commerce, deployment isolation, white-label storefront, multi-tenancy, product catalog, retrieval-augmented generation, semantic search, FastAPI, React SSR, Redis.

\newpage

<!-- A4 PAGE 4 -->
## CONTENTS

| Section | Planned A4 page |
|---|---:|
| Abstract | 3 |
| Contents | 4-5 |
| List of Tables | 6 |
| List of Figures | 7 |
| Symbols, Abbreviations and Nomenclature | 8 |
| 1. Introduction | 9-10 |
| 2. Background Study | 11-13 |
| 3. Theory, Methodology, Materials and Methods | 14-30 |
| 4. Results, Analysis and Discussions | 31-36 |
| 5. Conclusion, Future Scope and Limitations | 37-40 |
| Appendices | 41-46 |
| References | 47 |

### Chapter 1 - Introduction

1.1 General background  
1.2 Problem statement  
1.3 Objectives and success criteria  
1.4 Scope and assumptions  
1.5 Organization of the report

### Chapter 2 - Background Study

2.1 E-commerce workflow overview  
2.2 Deployment-isolated multi-tenancy  
2.3 White-label customization  
2.4 Retrieval-augmented generation  
2.5 Technical challenges and design choices

\newpage

<!-- A4 PAGE 5 -->
## CONTENTS (CONTINUED)

### Chapter 3 - Theory, Methodology, Materials and Methods

3.1 Requirements and personas  
3.2 System architecture and request flow  
3.3 Deployment isolation model  
3.4 Brand, logo and theme workflow  
3.5 Catalog memory and lexical retrieval  
3.6 Embeddings, FAISS and retrieval fallback  
3.7 Shopping assistant and product suggestions  
3.8 AI product-description assistance  
3.9 Storefront and administration workflow  
3.10 Data model, API and technology stack  
3.11 Security and operational method

### Chapter 4 - Results, Analysis and Discussions

4.1 Local system inventory  
4.2 Functional observations  
4.3 Evaluation metrics and measurement plan  
4.4 Analysis, risks and interpretation

### Chapter 5 - Conclusion, Future Scope and Limitations

5.1 Summary and conclusion  
5.2 Practical learning  
5.3 Current limitations  
5.4 Future scope and deployment roadmap

### Appendices

A. Codebase directory guide  
B. Main user and admin workflows  
C. Screenshot placeholders  
D. Quantitative observation sheet and reproducibility checklist

\newpage

<!-- A4 PAGE 6 -->
## LIST OF TABLES

| Table | Caption | Planned page |
|---:|---|---:|
| 1 | Project objectives and acceptance evidence | 10 |
| 2 | Storefront and administrator use cases | 14 |
| 3 | Deployment isolation responsibilities | 16 |
| 4 | Current brand customization fields | 18 |
| 5 | Catalog retrieval score components | 20 |
| 6 | Project technology stack | 28 |
| 7 | Local data snapshot | 31 |
| 8 | API surface inventory | 31 |
| 9 | Functional checks and observed results | 34 |
| 10 | Evaluation metrics and formulas | 33 |
| 11 | Current capability versus next-stage work | 36 |
| 12 | Screenshot capture checklist | 44 |

### How to read the quantitative values

Values in the local database table and API inventory are measured counts from the development environment on 16 December 2026. They are not permanent constants. Values in the evaluation section are formulas or proposed targets, not claimed results. This distinction prevents a database inventory from being confused with a performance test, a recommendation metric from being confused with a model benchmark, or a planned SaaS feature from being described as already implemented.

The original template includes a dataset table, hardware table, dependency table, architecture and data-flow diagrams, pseudocode, output figures, conclusion, limitations, appendices, and references. The tables and placeholders in this report adapt those sections to a transactional e-commerce application rather than a supervised image-classification experiment.

\newpage

<!-- A4 PAGE 7 -->
## LIST OF FIGURES

| Figure | Caption | Planned page |
|---:|---|---:|
| 1 | Deployment-isolated brand architecture | 15 |
| 2 | Store setup and tenant data boundary | 17 |
| 3 | Admin brand customization screen | 18 |
| 4 | RAG product-retrieval flow | 21 |
| 5 | Lexical retrieval scoring sequence | 20 |
| 6 | Semantic retrieval and vector fallback | 22 |
| 7 | AI assistant tool workflow | 23 |
| 8 | Product-description drafting in Admin Studio | 24 |
| 9 | Storefront purchase journey | 25 |
| 10 | Admin order and catalog workflow | 26 |
| 11 | Screenshot: homepage | 32 |
| 12 | Screenshot: cart and checkout | 32 |
| 13 | Screenshot: AI chat and recommendations | 44 |
| 14 | Screenshot: brand/theme/AI admin pages | 44 |

> Figure placeholders are intentional. Replace them with captured screenshots from the running project before submission. Do not present a mockup as a screenshot of the implemented system.

### Suggested diagram conventions

Use solid arrows for synchronous API calls, dashed arrows for optional background or fallback paths, and a double boundary around each separately deployed brand environment. Draw the browser, React server, FastAPI service, relational database, Redis, local vector index, and external AI provider as distinct components. Label the vector route as optional, since retrieval can fall back to keyword matching when embedding components are unavailable.

\newpage

<!-- A4 PAGE 8 -->
## SYMBOLS, ABBREVIATIONS AND NOMENCLATURE

| Term | Meaning |
|---|---|
| AI | Artificial Intelligence |
| API | Application Programming Interface |
| A4 | 210 mm by 297 mm report page |
| BM25-like | Term-frequency and inverse-document-frequency ranking approximation used by catalog memory |
| CORS | Cross-Origin Resource Sharing |
| CRUD | Create, Read, Update, Delete |
| CSS | Cascading Style Sheets |
| DB | Database |
| DFD | Data Flow Diagram |
| FAISS | Similarity-search library for dense vectors |
| HSL | Hue, Saturation, Lightness |
| JWT | JSON Web Token |
| LLM | Large Language Model |
| RAG | Retrieval-Augmented Generation |
| SSR | Server-Side Rendering |
| TTL | Time to Live |
| UI / UX | User Interface / User Experience |
| Tenant | An independently branded store deployment |
| Deployment-isolated tenancy | One codebase deployed separately per brand, with separate runtime and data services |
| White-label | A reusable product presented with each customer's own brand identity |
| Catalog memory | In-process searchable index of product text and identifiers |
| Vector index | FAISS structure over normalized product text embeddings |
| SKU | Stock Keeping Unit; a merchant inventory identifier (not currently a first-class Product field) |
| Precision@k | Share of the top k retrieved results that are relevant |
| Recall@k | Share of all relevant items that appear in the top k results |

Prices are displayed in Indian Rupees (₹). The Product database field stores a whole-number price; production currency policy, taxes, rounding, and minor-unit handling should be set per country before commercial use.

\newpage

<!-- A4 PAGE 9 -->
# 1. INTRODUCTION

## 1.1 General background

Small businesses often need the same basic digital capabilities: a branded catalog, product pages, search, cart, checkout, order management, and an administrator interface. Building each store independently repeats engineering effort. A reusable commerce codebase reduces duplication, while a white-label configuration lets each business choose its own name, logo, accent palette, catalog, policies, and AI provider.

This project provides a React storefront and admin workspace, a FastAPI service, SQLAlchemy persistence, anonymous cart and wishlist state, and AI capabilities connected to product data. The public site is configured for server-side rendering through React Router Framework Mode. The backend exposes API paths under `/api`. Administrative operations are protected with role checks; storefront browsing and guest shopping can be used without signing in.

The project is especially suitable for studying the boundary between reusable software and tenant-owned information. The code can be reused across brands, but tenant safety depends on deployment configuration: a brand must run with its own database, credentials, Redis instance or namespace, uploaded assets, vector files, encryption secrets, domain, and backup scope. Code reuse alone does not isolate data.

## 1.2 Problem statement

The project addresses the effort required to launch a customizable e-commerce storefront and the difficulty of making product discovery understandable. It also addresses a second problem: generic AI answers may invent prices, stock, products, or store policy. Retrieval of live catalog records provides a grounded context for shopping answers. A third problem is the need for consistent store-level isolation when multiple businesses use the same source code. This report treats a brand as an independently deployed store environment, not as a row-sharing tenant in one multi-customer production database.

\newpage

<!-- A4 PAGE 10 -->
## 1.3 Objectives and acceptance evidence

| Objective | Project evidence |
|---|---|
| Provide a reusable e-commerce application | Shared backend, frontend routes, catalog and order workflows |
| Let each store customize its brand | Admin brand settings and logo upload interface |
| Let each store tune its palette | Six named theme colors, HSL sliders, preview and save workflow |
| Isolate different brands | Separate deployment, DB, Redis, keys, files and operational boundaries |
| Support product discovery | Catalog memory, semantic index fallback and AI assistant tools |
| Ground recommendations in live records | Resolve retrieved IDs back to current database products and prices/stock |
| Assist product authoring | Generate a concise description from name, category and optional keywords |
| Support anonymous shopping | Session-keyed guest cart and wishlist through Redis when configured |
| Support staff operations | Role-protected product, coupon, category, order and settings workflows |
| Keep the storefront indexable | React Router SSR is enabled; metadata, sitemap and robots routes exist |

## 1.4 Scope and assumptions

The implementation scope is the inspected repository and local environment. A deployment for each brand is assumed to be provisioned separately by an operator. The project does not currently implement a public tenant registration service, tenant billing, custom-domain onboarding automation, or database row isolation across many stores sharing one database. The design instead uses separate deployments and their own data services.

The screenshot positions in this document are placeholders. They must be replaced with genuine project screenshots. External provider credentials, production secrets, and customer personal information must not be embedded in screenshots or the report.

## 1.5 Organization of the report

Chapter 2 explains commerce, deployment isolation, and RAG. Chapter 3 describes the implementation and workflows. Chapter 4 presents local inventory, functional observations, and measurable evaluation criteria. Chapter 5 concludes and separates implemented capabilities from future work. Appendices provide a code map, user flows, screenshot slots, and a reproducibility checklist.

\newpage

<!-- A4 PAGE 11 -->
# 2. BACKGROUND STUDY

## 2.1 E-commerce domain overview

An online shop coordinates a catalog, customer discovery, cart state, checkout, payment or payment simulation, order records, fulfillment status, and administrative maintenance. These operations are related but should not all be owned by one component. The browser presents the experience; the backend validates business requests and applies access controls; the database stores durable business facts; a cache or key-value service can hold temporary guest state; external services handle AI inference or payment processing when configured.

The catalog is the central information source. Product name, category, description, price, stock, and images influence browsing and recommendation quality. An assistant that answers from stale prompt text can quote an old price. The project's RAG path retrieves product identifiers and then reads the current Product rows. The model receives a compact context containing current price and stock. This separates retrieval of facts from language generation.

An administrator performs a different job from a shopper. The administrator publishes products, configures a brand, sets campaign coupons, checks orders, and tunes the storefront. The customer journey should keep those tasks out of the buying flow. The project's `/admin` workspace groups the operational tools, while the public routes present discovery and purchase tasks.

## 2.2 White-label platform concept

White-label software is a shared product foundation that can be presented under different business identities. A store owner should be able to change the visible name, logo, colors, and selected content through configuration rather than editing source code. In this project the brand settings and theme settings are persisted in the database and consumed by the frontend. That makes the source repository reusable for independently deployed brands.

The project uses Indian Rupee formatting by default. This is a presentation and business assumption rather than a complete international currency engine. A regional deployment should also configure localization, tax rules, address formats, payment providers, shipping zones, and legal pages.

\newpage

<!-- A4 PAGE 12 -->
## 2.3 Deployment-isolated multi-tenancy

In this report, a **tenant is a business with its own deployment**. Every business can use the same source code, configure its own brand, and deploy it on separate infrastructure. Tenant A and Tenant B do not share the application database or service credentials. Isolation is achieved by the deployment topology: independent runtime configuration, database, Redis service or namespace, upload storage, vector index, encryption secrets, domains, backups, and logs.

```text
Shared source repository
  ├── Brand A deployment -> A frontend/API -> A DB + A Redis + A files + A secrets
  ├── Brand B deployment -> B frontend/API -> B DB + B Redis + B files + B secrets
  └── Brand C deployment -> C frontend/API -> C DB + C Redis + C files + C secrets
```

The runtime code may be identical, but tenant-owned state is not. The store administrator changes the brand name, logo, theme, and AI settings from that deployment's Admin Studio. No code branch is required for a simple brand change. An operator still has to provision and deploy the services correctly.

This is different from shared-database multi-tenancy. In a shared model, requests are resolved to a tenant ID and every query, cache key, uploaded file, search index, and background task must be tenant-scoped. This codebase's Product model has no `tenant_id`; StoreSetting and AIProviderConfig are single-store settings. That is appropriate for a deployment-per-brand model, but it must not be represented as proof of row-level isolation within one shared database.

## 2.4 Isolation is a deployment property

If two brands reuse the same `DATABASE_URL`, Redis namespace, encryption key, or vector-index path, they may share state even if they have different logos. Deployment automation must therefore set unique service resources and secrets. Network policy should prevent one tenant's application from reaching another tenant's database. Backups should be restorable independently. Logs and object-storage paths should also use a tenant-specific account or prefix with access rules.

\newpage

<!-- A4 PAGE 13 -->
## 2.5 Retrieval-Augmented Generation background

RAG combines two stages: retrieval chooses records relevant to a question, then a generative model uses those records to produce a natural-language answer. The retrieval stage can be lexical, vector-based, or hybrid. Lexical matching is inexpensive and transparent for exact product names and category terms. Dense vectors can match semantically similar wording even when the user and catalog use different terms. Neither approach removes the need to verify business facts in the database.

Sentence Transformers create fixed-size embeddings for text. The project's selected model is `sentence-transformers/all-MiniLM-L6-v2`; the code documents a 384-dimensional vector and approximately 80 MB model. FAISS stores vectors in a local `IndexFlatIP` index. Because the embeddings are normalized, inner product provides a cosine-like similarity ordering. The index is rebuilt from product names, categories, and descriptions. This design is suitable for a store-sized catalog and avoids a separately operated vector database.

The system also keeps a lightweight process-local text index. It uses tokenization, stop-word filtering, limited synonym expansion, inverse document frequency, field weights, and phrase boosts. A 30-second freshness window bounds how long this in-memory map remains before refresh. Product updates also invalidate or refresh indexes through the product write path.

## 2.6 Why not train a custom model?

The project needs catalog facts and concise product language, not a model trained from scratch. A configured hosted LLM handles language generation; a local embedding model supports semantic retrieval; ordinary database queries remain authoritative for product details. This reduces training data requirements and simplifies iteration. It also introduces provider availability, key management, rate limits, and external data-processing considerations. The store owner must configure a valid provider key and review the provider's terms for the deployment's jurisdiction.

Official technical references at the end describe FastAPI dependency injection, React Router SSR, Sentence Transformers semantic search, FAISS similarity search, Redis data types, and the Gemini API. These references support general design choices; implementation details are taken from this repository.

\newpage

<!-- A4 PAGE 14 -->
# 3. THEORY, METHODOLOGY, MATERIALS AND METHODS

## 3.1 Requirements and personas

### Store owner / administrator

The administrator needs to update the store name, upload a logo, customize colors, create and edit products, manage categories and coupons, review orders, configure AI credentials, and verify that the storefront reflects saved settings. These actions are protected by administrator or seller roles according to each route.

### Shopper

The shopper needs to browse and search without a forced account, compare current product information, save products to a wishlist, add products to a cart, and reach checkout. Account creation or login is needed when the workflow requires order placement, addresses, or payment. The storefront assistant can answer catalog questions and suggest products from the live catalog.

### Operator / deployer

The operator builds and runs the same application for each brand, supplies environment variables, configures a database, provisions Redis where shared guest state is required, assigns domain and TLS, protects secrets, and establishes tenant-specific backups and observability.

| Use case | Actor | Main output |
|---|---|---|
| Change brand name/logo | Admin | Updated customer-facing identity |
| Tune section colors | Admin | Saved six-token theme |
| Draft product copy | Admin/seller | Editable generated description |
| Ask for products | Shopper | Grounded product answer and product links |
| Add as guest | Shopper | Session-scoped cart/wishlist state |
| Place an order | Authenticated shopper | Validated order record |
| Launch a new brand | Operator | Separate deployment and services |

\newpage

<!-- A4 PAGE 15 -->
## 3.2 System architecture

The application has four main layers. The React Router frontend renders public pages and Admin Studio. Axios-based API helpers call the FastAPI service. FastAPI routers validate inputs, enforce roles, access SQLAlchemy models, and call AI/retrieval helpers. SQL databases store durable records, while Redis can hold anonymous shopping state and local files hold or cache vector-index data. Gemini and Groq are external generation providers.

```text
Browser
  -> React Router Framework Mode (SSR + hydration)
  -> FastAPI /api routes
      -> SQLAlchemy -> configured SQL database
      -> anonymous_store -> Redis (or local development fallback)
      -> AI agent -> catalog memory -> product DB rows
                   -> embeddings -> FAISS index (if lexical miss)
                   -> Gemini or Groq API
```

The React Router configuration explicitly sets `ssr: true`. Server rendering can return initial HTML and route data before client hydration, depending on the route loader. This is useful for first render and search-engine access. Interactive actions such as cart updates still call the API after hydration. SSR is a rendering strategy; it does not replace backend authorization or data validation.

FastAPI uses dependency injection for database sessions and role checks. This keeps handler code focused on route-specific behavior while sharing access and session logic. The backend returns JSON data consumed by the React frontend. The API inventory measured from the current OpenAPI document contains 53 paths and 73 HTTP method operations.

> **Figure 1 placeholder:** draw the architecture above with separate containers for browser, frontend, API, database, Redis, vector index, and AI vendor. Show three independent deployment boxes for three brands.

\newpage

<!-- A4 PAGE 16 -->
## 3.3 Tenant deployment and data-isolation methodology

For each brand, create a distinct deployment record with its own service names and secret set. The minimum tenant boundary includes:

1. **Application runtime:** separate deployment or container environment, release configuration, and service identity.
2. **Relational database:** unique database or isolated schema with credentials that cannot access other tenant databases.
3. **Redis:** separate Redis service, database index, or strongly namespaced keyspace. A separate service is the strongest operational boundary.
4. **Secrets:** unique `SECRET_KEY`, `AI_CONFIG_ENCRYPTION_KEY` where configured, provider keys, database credentials, and payment credentials.
5. **Assets and vector files:** separate storage bucket or protected prefix; separate `VECTOR_INDEX_PATH` and ID files.
6. **Domain and TLS:** tenant-specific hostname and certificate mapping to the correct frontend/API.
7. **Backups and logs:** tenant-scoped retention, restoration, access control, and deletion procedures.

This methodology uses infrastructure as the isolation boundary. A misconfigured environment variable can defeat it. Deployment automation should generate and validate unique resources, fail closed if a required setting is missing, and keep secrets out of the repository. A pre-launch checklist should compare each tenant's resource identifiers and confirm that database credentials cannot access another tenant's database.

The code stores brand and theme configuration as one store's settings. The Product table has no tenant identifier, and the AI provider row uses a single-store ID. This report treats those choices as correct for isolated deployments. They would be insufficient if multiple stores were later hosted in one application/database without additional tenant resolution and query scoping.

| Resource | Separation rule | Validation evidence |
|---|---|---|
| DB | Unique URL and credentials | Connection check and denied cross-DB access |
| Redis | Unique instance or tenant prefix | Key inspection; no cross-tenant session reads |
| AI key | Unique encrypted config per deployment | Admin test and no key disclosure |
| Media | Unique bucket/prefix | Access policy and URL ownership check |
| Vector index | Tenant-local file path | Product IDs belong to only that database |

\newpage

<!-- A4 PAGE 17 -->
## 3.4 Data flow for a new store deployment

```text
Operator obtains source
  -> configures deployment environment
  -> provisions tenant-specific DB, Redis, media storage and secrets
  -> runs schema creation / migration and seeds optional catalog data
  -> starts API and SSR frontend
  -> creates first administrator
  -> signs in to Admin Studio
  -> sets name, logo, colors, AI provider and catalog
  -> verifies a separate brand deployment
```

**Step 1: provision.** The deployment receives its own database connection. `app/database.py` reads `DATABASE_URL`; SQLite is configured with `check_same_thread=False` for the local multi-threaded API case. For a production deployment, choose and operate the SQL service deliberately, and test migration and backup behavior.

**Step 2: initialize.** The application imports model definitions and creates tables at startup for the current setup. Production deployments should use a controlled migration process and an explicit rollback plan rather than relying only on startup table creation.

**Step 3: administrator.** `python -m app.scripts.create_admin <email> <password>` creates an administrator or promotes and resets the matching account. Credentials must be unique per store environment.

**Step 4: brand.** The administrator edits the brand name and logo in the brand page, then adjusts the color palette in Store Customization. Theme values are saved through `/api/theme`; the frontend applies them as CSS custom properties.

**Step 5: catalog and AI.** The administrator adds categories and products, optionally uses “Generate with AI” for descriptions, configures a provider, and verifies the connection. Startup warms the catalog memory. Product updates invalidate or rebuild related retrieval state.

The request and state flow is identical for each brand, but the databases and service resources are different. This repeatable process is the operational meaning of multi-tenancy for this project.

> **Figure 2 placeholder:** insert a tenant onboarding sequence diagram with operator, deployment pipeline, Admin Studio, database, Redis, and provider setup.

\newpage

<!-- A4 PAGE 18 -->
## 3.5 Brand, logo and theme customization

Brand identity is stored separately from the source-code defaults. The brand settings API uses `store_brand` in `StoreSetting` and returns a default name of “E-Commerce” if no custom value has been saved. The admin brand workflow supports PNG, JPG/JPEG, and SVG data URLs. Uploaded logo content is limited to 900 KB. PNG and JPEG signatures are checked. SVG is parsed as XML and rejects active elements and external references such as scripts, iframes, remote `href`/`src`, and CSS `url(...)`. If no logo is saved, the frontend displays the brand name as text.

The Store Customization page edits six theme tokens:

| Token | Visible use | Default |
|---|---|---|
| `button` | Primary actions | `#303a45` |
| `accent` | Links and selection | `#687d8e` |
| `header` | Header surface | `#ffffff` |
| `background` | Page background | `#f6f7f8` |
| `section` | Grouped section surfaces | `#eef1f3` |
| `card` | Product and shopping cards | `#ffffff` |

Every color can be adjusted through Hue (0-359 degrees), Saturation (0-100%), and Lightness (2-100%) sliders. The page updates a preview as the values change. Saving sends six-digit hexadecimal colors to the backend, which restricts updates to the allowed token names. The client applies them through `--theme-button`, `--theme-accent`, `--theme-header`, `--theme-background`, `--theme-section`, and `--theme-card`.

> **Figure 3 screenshot placeholder:** capture Admin Studio > Brand with name and uploaded logo.  
> **Figure 4 screenshot placeholder:** capture Admin Studio > Store Customization with sliders and live preview.

\newpage

<!-- A4 PAGE 19 -->
## 3.6 Catalog memory representation

The lightweight catalog memory is a process-local index designed to make common product questions inexpensive. At refresh time it reads products and categories from SQLAlchemy, then keeps product IDs, lowercase names and categories, and term counters for name, category, and the first 1,200 description characters. A postings map connects each token to candidate product IDs. Document-frequency values support an inverse-document-frequency calculation.

The index refreshes when it is older than 30 seconds. The API startup sequence calls `warm_ai_catalog_memory()` to populate it before the first shopping query. A write to the catalog also calls refresh/invalidation logic. The catalog map stores searchable text and IDs, not authoritative price and stock facts. On a retrieval hit, RAG fetches matching Product rows again from the database and sorts them by the memory score. This is important: changes to price or stock can be reflected in the response without relying on stale text cached in a prompt.

The lexical retrieval function defaults to the top 5 results. The customer assistant's fast catalog-intent path also requests 5 products. Returned source cards are deduplicated and limited to at most 6 in the multi-tool path. These limits reduce the context sent to the generation provider and keep answers focused.

The index is process-local. With multiple API workers, each process has its own copy and refresh clock. The current 30-second TTL and mutation invalidation provide eventual freshness per process, but a production multi-worker design should send an explicit invalidation event or use a shared search service when strong synchronized freshness is needed.

> **Figure 5 placeholder:** show SQL Product/Category rows feeding tokenization, postings, term counters, IDF, and ranked IDs.

\newpage

<!-- A4 PAGE 20 -->
## 3.7 Lexical retrieval theory and scoring

The catalog memory uses a BM25-like score. It is not a call to a standalone BM25 package. The implementation tokenizes lowercase alphanumeric strings, removes a small set of intent and filler words, expands configured synonyms, gathers candidate IDs from postings, and scores occurrences in three fields.

For query term (t), product (d), and field (f), the score contribution is approximately:

```text
IDF(t) = ln(1 + (N - df(t) + 0.5) / (df(t) + 0.5))
Contribution = query_weight(t) × field_weight(f) × IDF(t)
               × tf(t,d,f) / (tf(t,d,f) + 0.8)
```

The configured field weights are **name = 4.0**, **category = 3.0**, and **description = 1.0**. Original query terms receive weight 1.0; an added synonym receives weight 0.55. An exact phrase in the product name adds 3.0; a phrase in the category adds 1.5. Scores are sorted descending and only the top `k` are returned.

This weighting reflects shopping behavior: product names and categories are stronger evidence than a long description. Synonyms help queries such as “pants” match “trousers” or “jeans,” while phrase boosts reward an exact match. It is transparent and easy to tune, but it does not understand arbitrary paraphrase, negation, complex constraints, or inventory preferences. That is why the vector fallback and database checks remain useful.

The catalog memory is refreshed only if a query reaches it and its TTL has elapsed, unless a product write explicitly invalidates it. Empty queries or queries containing only removed stop words can return no results. Such cases should be represented in a future evaluation set rather than hidden by broad, ungrounded language generation.

\newpage

<!-- A4 PAGE 21 -->
## 3.8 RAG product suggestion workflow

The customer assistant follows a bounded retrieval and response flow:

1. The storefront sends a message to `POST /api/ai/chat`, with an optional session identifier and optional authenticated user.
2. The backend loads the last conversation messages for that session and obtains the active provider configuration.
3. A fast FAQ function handles simple store questions when a fixed answer is available.
4. If the message expresses a product-catalog intent and is not classified as a non-catalog request, the agent calls `rag.retrieve_products()` with `k=5` and `fast=True`.
5. `fast=True` uses catalog memory and skips vector retrieval when there is no lexical match. Other search/tool paths may use semantic retrieval.
6. The RAG function resolves product IDs back to live rows and creates concise context containing name, ₹ price, stock count, and a limited description excerpt.
7. The configured Gemini or Groq model generates a short answer using only the provided records for product facts.
8. The response includes product source objects so the chat UI can provide product links/cards.

This is retrieval-augmented generation because the prompt is augmented with catalog facts retrieved for the user's question. The prompt explicitly tells the model to mention only listed products, prices, and stock. The system rules also discourage invented shipping, returns, sizing, payment, or warranty policy. The assistant uses a FAQ lookup for these policies and should say the store owner has not configured information when the database contains no answer.

The benefit is not that the language model becomes a database. The benefit is that it can explain and compare a small set of relevant database records in natural language. Final price, stock, and order validation still belong to server-side commerce workflows.

> **Figure 6 placeholder:** capture an actual chat question, assistant response, and linked product cards. Hide personal data and API tokens.

\newpage

<!-- A4 PAGE 22 -->
## 3.9 Semantic retrieval and fallback behavior

If lexical retrieval returns no matches and the request is not in fast mode, `rag.retrieve_products()` calls `embeddings.search()`. The embedding helper loads `sentence-transformers/all-MiniLM-L6-v2` lazily and encodes product name, category label, and description. It normalizes the vectors and builds `faiss.IndexFlatIP`, a flat inner-product index. The returned vector positions map to product IDs. The index and IDs are persisted to `VECTOR_INDEX_PATH` and its companion `.ids.npy` file when the filesystem permits.

An index invalidation flag prevents stale persisted vectors from being silently reused after product edits. If FAISS, the model, or model download is unavailable, the embedding module falls back to SQL LIKE matching with stop-word removal and common category synonyms. This supports development without forcing a large model download at API startup, since imports and model loading are lazy.

The current retrieval order is intentionally simple: lexical catalog memory first; vector similarity only when lexical search has no hits, except on the fast path; keyword fallback if semantic components fail. It is not reciprocal-rank fusion and does not combine all scores into one hybrid ranking. A future implementation could measure separate lexical, semantic, and hybrid relevance on a labeled query set before changing the order.

For a deployment-per-brand design, each deployment's vector index must be built from its own database and stored at its own path. Reusing a vector file across brand deployments could leak product names or identifiers and produce cross-brand recommendations even if SQL databases are separate. This is why vector files are included in the deployment isolation checklist.

## 3.10 Recommendation distinction

The chat agent exposes a personalized recommendation tool for signed-in shoppers and can use recent behavior such as product views, searches, and purchases where the implementation supplies that context. A separate checkout suggestions endpoint returns recently created products by timestamp; it should not be described as AI-personalized recommendations. Reports and analytics should keep these two behaviors distinct.

\newpage

<!-- A4 PAGE 23 -->
## 3.11 Shopping assistant tools and guardrails

The agent uses a ReAct-style tool-call loop. The provider may request functions such as `search_products`, `get_product`, `check_stock`, `list_categories`, `recommend_for_user`, `get_my_orders`, `track_order`, `apply_coupon_info`, and `get_faq`. Backend functions execute the requested database operation and append the result to the conversation. The model then produces a user-facing response. The loop permits a maximum of 5 tool-call iterations before requesting a final summary.

The assistant's system rules instruct it to consult tools before stating facts about products, stock, orders, coupons, or policies, unless live catalog context is already present. It should not claim a payment succeeded without a verified order. It should not request card details in chat, expose internal database/session IDs, or make up shipping and returns rules. An anonymous user asking about their orders is directed to sign in.

These rules are important for both privacy and transaction correctness. A tool call is only as safe as its server-side authorization. In particular, order lookup tools must verify that the authenticated user owns the order. Prompt text is guidance, not an authorization boundary. Every function handling customer-specific information must enforce ownership in Python/database queries.

Conversation messages are persisted to the ChatMessage model with a session identifier and optional user ID. The AI response is therefore not purely transient. Data retention, access control, deletion, and disclosure to the configured AI vendor must be included in each tenant deployment's privacy policy.

> **Figure 7 placeholder:** illustrate user prompt -> catalog or FAQ tool -> SQL result -> model -> response, with authentication checks around customer-specific tools.

\newpage

<!-- A4 PAGE 24 -->
## 3.12 AI product-description drafting

The admin product form has a “Generate with AI” control beside the description field. The user first enters a product name, then may choose a category and type feature keywords into the description area. The browser sends the name, category label, and optional keywords to `POST /api/ai/generate-description`. The backend checks that the caller has an administrator or seller role, loads the configured AI provider, builds a writing prompt, and requests a concise description. The form inserts the returned text into the description field; the administrator can edit it and must still submit the product form to save the product.

The prompt requests 3-4 sentences, approximately 60 words, with a friendly and benefit-focused tone, no heading, no markdown, and no emojis. The backend allows up to 200 output tokens. If AI is not configured, it returns an HTTP 503 rather than silently pretending the description was generated. This feature is **AI-assisted generation**, not catalog RAG: it currently uses the submitted name, category, and optional keywords rather than retrieving other products as examples. That distinction should be preserved when describing the implemented behavior.

Human review is essential. A model can add unsupported materials, compatibility claims, warranties, certifications, or specifications. Staff should check generated statements against supplier information and the actual product before saving. Future enhancements may pass verified product attributes and store tone guidelines to the prompt, and prohibit claims for missing fields.

> **Figure 8 screenshot placeholder:** capture the product editing form with the Generate with AI control and a reviewed draft. Use a dummy product or hide sensitive details.

\newpage

<!-- A4 PAGE 25 -->
## 3.13 End-to-end storefront workflow

The customer journey begins at the server-rendered homepage. The shopper can use category/navigation links, product cards, and search. Product cards can open detail pages with a description, price, stock, and review information. A shopper can add products to a guest cart or wishlist before creating an account. Guest identity is based on a validated session ID sent through the API.

The guest cart is stored in Redis when the service is available. Cart quantities use a Redis hash; wishlist product IDs use a Redis set. Keys are prefixed by `guest:<session_id>` and receive a 30-day TTL (2,592,000 seconds). The application uses `REDIS_URL` if configured and falls back to a process-local memory client for local development if Redis is absent or unavailable. That fallback is not durable and is not shared across workers, so production deployments should use working Redis and test persistence behavior.

At checkout, the backend validates the cart against the product database, stock, prices, discount, customer and address information. The user signs in or creates an account for placing an order and completing address/payment steps. An order workflow must treat server data as authoritative and avoid accepting client-submitted totals as truth. Order confirmation and order status routes provide a way to inspect the resulting record.

> **Figure 9 placeholder:** capture the public homepage and product detail page.  
> **Figure 10 placeholder:** capture guest cart, sign-in gate, and checkout steps.  
> **Note:** insert images from the running application, not from the supplied template.

\newpage

<!-- A4 PAGE 26 -->
## 3.14 Administrator workflow

The administrator signs in and enters the protected Admin Studio. The dashboard summarizes store activity. Category management organizes catalog browse paths. Product management creates and edits product name, description, image, category, price, stock, and featured state; staff can search, filter, adjust stock, upload images, and export a product CSV where supported. Coupon management defines discount codes and constraints. Order management lets staff inspect orders and update status.

The Brand page changes the customer-facing name and logo. Store Customization adjusts the six color tokens with immediate preview and save/discard controls. AI Provider settings select Gemini or Groq, set a model (Gemini Auto by default in the adapted panel), configure fallback order, test the API key, and store it encrypted. Admin routes are role-protected, and browser-side route guards complement the backend checks.

The administrator should work in this order when launching a new brand: set identity; choose an accessible palette; create categories; add a representative catalog; configure store policies and coupons; configure and test AI; run a guest purchase journey; inspect the resulting order; confirm the deployment uses tenant-specific DB, Redis, secrets, files, and backups. This order provides visible evidence that the website has been customized without editing the shared source.

| Admin task | Main result | Verification |
|---|---|---|
| Brand identity | Text mark or logo is visible | Refresh storefront and inspect header/footer |
| Theme | CSS custom properties update pages | Compare saved palette on storefront |
| Product authoring | Catalog row is created or updated | Public product page and search result |
| AI setup | Provider is tested and key encrypted | Status says verified after test |
| Coupon | Discount is configured | Apply against eligible cart |
| Order management | Status is updated | Customer order page reflects status |

\newpage

<!-- A4 PAGE 27 -->
## 3.15 Data model and API overview

The SQLAlchemy model layer includes Product, Category, User, Order, cart and wishlist entities, Rating, Comment, Coupon, ChatMessage, ProductView, SearchHistory, StoreSetting, StoreSettings, and AIProviderConfig. Product contains an integer ID, name, whole-number price, description, image URL, optional category foreign key, stock, featured flag, and creation time. The model includes relationships to orders, ratings, comments, carts, and wishlists. Store theme and brand JSON settings are held in StoreSetting key/value rows. AIProviderConfig stores one provider/model/fallback record and an encrypted API credential for a single deployment.

The public API includes operations for products, categories, search, cart, wishlists, auth, checkout, orders, coupons, reviews, brand settings, theme settings, admin metrics, and AI. The OpenAPI inventory observed 53 paths and 73 HTTP method operations. This count includes read and mutation operations. A new route or schema change will alter the count.

Request flow typically follows: route schema validation -> optional or required authentication -> role/ownership check -> SQLAlchemy query or mutation -> commit -> response schema. AI chat passes provider options into the agent, while product description generation obtains the same deployment's configured provider. The system should not rely on hidden browser state for authority.

For independent brand deployments, each database contains only that brand's users, products, orders, and settings. The application schema itself does not need tenant IDs for this topology. If a future hosted control plane manages many deployments, it may hold deployment metadata, but it should not become a shared repository of store customer data without a separately reviewed security architecture.

\newpage

<!-- A4 PAGE 28 -->
## 3.16 Materials and software environment

### Backend

Python is the primary backend language. FastAPI provides HTTP routing and dependency injection. Uvicorn runs the ASGI service. SQLAlchemy maps models and sessions. `python-dotenv` loads environment configuration. `bcrypt`, Passlib and `python-jose[cryptography]` support password hashing and token workflows. `python-multipart` supports upload forms. Celery is included for background-task capability; Redis is included for cache/session-style state. `httpx` is used for HTTP integrations. Groq is the Groq client; Gemini is called through the Gemini HTTP API adapter. `sentence-transformers`, `faiss-cpu`, and NumPy support local semantic retrieval.

### Frontend

The storefront uses React 18.3.1 and React Router 7.18.7 Framework Mode with SSR enabled. Vite builds and serves the development application. Tailwind CSS 3.4.14 provides utility styling. Axios 1.7.7 handles API requests. Zustand 4.5.5 supplies lightweight store state. `lucide-react` provides icons, `react-hot-toast` provides action feedback, `isbot` supports bot-aware rendering decisions, and `@dazecoop/liquid-glass` supplies selected glass surface effects.

### Persistence and service boundary

SQLAlchemy uses `DATABASE_URL`; the inspected local environment used SQLite. Redis is selected through `REDIS_URL`. The embedding file path can be changed through `VECTOR_INDEX_PATH`. AI keys are encrypted using `AI_CONFIG_ENCRYPTION_KEY` or the application secret. The application should fail safely if mandatory production configuration is missing.

| Component | Technology | Purpose |
|---|---|---|
| UI | React, React Router, Tailwind | Storefront/admin UI and SSR |
| API | FastAPI, Uvicorn | Validated REST endpoints |
| ORM | SQLAlchemy | Relational model and session access |
| DB (observed local) | SQLite | Development persistent records |
| Guest state | Redis; process-local fallback | Guest cart and wishlist |
| Dense retrieval | Sentence Transformers, FAISS, NumPy | Product semantic search |
| Generation | Gemini API or Groq SDK | Chat and descriptions |

\newpage

<!-- A4 PAGE 29 -->
## 3.17 Security and privacy methodology

### Authentication and permissions

Passwords are stored as hashes rather than plaintext. Login returns token-based authentication, and protected endpoints validate roles. Each order-related function must also enforce object ownership, not just a valid login. The admin UI route guard improves navigation but is not a security boundary by itself; FastAPI role checks are required on every administrative mutation.

### API credentials

AI provider credentials are encrypted at rest through the key vault and must be encrypted with a stable secret kept outside the repository. Rotating the encryption secret without a key migration can make stored credentials unreadable. Admin setup tests a candidate key before saving. Status display should distinguish a stored credential from a connection that was actually verified.

### File handling

Brand logo uploads accept PNG, JPEG, or SVG data URLs with a size ceiling of 900 KB. The backend checks binary signatures for raster files and parses SVG as XML, rejecting active content and external resources. Production deployments should also apply content security policy, safe response headers, and storage access controls.

### Tenant boundary

Deployment isolation only works when resources are unique and access rules are enforced. Do not share database credentials across tenants. Do not use one broad Redis service account without a tenant strategy. Separate encryption secrets, media buckets, vector index paths, backup destinations, and provider keys. Keep tenant deployment manifests and secrets out of public version control.

### AI data handling

Customer prompts and conversation turns may be stored in ChatMessage. Product facts are sent to the configured AI provider as context. Only the required context should be sent. Do not send passwords, payment-card data, authentication tokens, or unrelated customer records. Store policies should disclose AI processing, retention, and support escalation. The AI must never be the authority for payment success or stock allocation.

\newpage

<!-- A4 PAGE 30 -->
## 3.18 Methodology and implementation sequence

The project workflow can be described as iterative, vertical-slice development. First, the catalog and data schema establish the domain. Next, public product pages and admin CRUD routes make product facts manageable. Cart and checkout connect product data to orders. Theme and brand settings add white-label identity. The AI layer then uses the catalog rather than operating as a disconnected chatbot. Finally, SSR, metadata, deployment settings, and admin workflows provide the launch surface.

The most useful implementation loop is:

```text
Define a user task
 -> identify frontend route and API contract
 -> implement backend schema/validation/auth
 -> connect database or retrieval logic
 -> implement accessible UI action and feedback
 -> build and run smoke checks
 -> inspect output and correct workflow gaps
```

For AI work, add a separate loop: define the question type; choose deterministic FAQ, lexical retrieval, vector retrieval, or a tool; constrain context; call the model; validate output shape; render product sources; record safe diagnostics; test provider failure and empty-catalog behavior. This helps keep the system useful when a provider is unavailable.

For tenant rollout, the loop includes a second test set: provision a clean deployment; customize its brand; insert test products; add a guest cart; configure AI; verify data remains within the deployment; create a second deployment with different resources; attempt a cross-boundary access test; restore each backup independently. A logo-only test is not sufficient to establish isolation.

The project was inventoried by reading the provided template, inspecting the indexed code graph, tracing AI and configuration call paths, checking the local database and OpenAPI counts, and reviewing the main backend and frontend modules. Quantitative statements below are tied to these local observations.

\newpage

<!-- A4 PAGE 31 -->
# 4. RESULTS, ANALYSIS AND DISCUSSIONS

## 4.1 Local project inventory

The inspected development database was SQLite. Its data snapshot contained **552 products**, **19 categories**, **3 users**, **0 orders**, **0 persisted Cart rows**, **0 Wishlist rows**, **1 rating**, **2 coupons**, **6 search-history records**, and **5 chat-message records**. Guest cart and wishlist state may reside in Redis rather than relational Cart/Wishlist rows, so zero ORM cart/wishlist rows does not establish that no guest session state exists. The database snapshot is point-in-time data and should not be treated as deployment-wide capacity.

The generated FastAPI OpenAPI schema exposed **53 distinct paths** and **73 HTTP operations**. The count includes read and mutation operations. A new route or a schema/configuration change will alter the count. The frontend uses React Router Framework Mode, with `ssr: true`, and provides public product, search, cart, checkout, login, register, order, and wishlist routes, plus admin route modules.

The current store theme defines 6 adjustable color roles. Its logo handler permits 3 image MIME families and a maximum payload below 900 KB. The guest session TTL is 30 days. The catalog memory TTL is 30 seconds. The AI assistant has a maximum of 5 tool iterations. The product description prompt targets 3-4 sentences of about 60 words and uses up to 200 output tokens.

| Entity / inventory | Observed value | Interpretation |
|---|---:|---|
| Products | 552 | Local catalog records |
| Categories | 19 | Local catalog grouping records |
| Average products per category | 29.1 | Simple aggregate division only; distribution is not uniform |
| Orders | 0 | Local snapshot had no order records |
| Coupons | 2 | Local snapshot coupon records |
| API paths / operations | 53 / 73 | OpenAPI snapshot, not throughput |

\newpage

<!-- A4 PAGE 32 -->
## 4.2 Functional outcomes

The application has functional surfaces for public catalog browsing, product detail, search, cart, checkout, registration/login, orders, wishlists, category management, product management, coupons, brand identity, theme customization, AI settings, and AI chat. The product form connects a user-entered name/category/keyword set to AI-generated copy. The chat agent connects catalog-language questions to live product records and can use function tools for stock, category, FAQ, coupon, or account-aware operations.

The deployment-isolated model fits the stated goal of letting each business start its own store from the same codebase. Each deployment can save a different name, logo, and accent palette. Database state is separate when each deployment is provisioned with a separate database. Separate Redis, AI credentials, media, vector files, and backup resources must be applied as part of the deployment configuration for full isolation.

The RAG design has two retrieval mechanisms and a no-model keyword fallback. Lexical retrieval is fast and explainable; semantic retrieval handles paraphrases; fresh database rows keep price and inventory authoritative. The design avoids a vector database service for the current store-sized catalog and keeps embedding dependencies lazy so API startup is not forced to download the model.

The local inventory is not a benchmark. There are no measured production throughput numbers in this report, no labeled relevance test set, no recommendation conversion experiment, and no statistically valid AI accuracy score. Those are future evaluation activities. The quantitative results in this chapter are code/configuration counts and local data counts only.

> **Figure 11 screenshot placeholder:** storefront home with an independently customized brand.  
> **Figure 12 screenshot placeholder:** admin product list with search/filter and stock controls.

\newpage

<!-- A4 PAGE 33 -->
## 4.3 Evaluation criteria and formulas

RAG performance should be evaluated with a labeled set of natural-language queries. Human reviewers should mark relevant product IDs for each query. For top-(k) result set (R_k) and relevant set (G):

```text
Precision@k = |R_k ∩ G| / |R_k|
Recall@k    = |R_k ∩ G| / |G|
MRR         = mean(1 / rank of first relevant result)
```

For assistant answers, measure whether every cited product exists, the displayed price matches the current database, stock statements match the live row, the answer avoids unconfigured policy claims, and every product card resolves to a valid product page. A human rubric may score relevance, factuality, clarity, and policy compliance from 1 to 5. The scores must be computed from a documented sample; none are asserted here.

For storefront funnel evaluation, define product-view-to-cart rate as unique sessions adding at least one item divided by unique sessions viewing a product. Checkout completion is placed orders divided by checkout starts. Coupon usage is completed orders with a redeemed coupon divided by completed orders. Repeat-purchase rate is customers with at least two completed orders divided by customers with at least one completed order. These measures require event definitions, a time window, and privacy-compliant analytics.

For operational performance, measure p50/p95 latency by route, database query count and duration, cold versus warm embedding load, catalog refresh time, vector build time, provider response time, Redis error rate, SSR response size, and checkout error rate. Record hardware, concurrency, test data, region, and cache state with every result. Without these conditions, latency comparisons are not reproducible.

\newpage

<!-- A4 PAGE 34 -->
## 4.4 Functional verification checklist

| Check | Expected result | Evidence to capture |
|---|---|---|
| Brand name update | New typography mark appears when no logo exists | Before/after header image |
| Logo upload | PNG/JPG/SVG accepted within size and validation rules | Brand form and public header |
| Unsafe SVG | Active/external content rejected | Admin error state or API response |
| Hue slider | Full hue range updates preview | At least 3 distinct hue screenshots |
| Theme persistence | Saved colors survive reload | Before/after reload comparison |
| Catalog exact query | Relevant product ranks highly | Query, top-5 product IDs and labels |
| Catalog synonym query | Supported synonym maps to expected category | Query/result worksheet |
| Semantic fallback | Paraphrased query retrieves relevant item | Query and ranked scores |
| Vector unavailable | Keyword fallback returns best effort | Captured log and response |
| Guest cart | State persists in configured Redis TTL window | Redis key view with secrets hidden |
| AI key rejection | Failed candidate is not saved | Admin error and unchanged state |
| AI description | Generated text editable before product submit | Product form screenshot |
| Tenant isolation | Tenant A cannot read Tenant B DB/assets/cache | Isolation test report |

The checklist describes expected verification, not a claim that every production acceptance test has been executed. The tenant isolation case requires at least two independently provisioned test deployments. A local development fallback for Redis is process-local; it must not be used as evidence for cross-worker or production persistence.

### Example qualitative checks

Use “show me affordable headphones” against a catalog with known items; confirm the assistant only names retrieved products. Change a product's stock and price, then ask again after the memory refresh or direct data retrieval; verify the answer reflects the database row. For the description generator, provide only confirmed features and confirm that the administrator can edit or discard the model output. For a second brand, deploy a separate database and confirm that brand-specific product names never appear in the first brand's search or assistant results.

\newpage

<!-- A4 PAGE 35 -->
## 4.5 Analysis, trade-offs and interpretation

### Deployment isolation versus shared SaaS hosting

The deployment-per-brand topology is straightforward to explain and audit. Each tenant's database and service credentials form a natural boundary, and brand identity is stored in that deployment's settings. The trade-off is duplicated infrastructure and deployment operations. A company operating many small stores may need automated provisioning, updates, monitoring, backup, and billing. A shared database could reduce operating cost, but it would require tenant identity resolution and tenant scoping on every entity and access path. Those are different architectures and should not be conflated.

### Catalog memory versus vector search

The local lexical map has low setup cost and supports explicit weights and synonym rules. A vector index may handle paraphrase more effectively but adds model download, memory, build-time, and persisted-index lifecycle concerns. The fallback sequence provides resilience, although it should be evaluated against a representative query set. Search relevance is a product quality metric; installation of FAISS alone does not prove relevant results.

### AI generation versus deterministic business logic

The LLM is suitable for composing a concise explanation and first-draft marketing text. Stock reservation, total calculation, coupon validation, role authorization, order persistence, and payment state should remain deterministic backend logic. The design should not ask a language model to decide whether a transaction is valid.

### Operational quality

The code has fallbacks and admin controls, but a production launch needs explicit monitoring, migration/rollback, image hosting, payment provider configuration, and provider-key rotation. Brand configuration alone does not deploy a site; the deployment runbook and resource isolation complete the tenant experience.

\newpage

<!-- A4 PAGE 36 -->
## 4.6 Current limitations

1. **Deployment provisioning is an operator responsibility.** Admin Studio changes store identity within a deployment; it does not provision another production environment automatically.
2. **Single-store schema per deployment.** Product, StoreSetting, and AIProviderConfig records do not carry tenant IDs. This is deliberate for isolated deployment and unsuitable for an unmodified shared-database tenant service.
3. **No shared control plane.** There is no tenant signup/billing/domain-management service in the inspected application.
4. **Redis fallback is not durable.** If Redis is unavailable, the development fallback is process-local. It does not provide multi-worker shared state or restart persistence.
5. **Local vector index.** FAISS files are deployment-local and require a rebuild/invalidation strategy after catalog edits or migrations.
6. **AI-generated copy can be inaccurate.** Staff must review unsupported claims. The description feature currently does not retrieve source product attributes beyond submitted fields.
7. **Model answer quality is unmeasured.** A labeled retrieval set and human-judged response evaluation are not part of the reported snapshot.
8. **External provider dependency.** AI requests need network access, valid credentials, model access, quota, and provider availability.
9. **Currency assumptions.** Indian Rupee formatting is used, but full localized tax, currency precision, and payment policy need deployment-specific implementation.
10. **No load claim.** A local count of 552 products does not establish production capacity or latency.

These limitations do not negate the reusable white-label workflow. They define the line between the implemented store application and a managed multi-tenant platform service.

\newpage

<!-- A4 PAGE 37 -->
# 5. CONCLUSION, FUTURE SCOPE AND LIMITATIONS

## 5.1 Summary and conclusion

The project provides a practical e-commerce application that can be reused for different brands. The same codebase supports brand name and logo settings, a six-token color theme, product and category administration, coupons, guest shopping, customer accounts, orders, SSR storefront pages, an AI shopping assistant, catalog retrieval, and AI-assisted product-description drafting.

The project's multi-tenancy definition is deployment-isolated: each business deploys a separate instance and configures its own database, Redis, media, vector index, secrets, domain, and backups. The administrator then changes the visible brand settings without changing the shared source code. If the operator provisions those resources separately, a failure or data leak in one environment is less likely to cross the deployment boundary. Strong isolation still depends on unique credentials, network rules, and operational discipline.

The AI design combines a fast lexical product map with optional semantic embeddings and FAISS. It uses the catalog to ground customer recommendations and returns live product facts from SQL. A bounded tool agent can also look up stock, categories, FAQs, coupons, and account-specific order information under backend authorization. The admin's product-description feature is a separate generation workflow and leaves final review to staff.

Local observations confirmed 552 products, 19 categories, 73 API operations over 53 paths, six configurable theme roles, a 30-day guest-state TTL, a 30-second catalog-memory TTL, and bounded AI/tool output settings. These values explain the design; they do not claim measured system performance. A larger evaluation should test relevance, factuality, tenant isolation, resilience, and route performance with repeatable fixtures.

\newpage

<!-- A4 PAGE 38 -->
## 5.2 Key practical learning

1. A reusable codebase and a data-isolated deployment are complementary. The source is shared; tenant-owned data and secrets are not.
2. Brand configuration should be represented as validated data and mapped to stable frontend theme variables, rather than scattered hard-coded styles.
3. An AI product recommendation is more trustworthy when the application retrieves real records and verifies price and stock through the database.
4. Lexical search and semantic search solve different matching problems. A fallback should be measured rather than assumed to improve relevance.
5. AI text generation is an assistive draft. A person who owns the product information should approve claims before publication.
6. Prompt rules do not replace authorization. Database access and order ownership must be checked server-side.
7. Temporary guest state needs a real shared Redis service in multi-worker deployment; an in-process fallback is only a local-development convenience.
8. A successful build does not prove tenant isolation, catalog relevance, or transaction correctness. Each needs its own test plan.

## 5.3 Future scope and enhancements

The next development phase should automate independent deployments using a tenant manifest containing a tenant slug, domain, image references, resource identifiers, secret references, region, and feature flags. The provisioning pipeline should create a unique database and Redis service, generate unique secrets, deploy the same application image, run migrations, create the initial admin, and produce a health report. A control plane may keep deployment metadata, but should not casually centralize customer catalog, orders, or authentication data.

Other future work includes provider quota monitoring, configurable brand policy/FAQ records, typed product attributes for safer descriptions, catalog embedding tests, webhook-driven index updates, object storage for uploaded assets, payment provider integration, tax calculations, and automated tenant backup/restore drills.

\newpage

<!-- A4 PAGE 39 -->
## 5.4 Deployment roadmap and isolation acceptance

### Phase 1: reproducible single-store launch

Document environment variables; provision a database; configure Redis; set unique secrets; initialize schema; create an administrator; configure store identity; seed/import products; configure AI; run health and checkout checks. This phase launches one store.

### Phase 2: repeatable brand deployments

Package frontend and backend into versioned deployable artifacts. Add an infrastructure template that creates one isolated database, Redis instance or namespace, object-storage bucket/prefix, and secret set per brand. Run migrations and first-admin creation automatically. Store a versioned manifest per deployment. Add backup and restore commands that target exactly one tenant environment.

### Phase 3: managed fleet operations

Add a control plane for authorized operators to request a new deployment, select region and plan, map a domain, and rotate resources. Keep control-plane credentials separate from store-admin credentials. Collect per-deployment health, version, and usage metrics without collecting unnecessary customer content.

### Acceptance criteria for tenant isolation

- Two test deployments run the same release but have different database URLs and credentials.
- A Product created in deployment A is absent from deployment B's direct SQL queries, search, and AI suggestions.
- Guest cart and wishlist keys created in A are not readable in B.
- A's AI credential, encrypted database row, and logs do not appear in B.
- Upload URLs and vector-index files are scoped to their deployment.
- Restoring A's backup changes A only and cannot overwrite B.
- A deployment with missing secret configuration fails closed instead of sharing a default resource.
- Removing a deployment has a documented export, retention, and deletion procedure.

\newpage

<!-- A4 PAGE 40 -->
## 5.5 Limitations and final conclusion

This project is a single-store application package that can be deployed separately for each business. The application does not itself create a managed tenant fleet. The security claim is therefore conditional: if the deployment process provisions unique data services and credentials, each deployment provides a practical data boundary; if deployments share the same database, Redis, storage, or secrets, the boundary is weakened or lost.

For the report's stated objective, this is a useful model. It avoids adding a shared-tenant query layer before one is required, while allowing different stores to run their own branding, catalog, and AI settings from a common codebase. The next step is to codify resource separation in deployment automation and verify it with two independent test deployments.

The AI path applies the same separation principle. The product catalog and conversational records belong to one deployment. The assistant retrieves from that catalog, and the configured provider receives only the selected prompt context. Product descriptions are generated from submitted fields and remain editable. Production use should add structured attributes, stronger evaluations, retention controls, and regular provider-key rotation.

In conclusion, the project demonstrates how a modern e-commerce workflow, adjustable brand identity, and catalog-grounded AI can be assembled in one maintainable application. Its most important architectural lesson is that white-label configurability enables multiple brands, while infrastructure-per-brand deployment is what secures their data separation.

\newpage

<!-- A4 PAGE 41 -->
# APPENDICES

## Appendix A - Codebase directory structure

```text
Ecommerce-App-main/
├── app/
│   ├── ai/                 # agent, catalog memory, embeddings, key vault, LLM, RAG
│   ├── models/             # SQLAlchemy models
│   ├── routers/             # FastAPI route groups
│   ├── schemas/             # request/response validation
│   ├── scripts/             # admin creation and operational scripts
│   ├── database.py          # DATABASE_URL, engine and session dependency
│   └── main.py              # app creation, router registration, startup
├── frontend/
│   ├── app/routes/           # React Router SSR route modules
│   ├── src/api/              # API client
│   ├── src/components/       # shared storefront/admin components
│   ├── src/context/          # brand context
│   ├── src/lib/              # formatting, theme, SSR helpers
│   ├── src/pages/             # storefront and admin views
│   └── react-router.config.js # SSR switch
├── docs/                     # project documentation and this report
├── scripts/                  # seed and CSV helpers
├── requirements.txt          # Python dependency list
└── frontend/package.json     # JavaScript dependency list
```

### Key files by responsibility

| File | Responsibility |
|---|---|
| `app/main.py` | FastAPI startup, router registration and catalog warm-up |
| `app/database.py` | SQLAlchemy engine and session creation |
| `app/models/models.py` | Product, user, order, settings and AI config tables |
| `app/routers/ai.py` | Chat, provider setup, model listing and descriptions |
| `app/ai/agent.py` | FAQ, RAG fast path and bounded function-call loop |
| `app/ai/catalog_memory.py` | Tokenized in-process catalog search map |
| `app/ai/embeddings.py` | Sentence embeddings, FAISS and keyword fallback |
| `app/ai/rag.py` | Retrieval orchestration and product context formatting |
| `app/routers/brand.py` | Store name and logo persistence/validation |
| `app/routers/theme.py` | Theme token validation and persistence |
| `frontend/src/pages/admin/AdminProducts.jsx` | Product operations and description assistant UI |

\newpage

<!-- A4 PAGE 42 -->
## Appendix B - Main API and workflow map

The exact route list is available from the running service's OpenAPI document. Representative flows are:

```text
Brand settings
GET /api/brand -> admin form loads current name/logo
PUT /api/brand -> validate uploaded data URL -> save store_brand

Theme
GET /api/theme -> return six theme colors
PUT /api/theme -> validate keys and #RRGGBB values -> persist store_theme

AI provider
GET /api/ai/provider-config -> show status without returning secret
GET /api/ai/settings/models -> list Gemini generation-capable models
POST /api/ai/provider-config -> test -> encrypt -> save
DELETE /api/ai/provider-config -> remove saved provider configuration

Shopping assistant
POST /api/ai/chat -> persist session message -> FAQ/RAG/tool agent -> reply + sources

Product authoring
POST /api/ai/generate-description -> role check -> provider call -> draft text
POST /api/products -> validate ProductCreate -> persist product
PUT /api/products/{id} -> update product -> invalidate/refresh retrieval indexes
```

### Simplified assistant pseudocode

```text
function answer(message, history, database, optional_user):
    if known_faq(message):
        return deterministic_faq_answer
    if is_catalog_request(message) and not is_non_catalog_request(message):
        products = lexical_catalog_search(message, top_k=5)
        if products:
            live_rows = load_current_product_rows(products.ids)
            context = format_name_price_stock_description(live_rows)
            return call_llm(context, recent_history, message)
    for iteration in 1..5:
        completion = call_llm_with_tools(message, history, optional_user)
        if completion has no tool call:
            return completion.text
        for tool_call in completion:
            result = execute_authorized_server_tool(tool_call)
            append result to conversation
    return call_llm_for_final_summary(conversation)
```

This pseudocode explains control flow; it does not replace the actual implementation or authorization requirements.

\newpage

<!-- A4 PAGE 43 -->
## Appendix C - Screenshot placeholders

Replace each placeholder with a genuine screenshot. Recommended capture size is at least 1365 x 768 pixels for desktop and 390 x 844 for mobile. Use consistent zoom. Hide credentials, email addresses, customer identifiers, payment details, and browser developer tools. Keep a copy of the original screenshot in a local `docs/screenshots/` directory and reference it with a relative Markdown path.

### Screenshot C1 - Customized storefront

> **[PROJECT SCREENSHOT PLACEHOLDER]** Insert the home page after changing the brand name and accent palette.  
> Suggested file: `docs/screenshots/01-customized-storefront.png`  
> Caption: Independent store identity rendered from database-backed settings.

### Screenshot C2 - Product detail and add-to-cart

> **[PROJECT SCREENSHOT PLACEHOLDER]** Insert a product detail view with price, stock, quantity control, add-to-cart and wishlist actions.  
> Suggested file: `docs/screenshots/02-product-detail.png`  
> Caption: Shopper path from catalog to guest cart.

### Screenshot C3 - Cart and checkout gate

> **[PROJECT SCREENSHOT PLACEHOLDER]** Insert a cart screenshot and the sign-in step before order/address/payment.  
> Suggested file: `docs/screenshots/03-cart-checkout.png`  
> Caption: Guest shopping state and authenticated purchase boundary.

### Screenshot C4 - Admin product entry

> **[PROJECT SCREENSHOT PLACEHOLDER]** Insert the product form before and after AI draft generation.  
> Suggested file: `docs/screenshots/04-product-ai-draft.png`  
> Caption: AI output is editable and requires ordinary product submission.

\newpage

<!-- A4 PAGE 44 -->
## Appendix C - Screenshot placeholders (continued)

### Screenshot C5 - AI assistant with catalog sources

> **[PROJECT SCREENSHOT PLACEHOLDER]** Insert a real shopper prompt and response with one or more product source cards.  
> Suggested file: `docs/screenshots/05-ai-catalog-suggestion.png`  
> Caption: Catalog-retrieved recommendations with current product data.

### Screenshot C6 - Brand settings

> **[PROJECT SCREENSHOT PLACEHOLDER]** Insert the name and logo form. Show the typography-only fallback by capturing one state with no logo.  
> Suggested files: `docs/screenshots/06-brand-settings.png`, `docs/screenshots/07-brand-text-fallback.png`  
> Caption: Each deployment stores its own public identity.

### Screenshot C7 - Theme sliders

> **[PROJECT SCREENSHOT PLACEHOLDER]** Insert the Store Customization controls showing Hue, Saturation, Lightness and preview.  
> Suggested files: `docs/screenshots/08-theme-controls.png`, `docs/screenshots/09-theme-preview.png`  
> Caption: Six configurable theme tokens with persistent preview.

### Screenshot C8 - Admin operations

> **[PROJECT SCREENSHOT PLACEHOLDER]** Insert the dashboard and one representative product/order/coupon management page.  
> Suggested files: `docs/screenshots/10-admin-dashboard.png`, `docs/screenshots/11-admin-operations.png`  
> Caption: Operational workflows available to authorized staff.

### Screenshot C9 - Second deployment isolation

> **[PROJECT SCREENSHOT PLACEHOLDER]** Insert a side-by-side pair of separately deployed brand instances with distinct names/colors. Do not expose infrastructure secrets.  
> Suggested file: `docs/screenshots/12-two-brand-deployments.png`  
> Caption: Same application release, independent branding and data services.

\newpage

<!-- A4 PAGE 45 -->
## Appendix D - Quantitative observation sheet

### Local database snapshot

| Table/entity | Count during inspection | Reporting note |
|---|---:|---|
| Product | 552 | May change as products are seeded or edited |
| Category | 19 | May change with taxonomy |
| User | 3 | Do not include real user identities in a public report |
| Order | 0 | Snapshot had no completed order records |
| Cart row | 0 | Guest carts are Redis-backed when configured |
| Wishlist row | 0 | Guest wishlists are Redis-backed when configured |
| Rating | 1 | Snapshot only |
| Coupon | 2 | Snapshot only |
| SearchHistory | 6 | Snapshot only |
| ChatMessage | 5 | Snapshot only; do not reproduce message text |

### Code and configuration values

| Value | Setting/source | Meaning |
|---|---|---|
| 53 paths / 73 operations | FastAPI OpenAPI snapshot | API inventory at report time |
| 6 theme colors | Theme configuration | Button, accent, header, background, section, card |
| 0-359 degrees | Hue slider | Full hue range in degrees |
| 0-100 percent | Saturation slider | Color intensity control |
| 2-100 percent | Lightness slider | Light/dark color control |
| 900 KB maximum | Logo API validation | Logo payload limit is below 900 KB |
| 30 days | Guest session TTL | Redis cart/wishlist retention |
| 30 seconds | Catalog-memory TTL | In-process text map refresh age |
| 384 dimensions | MiniLM embedding | Vector size documented in embedding module |
| 5 products | RAG fast-path top-k | Initial catalog context size |
| 5 iterations | Agent loop bound | Maximum tool-call loop iterations |
| 3-4 sentences / about 60 words | Product copy prompt | Target generated draft size |

\newpage

<!-- A4 PAGE 46 -->
## Appendix D - Reproducibility and evaluation checklist

### Environment capture

- [ ] Record source commit or release tag and report date.
- [ ] Record Python version, Node version, operating system, CPU and RAM.
- [ ] Record the database engine type, but do not publish connection strings.
- [ ] Record whether Redis is a real service or process-local development fallback.
- [ ] Record whether the embedding model and FAISS index are warm or cold.
- [ ] Record the AI provider and model ID, but never the API key.
- [ ] Record the product/categorization fixture used for relevance evaluation.
- [ ] Record concurrency, request duration, cache state, region, and test duration for load results.

### RAG query set

Create a minimum 30-query pilot set before claiming relevance. Human reviewers should mark relevant product IDs for each query. Include exact product names, category terms, supported synonyms, paraphrases, misspellings, price constraints, availability requests, queries with no matching product, and ambiguous multi-category requests. For each query, record relevant product IDs and expected factual fields. Report Precision@5, Recall@5, MRR, empty-result rate, and manual factuality review. Use a second reviewer for a subset and resolve disagreements.

### Isolation test set

Create two separately provisioned deployment environments with intentionally different product names, brand names, and test users. Exercise browser routes and direct API requests. Inspect database credentials, Redis keys, vector-index paths, uploaded media, provider config rows, logs, and backups. Confirm that operations in A do not alter B and that deleting A does not delete B. This test is the evidence for deployment-isolated tenancy; a visual comparison of logos alone is not.

### Release gate

Block production promotion on failed migrations, exposed secrets, cross-deployment data access, invalid order totals, unsupported AI claims in the evaluation set, lost guest state under the advertised Redis configuration, or an inability to restore a tenant backup.

\newpage

<!-- A4 PAGE 47 -->
## REFERENCES

1. Brainware University, “PBL Report Template,” supplied project document, 17-page A4 PDF, accessed 16 December 2026. Used for report organization: cover, title page, abstract, contents, lists, abbreviations, chapters, results, conclusion, appendices, and references.
2. FastAPI, “Dependencies,” official documentation. Describes dependency injection for shared logic, database sessions, and authorization. [https://fastapi.tiangolo.com/tutorial/dependencies/](https://fastapi.tiangolo.com/tutorial/dependencies/)
3. React Router, “Rendering Strategies,” official documentation. Describes client rendering, server-side rendering, and static prerendering in Framework Mode. [https://reactrouter.com/start/framework/rendering](https://reactrouter.com/start/framework/rendering)
4. Sentence Transformers, “Semantic Search,” official documentation. Describes encoding a corpus and query into vector space and retrieving semantically similar entries. [https://www.sbert.net/examples/sentence_transformer/applications/semantic-search/README.html](https://www.sbert.net/examples/sentence_transformer/applications/semantic-search/README.html)
5. Meta Research, “FAISS: A Library for Efficient Similarity Search and Clustering of Dense Vectors,” official repository. Describes vector indexes and similarity search using L2 or inner product. [https://github.com/facebookresearch/faiss](https://github.com/facebookresearch/faiss)
6. Redis, “Redis Data Types: Hashes,” official documentation. Describes hashes as field/value records and their access operations. [https://redis.io/docs/latest/data-types/hashes/](https://redis.io/docs/latest/data-types/hashes/)
7. Google AI for Developers, “Gemini API Documentation,” official documentation for model access, content generation, and function calling. [https://ai.google.dev/gemini-api/docs](https://ai.google.dev/gemini-api/docs)
8. E-Commerce-AI project source code, `app/ai/agent.py`, `catalog_memory.py`, `embeddings.py`, `rag.py`, `routers/ai.py`, `routers/brand.py`, `routers/theme.py`, and `models/models.py`, local repository inspection, 16 December 2026.
9. E-Commerce-AI project source code, `frontend/src/pages/admin/AdminProducts.jsx`, `AdminBrand.jsx`, `AdminCustomization.jsx`, `AdminAI.jsx`, `frontend/src/lib/store-theme.js`, `frontend/src/context/BrandContext.jsx`, and `frontend/react-router.config.js`, local repository inspection, 16 December 2026.
10. E-Commerce-AI local development database and FastAPI OpenAPI schema, aggregate counts only, inspected 16 December 2026. No personal records or secret values are reproduced.

---

**End of report manuscript.** Replace the student information fields, add the actual screenshots listed in Appendix C, verify the department's exact submission requirements, and regenerate the table of contents/page numbers after exporting to A4 PDF.
