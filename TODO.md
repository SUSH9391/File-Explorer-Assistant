# TODO

- [x] Inspect existing LLM initialization in `app.py`
- [x] Identify dependency conflict: `langchain-huggingface` vs `langchain-mcp` via `langchain-core`
- [ ] Fix `pyproject.toml` by removing `langchain-huggingface` to unblock `uv sync`
- [ ] Replace LangChain `HuggingFaceEndpoint` usage in `app.py` with HF Inference using `huggingface_hub.InferenceClient` (LLM-only change)
- [ ] Remove any remaining Azure/OpenAI imports/env usage (if present)
- [ ] Update README/env example to HF vars (`HF_TOKEN`, `HF_MODEL`)
- [ ] Test with `uv run streamlit run app.py --server.port 8501`

## Chat runtime fix
- [x] Fix Streamlit runtime error: `unhandled errors in a TaskGroup (1 sub-exception)` by removing `asyncio.run(...)` from request handling and using a safe coroutine runner

- [ ] Improve error reporting with full traceback in UI

