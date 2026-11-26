# Psodo Full-stack integrated Report Generation Server

This repository contains the complete Psodo full-stack implementation: a Uvicorn + FastAPI backend integrated with a SvelteKit frontend for secure, local LLM report generation. The Psodo report generation platform is tailored for rehabilitation psychology practices in Australia.

#### Please Note:
This repository is not client facing, it is strictly for Psodo developers and as such, the deployment of this technology should be overseen by a Psodo employee. The production setup is more complex due to HTTPS certifications and local network management, therefore, this repository only includes the core technology and can be run on a single computer for development, testing and marking purposes.


## 1. System Overview

Psodo is designed to run entirely offline in a Dockerised environment. It consists of:

- **Frontend**: Nodejs + SvelteKit + TypeScript + TailwindCSS interface
- **Backend**: FastAPI server managing authentication, report generation and file management
- **LLM Engine**: Ollama
- **Database**: PostgreSQL for structured data
- **Storage**: MinIO object storgae for unstructured data
- **Proxy**: NGINX for https and request routing

## 2. Prerequisites

Ensure that you have the following installed:

- [Docker](https://www.docker.com/get-started)
- [Docker Compose](https://docs.docker.com/compose/)
- [Node.js (v22+)](https://nodejs.org/en/download)
- [Ollama](https://ollama.com/download)

   The current preferred model for this system is GPT-4. For demonstration purposes, it is recommended to use a smaller model such as llama3. Please note, the report output quality scales with the size of the model.

   To download the model, run:
  ```bash
  ollama pull llama3.2:3b

## 3. Hardware Requirements

Psodo relies on GPU acceleration for optimal speed through the Ollama LLM engine. These specifications are based on the llama3 model.

**Minimum specs:**
- CPU: 4 core
- RAM: 8GB
- GPU: 4GB VRAM

## 4. Repository Structure
The Psodo repository is a **monorepo** containing both the frontend and backend, each in its own directory and orchestrated via Docker Compose.

<details>
<summary>Root</summary>
<ul>
  <li><code>docker-compose.yml</code>, <code>docker-compose.test.yml</code> Compose files for dev and test</li>
  <li><code>Dockerfile.backend</code>, <code>frontend/Dockerfile.frontend</code> Build images per app</li>
  <li><code>requirements.txt</code>, <code>pytest.ini</code> Python dependencies and pytest config</li>
  <li><code>template.txt</code>, <code>test_markdown.md</code>, <code>trade_show_files/</code>, <code>example_*</code>, <code>test_generate_report</code> Sample inputs and test script</li>
  <li><code>htmlcov/</code> Contains coverage output</li>
</ul>
</details>

<details>
<summary>Workflows</summary>
<ul>
  <li>Contains the backend and frontend <code>.yml</code> files for CI/CD.</li>
</ul>
</details>

<details>
<summary>Backend (app/)</summary>
<ul>
  <li><code>fonts/</code> Font assets used in report formatting</li>
  <li><code>main/</code> Startup logic</li>
  <li><code>models/</code> Database models</li>
  <li><code>routes/</code> All API endpoints</li>
  <li><code>schemas/</code> Request and response schemas</li>
  <li><code>services/</code> Core logic and helper functions</li>
  <li><code>tests/</code> Unit and integration tests</li>
  <li><code>utils/</code> Small helper functions</li>
</ul>
</details>

<details>
<summary>Frontend (frontend/)</summary>
<ul>
  <li><code>root</code> Contains the Dockerfile, packages, and configurations</li>
  <li><code>src/</code>
    <ul>
      <li><code>hooks.client.ts</code> Handles token expiry</li>
      <li><code>app.html</code>, <code>app.d.ts</code>, <code>app.css</code> Global HTML and CSS</li>
      <li><code>lib/</code>
        <ul>
          <li><code>api/</code> API proxies</li>
          <li><code>components/</code> Shared UI components</li>
          <li><code>helpers/</code> Helper functions</li>
          <li><code>stores/</code> Stores important session variables</li>
          <li><code>types/</code> Type definitions</li>
          <li><code>utils/</code> Small helper functions</li>
        </ul>
      </li>
      <li><code>routes/</code>
        <ul>
          <li><code>(app)/</code>
            <ul>
              <li><code>+layout.svelte</code> Shared visual layout structure</li>
              <li><code>+layout.ts</code> Shared load function</li>
              <li>Contains all pages and their functionality, load and UI styling</li>
            </ul>
          </li>
          <li><code>(public)/</code>
            <ul>
              <li><code>login/</code> Login functionality and UI</li>
              <li><code>+layout.svelte</code> Shared visual layout structure</li>
              <li><code>+page.svelte</code> Splash page</li>
            </ul>
          </li>
        </ul>
      </li>
    </ul>
  </li>
  <li><code>static/</code>
    <ul>
      <li><code>fonts/</code> UI font</li>
      <li><code>icons/</code> UI icons</li>
      <li><code>images/</code> Logos</li>
      <li><code>tinymce/</code> Editor package</li>
    </ul>
  </li>
</ul>
</details>

## 5. Setup and Deployment

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd kairos-full-stack-integrated

2. **Start the server using Docker Compose:**
    ```bash
    docker compose up --build -d


This will take a moment to start all the containers necessary for the full-stack implementation.

3. **Navigate to browser:** http://localhost:3000

4. **To stop the server:**
     ```bash
    docker compose down --volumes

## Using the Product

1. **Test Login Credentials**
   ```bash
   Username: testuser1
   Password: test

2. **Generating the report**
- Select inputs from the main panels
- Navigate to the summary page
- Trigger report download
- Wait for report to generate (report generation time varies across devices)
- Download report output to your local machine
