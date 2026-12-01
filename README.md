# ✨ Smart Summarizer — Multilingual Text, PDF, Code, Image & Topic AI Summarizer

An interactive **Streamlit** web application that summarizes **Text**, **PDF Documents**, **Source Code**, **Images**, and **Web Topics** with **Long Summary**, **Short Summary**, **Main Important Points**, **Audio Narration**, **Flowcharts / Reference Images**, **Related Web Sources**, and **Token-Based Persistent Chat History**.

---

## 🚀 Key Features

| Mode | Model / Engine | Capabilities |
| :--- | :--- | :--- |
| **📝 Text Summary** | `facebook/bart-large-cnn` | Multi-paragraph & multi-topic chunked summarization, auto language detection & translation across 100+ languages |
| **📄 PDF Document Summary** | `Qwen/Qwen2.5-7B-Instruct` | Extracts text across all PDF pages (`PyPDF2`) and generates Long Summary, Short Summary & Key Points |
| **💻 Code Summary** | `Qwen/Qwen2.5-Coder-7B-Instruct` | Summarizes pasted snippets or uploaded source files (`.py`, `.js`, `.ts`, `.java`, `.cpp`, `.go`, `.rs`, etc.) |
| **🖼️ Image Summary** | `Qwen/Qwen2.5-VL-7B-Instruct` | Analyzes uploaded images (`.png`, `.jpg`, `.jpeg`, `.webp`) and summarizes objects, text & context |
| **🔎 Topic Summary** | `Qwen/Qwen2.5-7B-Instruct` + `black-forest-labs/FLUX.1-dev` | Researches any topic via web search, generates a Graphviz flowchart + FLUX.1-dev reference visual |
| **🔊 Audio Summary** | `gTTS` & `facebook/mms-tts` | Generates clear audio summaries in both English and the selected/detected output language |
| **🔗 Related Web Sources** | DuckDuckGo Search (`ddgs`) | Displays clickable reference links across all topics present in the summary |
| **🔑 User Token & History** | `user_histories.json` | Generate a personal token (`SUM-XXXXXXXX`) to save and reload your previous summaries anytime |

---

## 📸 Output Screenshots

### 1. Home UI & Glossy Glassmorphic Frontend
![Smart Summarizer Home UI](screenshots/ui_home.jpg)

### 2. Live Animated Execution Pipeline
![Live Execution Pipeline](screenshots/execution_pipeline.jpg)

### 3. Justified Pointwise Summary Output
![Summary Output](screenshots/summary_output.jpg)

### 4. Dual-Language Audio Summary & Related Web Sources
![Audio and Web Sources](screenshots/audio_and_sources.jpg)

---

## 🛠️ Tech Stack & Requirements

All Python dependencies are listed in [`requirements.txt`](requirements.txt):

- `streamlit`
- `txtai`
- `transformers`, `torch`, `accelerate`, `diffusers`, `huggingface-hub`
- `PyPDF2`
- `googletrans==4.0.2`, `deep-translator`, `langdetect`
- `gtts`, `scipy`, `numpy`
- `ddgs`, `Pillow`

---

## ⚙️ Installation & Running Locally

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Shafaisalnawazkhan/smart-summarizer.git
   cd smart-summarizer
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. *(Optional)* **Set a Hugging Face Token** in your environment for fast Cloud Inference API execution (`Qwen2.5`, `FLUX.1-dev`, `bart-large-cnn`):
   ```bash
   # PowerShell (Windows)
   $env:HF_TOKEN="hf_your_token_here"

   # Linux / macOS
   export HF_TOKEN="hf_your_token_here"
   ```

4. **Run the application:**
   ```bash
   streamlit run app1.py
   ```
   Open `http://localhost:8501` in your browser.

---

## 🔑 Using Personal History Tokens

1. Click **🔑 Generate New Token** in the left sidebar to create a unique token (e.g., `SUM-1848B3F6`).
2. Save your token — all summaries you generate are stored under that token.
3. Whenever you return, paste your token into **Enter Token to Load History** and click **🔓 Load History** to access your previous summaries.
