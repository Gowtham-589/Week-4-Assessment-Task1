import json
import math
from pathlib import Path

import tiktoken

PRICE_IN = 0.75
PRICE_OUT = 4.50
CHATS_PER_DAY = 1_000
DAYS = 30
INPUT_TOKENS = 1_500
OUTPUT_TOKENS = 400

COMPARISON = """# Models, tokens and cost

## Model comparison

Each row describes one model in the family. Closed weights are available through hosted services. Open weights can be downloaded under the stated licence.

| Family and example | Owner | Weights | Published context in tokens | Strengths | Official source |
|---|---|---|---:|---|---|
| GPT · GPT-5.4 mini | OpenAI | Closed | 400,000 | Fast responses for high request volumes, adjustable reasoning | [OpenAI](https://developers.openai.com/api/docs/models/gpt-5.4-mini) |
| Claude · Sonnet 5.5 | Anthropic | Closed | 1,000,000 | Long document analysis, image understanding and tool use | [Anthropic](https://platform.claude.com/docs/en/models/overview) |
| Llama · 3.3 70B Instruct | Meta | Open, Llama 3.3 Community License | 128K | Multilingual dialogue and self-hosting | [Meta model card](https://huggingface.co/meta-llama/Llama-3.3-70B-Instruct) |
| Gemini · 3.5 Flash-Lite | Google | Closed | 1,048,576 input | Low-latency extraction from text, images, audio, video and PDFs | [Google](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite) |

Google reports the input cap separately. The other figures are published context windows."""

PARAGRAPH = """A customer opens a support chat because a parcel has not arrived. The assistant asks for the order number, checks the latest tracking update and explains the expected delivery date. If the parcel is overdue, the assistant offers to connect the customer with a member of the support team."""

PAGE = PARAGRAPH + """

Before the assistant retrieves a record, the application checks that the customer has signed in and owns the order. The assistant receives only the information needed to answer the question. For example, a delivery estimate usually requires the current shipment status and the latest scan time. It rarely requires the full payment history.

Suppose the tracking system shows that a package reached a sorting centre yesterday. The assistant can describe that event and give the delivery range supplied by the carrier. If the carrier has supplied no estimate, the assistant should say so. An invented arrival date can cause someone to wait at home unnecessarily.

A useful handoff gives the human agent a short summary of the problem, the checks already completed and any promise made to the customer. The customer can then continue the conversation without repeating every detail. The agent can inspect the original tracking record before deciding whether to arrange a replacement.

The support team can evaluate the assistant by reviewing a sample of completed chats each week. Reviewers should check factual accuracy, the clarity of each next step and whether the assistant offered help at the right moment. They should include cases written in several languages and cases where the customer changed the subject.

Finally, the team should compare response time and cost with the number of issues resolved. A short answer saves tokens, but a confusing answer may cause another contact. Measuring the entire conversation gives a better picture of the service customers actually receive."""

SAMPLES = {
    "English sentence": "Can I change the delivery address for my order?",
    "English paragraph": PARAGRAPH,
    "English page": PAGE,
    "JSON": json.dumps({"order_id": 1042, "status": "in transit", "items": 3, "paid": True}),
    "Tamil sentence": "எனது ஆர்டர் எப்போது வந்து சேரும்?",
}


def estimate_cost(input_tokens, output_tokens, price_in, price_out):
    """Return USD using separate input and output prices per million tokens."""
    if any(type(n) is not int or n < 0 for n in (input_tokens, output_tokens)):
        raise ValueError("Token counts must be nonnegative integers.")
    if any(not math.isfinite(p) or p < 0 for p in (price_in, price_out)):
        raise ValueError("Prices must be finite and nonnegative.")
    return (input_tokens * price_in + output_tokens * price_out) / 1_000_000


def token_table():
    encoder = tiktoken.get_encoding("o200k_base")
    lines = [
        "## Token measurements",
        "",
        f"Measured with tiktoken {tiktoken.__version__} and o200k_base. Other tokenizers may give different counts.",
        "Words are whitespace-separated units, including for JSON. Words per token = words / tokens.",
        "Each fit test counts the sample alone. In a chat, also allow space for instructions, history and the reply.",
        "",
        "| Text | Words | Tokens | Words per token | Fits 8,192 | Fits 128,000 |",
        "|---|---:|---:|---:|---|---|",
    ]
    for name, sample in SAMPLES.items():
        words = len(sample.split())
        tokens = len(encoder.encode(sample))
        small = "Yes" if tokens <= 8192 else "No"
        large = "Yes" if tokens <= 128000 else "No"
        lines.append(f"| {name} | {words} | {tokens} | {words / tokens:.3f} | {small} | {large} |")
    return "\n".join(lines)


def cost_table():
    chats = CHATS_PER_DAY * DAYS
    inputs = chats * INPUT_TOKENS
    outputs = chats * OUTPUT_TOKENS
    per_chat = estimate_cost(INPUT_TOKENS, OUTPUT_TOKENS, PRICE_IN, PRICE_OUT)
    monthly = estimate_cost(inputs, outputs, PRICE_IN, PRICE_OUT)
    return f"""## Monthly cost estimate

{CHATS_PER_DAY:,} chats/day × {DAYS} days = {chats:,} chats. Each chat uses {INPUT_TOKENS:,} input tokens and {OUTPUT_TOKENS:,} output tokens.

| Usage | Monthly tokens | USD per million | Monthly cost |
|---|---:|---:|---:|
| Input | {inputs:,} | ${PRICE_IN:.2f} | ${estimate_cost(inputs, 0, PRICE_IN, PRICE_OUT):.2f} |
| Output | {outputs:,} | ${PRICE_OUT:.2f} | ${estimate_cost(0, outputs, PRICE_IN, PRICE_OUT):.2f} |
| Total | {inputs + outputs:,} | | **${monthly:.2f}** |

Cost = (input tokens × input price + output tokens × output price) / 1,000,000.

**${per_chat:.6f} per chat · ${per_chat * CHATS_PER_DAY:.2f} per day · ${monthly:.2f} per {DAYS} days**

This estimate uses standard uncached text pricing and excludes tools, hosting and taxes. [OpenAI GPT-5.4 mini pricing](https://developers.openai.com/api/docs/models/gpt-5.4-mini)"""


def main():
    recommendations = f"""## Recommendations

1. Choose **GPT-5.4 mini** for a public support bot handling frequent order and account questions.
2. Its fast responses suit live chat, and the estimated token cost is ${cost_per_month():.2f} for this workload.
3. Use tool calls to retrieve current order details and route unresolved cases to a person.
4. Choose **Llama 3.3 70B Instruct** for a private on-premises assistant that answers questions about internal documents.
5. Its downloadable weights allow local processing. Budget for GPU memory and test response times under concurrent use."""
    samples = ["## Exact texts used for token counting"]
    for name, sample in SAMPLES.items():
        samples.append(f"### {name}\n\n{sample}")
    report = "\n\n".join([COMPARISON, token_table(), cost_table(), recommendations, *samples])
    output = Path(__file__).with_name("Assessment Task1 - Report.md")
    output.write_text(report + "\n", encoding="utf-8")
    print(report.split("## Exact texts")[0])
    print(f"Saved {output}")


def cost_per_month():
    chats = CHATS_PER_DAY * DAYS
    return estimate_cost(INPUT_TOKENS * chats, OUTPUT_TOKENS * chats, PRICE_IN, PRICE_OUT)


if __name__ == "__main__":
    main()
