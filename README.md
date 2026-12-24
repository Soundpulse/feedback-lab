# Feedback Lab

**[Start here: Python LLM experiments](LLM_BASELINE.md)**. Tested prompts, outcomes, negative results and a local experiment sequence. Run `python verify_llm.py` to rescore the saved public predictions.

**[Copy the Python implementation guide into GPT](PYTHON_GUIDE.md)** if you already have a working environment. This is the additive functions only route. The notebook prompt below is separate.

**[Copy the JupyterLab prompt](START_HERE.md)** for an inference only experiment. It specifies inputs, expected outputs, public results and untested assumptions. No fine tuning.

[Department override](DEPARTMENT.md) includes a runnable validation example. [Benchmark notes](FINDINGS.md) explain why the first pass uses one call and when to test escalation.

## Offline attribution Sankey

Use Python 3.10 or newer in a virtual environment named `.venv`. Activate it first.

```sh
python -m pip install -r requirements.txt
python -m unittest test_sankey
python sankey.py synthetic.csv
python sankey.py local/reviews.csv --out local/real
```

Open `local/audit/sankey.html` for the synthetic demo or `local/real/sankey.html` for your own CSV. Plotly is embedded. Keep reports local. `audit.json` contains full path counts and per pattern label distributions, ties, top share and Shannon entropy in bits. Zero entropy means one observed label, not necessarily reliable attribution. Check sample size.

Match the UTF8 headers in [synthetic.csv](synthetic.csv). Supply one row per annotation. Repeated annotations count repeatedly. Use unique label IDs for ambiguous names. Blank activity fields and null, none, n/a, nan or [] mean missing. The chart counts activity presence, not venue names. Use `--phrases local/phrases.txt` to replace the default generic list with one phrase per line. Matching is normalized and exact. Hover percentages are conditional on the immediate source node. After flows merge, consult the JSON for the original pattern. This is a diagnostic, not a production routing rule.

## Retrieval benchmark

Retrieve eight labeled reviews with BM25, then ask Qwen for distinct category and sentiment pairs. No gradient updates in this configuration. Start with [the exact restaurant prompt](prompts/restaurant.txt), [request builder](classify.py) and [findings](FINDINGS.md).

## Run locally

Python 3.10 or newer, standard library only. Run from this directory.

```sh
python verify.py
python source_route.py
python prepare.py
python classify.py "Excellent sushi but rude staff"
```

The first two commands work offline. Preparation downloads training data from [NUSTM ACOS](https://github.com/NUSTM/ACOS). The last command prints the actual JSON request including demonstrations. Do not log sensitive prompts. For inference, start an OpenAI compatible model server supporting strict JSON Schema. Default: localhost port 8000. Set CHAT_URL to the full chat completions endpoint, MODEL to its model ID, and optionally API_KEY. Only send approved data to a trusted endpoint.

```sh
python classify.py "Excellent sushi but rude staff" --live
python verify.py --live
```

The last command also fetches upstream test data and makes one call per review. The run used RadixArk/Qwen3.8-Flash-Next-NVFP4, thinking disabled, temperature 0, output budget 192. Reruns may differ. scores.json contains label pairs only, not raw comments. Each entry is [gold, prediction].

## Change the domain

Pass `--bank local/bank.json` with this structure. The program appends category names to the instructions. Replace the English tokenizer before using languages without whitespace boundaries.

```json
{"inst":"Extract distinct category and sentiment pairs.","cats":["FOOD#QUALITY"],"train":[["Nice soup",["FOOD#QUALITY:positive"]]]}
```

Use [source_route.py](source_route.py) before retrieval for generic replies. For free comment boxes, pass optional activity and venue fields as context only. A visit is not proof of attribution, even for a single venue. Blank fields add no candidate. Use explicit text to resolve which activity was evaluated. If unresolved, retain the original rating and sentiment without inventing a department or a subcategory. Keep generic replies out of the example bank. Explicit complaints can concern a different team. Split evaluation by original review and check performance by source.

[Prompt archive](prompts/) includes extraction, mapping, adjudication and routing variants. Files with alternatives contain separate prompts, not one message. [Hierarchy](prompts/hierarchy.txt) and source routing are proposed extensions, not part of the restaurant score. Never commit workplace data or credentials.
