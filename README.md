# Feedback Lab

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
