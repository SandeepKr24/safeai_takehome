# Claim Checker

Reviews an AI-generated support response against the reference policy, 
checking each claim to determine whether it is supported or not, 
and assigns an overall verdict of `supported`, `partial`, or `not_supported`.

## Run the tests

```
pip install -r requirements.txt
python -m pytest
```
Expected: `2 passed, 3 xfailed`

## Run the checker

```
python check.py policy.txt "Refunds are processed within 5-7 business days. You can also choose store credit instead of a refund."
```

Output (trimmed):

```json
{
  "claims": [
    {"claim": "Refunds are processed within 5-7 business days.", "verdict": "supported", "score": 1.0, ...},
    {"claim": "You can also choose store credit instead of a refund.", "verdict": "not_supported", "score": 0.1667, ...}
  ],
  "overall_verdict": "partial"
}
```

## How it works

1. Splits the reference policy and AI-generated answer into individual sentences, treating each answer sentence as a separate claim.
2. Matches each claim to the reference sentence with the highest word overlap, using lowercase text, stopword removal, and basic plural stripping.
3. Marks a claim as `supported` only when the word overlap exceeds 0.5 and all numbers in the claim also appear in the matched reference sentence.
4. Shows the matched reference sentence and overlap score for every claim, making each verdict easy to understand and verify.

No LLM or API calls. Standard library only; pytest for tests.

## Test cases

`cases.json` contains three manually written test cases: one where all claims are supported, 
one with invented information (a free label and a discount), 
and one where a mix of supported and unsupported claims produces a partial verdict.

An additional test checks that the claim "Electronics can be returned within 30 days" is rejected because the actual policy allows only 15 days.

## Where it gets it wrong

### Known Limitations (Expected Failures)

The following tests are marked as `xfail` because they expose known limitations in the current implementation. 
They are expected to fail.

| Answer Claim | Current Result | Expected Result | Issue |
|---|---|---|---|
| Original shipping charges are refunded. | `supported` | `not_supported` | Fails to detect negation (e.g. "not"). |
| Sale items can be returned within 30 days of delivery. | `supported` | `not_supported` | Matches the general return policy but misses the exception for sale items. |
| Damaged items must be reported within 48 days of delivery. | `supported` | `not_supported` | Checks numerical values but does not distinguish between units (hours vs. days). |

Another known limitation is that "within 5 business days" is marked as supported because the number `5` appears in the reference range "5-7".

**Key takeaway:** Word overlap measures how closely two sentences are related in terms of topic, 
but it does not capture their meaning. 
This means the current approach can miss negation, policy exceptions, and differences in units.

## How I built it

I used Codex for a back-and-forth conversation. Two major aspects I had it change:

- **Its first plan hardcoded rules for this policy** (e.g. flag "store credit").
  That would pass the specific tests I added, but it wouldn't work reliably with other documents. 
  I wanted to create a general-purpose tool that can be applied to any reference text, 
  not something tailored only to my examples.
- **It tuned stopwords to pass a test.** 
  It initially added "go" and "back" to the stopword list to push case 1 above the threshold. 
  I asked it to remove those and use plural stripping instead, 
  since the actual issue was that words like "refund" and "refunds" weren't being treated as a match.

Codex couldn't run pytest in its environment, so I ran the tests locally to make sure everything worked as expected.

## What I'd change

Replace the word-overlap approach with a lightweight, open-source Natural Language Inference (NLI) model 
that can classify statements as entailment, contradiction, or neutral. 
This would help catch issues like negation and policy exceptions, 
while introducing a contradicts verdict to distinguish claims that 
directly conflict with the reference from those that simply aren't mentioned.