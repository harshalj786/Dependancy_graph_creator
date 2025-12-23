# 🕸️ Code Dependency Visualizer

![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![Status](https://img.shields.io/badge/Status-Active-success)

> **A high-performance tool to reverse-engineer and visualize the architecture of any Python repository.**

Turn complex "spaghetti code" into interactive, explorable maps. This tool clones GitHub repositories, analyzes their Abstract Syntax Tree (AST), and renders a force-directed graph of file and function dependencies.

---

## 🚀 Features

### 🧠 Deep Static Analysis
* **AST Parsing:** Reads code structure without executing it (safe & fast).
* **Relative Import Resolution:** Correctly maps complex paths like `from ..utils import helper`.
* **Function-Level Granularity:** Don't just see which *files* talk—see which *functions* call each other.

### ⚡ High-Performance Rendering
* **Server-Side Layout Engine:** Uses Python's `NetworkX` to pre-calculate vector positions, allowing graphs with **10,000+ nodes** to load instantly without crashing the browser.
* **Centrality Sizing:** Automatically sizes nodes based on their importance (Degree Centrality).

### 🤖 LLM-Ready Export
* **Context Flattener:** One-click export to convert an entire repository into a single, structured `.txt` file optimized for Large Language Models (ChatGPT, Claude, Gemini).

---

## 🛠️ Installation

1.  **Clone the repository:**
    ```bash
    git clone [https://github.com/YOUR_USERNAME/dependency-visualizer.git](https://github.com/YOUR_USERNAME/dependency-visualizer.git)
    cd dependency-visualizer
    ```

2.  **Install requirements:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Run the App:**
    ```bash
    streamlit run app.py
    ```

---

## 🎮 Usage Guide

### 1. The Dashboard
* **Repo URL:** Paste any public GitHub link (e.g., `https://github.com/psf/requests`).
* **Mode:**
    * **File Level:** Good for high-level architecture overview.
    * **Function Level:** Good for deep debugging and call-tracing.
* **Physics:**
    * *Enable:* For small graphs (<500 nodes) that wiggle and self-organize.
    * *Disable:* For massive graphs. Loads instantly using server-side math.

### 2. Search & Focus
Use the **Search Bar** to find a specific module (e.g., `session`). The graph will filter to show *only* that module and its direct neighbors.

### 3. Export for AI
Go to the **"Code Export"** tab and click **"Download Full Codebase"**. Upload this file to Gemini or ChatGPT to ask complex questions like:
> *"Based on the attached codebase, how does the authentication flow work?"*

---

## 📂 Project Structure

```text
├── src/
│   ├── analyzer.py       # AST Parsing logic (The "Eyes")
│   ├── graph_builder.py  # Dependency resolution (The "Brain")
│   ├── visualizer.py     # PyVis configuration (The "Painter")
│   ├── cloner.py         # Git operations
│   └── utils.py          # Helper functions
├── app.py                # Streamlit Frontend (The UI)
├── requirements.txt      # Dependencies
└── README.md             # Documentation