# Department override

## Department override and complete paths

Start with one structured call, original review, eight BM25 examples from training only, and named legal paths. Reserve tools for exceptions. Extract each target and opinion together. Keep sentiment independent. An input department is a default, not a gold label. Never use a corrected department as input.

1. Shortlist all paths for the supplied department. Show labels alongside IDs. Each path_id identifies one complete (Area, Department, Category, Subcategory) tuple in a versioned dictionary. Resolve all four from that row, never from the subcategory alone.
2. For each issue independently, keep the input department unless the target explicitly contradicts it. If no offered path fits, request expansion rather than picking the nearest wrong path. Search across departments using the target and aliases. Offer the new named paths alongside the original shortlist. Require a supporting quote for an override. Recheck that the quote actually establishes ownership. Never reroute sibling issues automatically.
3. Derive keep or override by comparing resolved and supplied departments. Store both. Missing department means assign from explicit evidence or abstain. A generic “Good” can preserve the supplied owner and positive polarity without inventing a path. Return null path_id and needs_review when unresolved. Activity metadata alone never justifies an override.
4. Measure the copy baseline on issues with both original and adjudicated departments. Report missing inputs separately. Measure override precision (correct changes / proposed changes), recall (correct changes / required changes), harmful changes to correct inputs, abstention rate, and gold path recall before and after expansion. Split by keep versus override and report final exact path plus sentiment. Never count abstentions as successful keeps.

## Synthetic example

Input department: Cafe. Review: “The waiter was lovely but the bed was dirty.” The initial offer includes C1 (Dining, Cafe, Service, Staff). The second issue requests expansion, which adds R2 (Lodging, Rooms, Condition, Cleanliness). The final model output is:

```json
[
  {"issue_id":"a","target":"waiter","opinion":"lovely","evidence":"waiter was lovely","path_id":"C1","sentiment":"positive"},
  {"issue_id":"b","target":"bed","opinion":"dirty","evidence":"bed was dirty","path_id":"R2","sentiment":"negative"}
]
```

Run `python -m unittest test_department` for the policy checks. `department.resolve` is a standalone postprocessor, not an ownership classifier. Pass the exact offered IDs for this issue and the dictionary version used for inference. The caller must verify explicit ownership independently before setting `confirmed_owner`. A substring check alone cannot determine meaning. The public restaurant benchmark has no input department field.
