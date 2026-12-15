# Models, tokens and cost

## Model comparison

Each row describes one model in the family. Closed weights are available through hosted services. Open weights can be downloaded under the stated licence.

| Family and example | Owner | Weights | Published context in tokens | Strengths | Official source |
|---|---|---|---:|---|---|
| GPT · GPT-5.4 mini | OpenAI | Closed | 400,000 | Fast responses for high request volumes, adjustable reasoning | [OpenAI](https://developers.openai.com/api/docs/models/gpt-5.4-mini) |
| Claude · Sonnet 5.5 | Anthropic | Closed | 1,000,000 | Long document analysis, image understanding and tool use | [Anthropic](https://platform.claude.com/docs/en/models/overview) |
| Llama · 3.3 70B Instruct | Meta | Open, Llama 3.3 Community License | 128K | Multilingual dialogue and self-hosting | [Meta model card](https://huggingface.co/meta-llama/Llama-3.3-70B-Instruct) |
| Gemini · 3.5 Flash-Lite | Google | Closed | 1,048,576 input | Low-latency extraction from text, images, audio, video and PDFs | [Google](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite) |

Google reports the input cap separately. The other figures are published context windows.

## Token measurements

Measured with tiktoken 0.14.0 and o200k_base. Other tokenizers may give different counts.
Words are whitespace-separated units, including for JSON. Words per token = words / tokens.
Each fit test counts the sample alone. In a chat, also allow space for instructions, history and the reply.

| Text | Words | Tokens | Words per token | Fits 8,192 | Fits 128,000 |
|---|---:|---:|---:|---|---|
| English sentence | 9 | 10 | 0.900 | Yes | Yes |
| English paragraph | 49 | 54 | 0.907 | Yes | Yes |
| English page | 299 | 331 | 0.903 | Yes | Yes |
| JSON | 9 | 26 | 0.346 | Yes | Yes |
| Tamil sentence | 5 | 11 | 0.455 | Yes | Yes |

## Monthly cost estimate

1,000 chats/day × 30 days = 30,000 chats. Each chat uses 1,500 input tokens and 400 output tokens.

| Usage | Monthly tokens | USD per million | Monthly cost |
|---|---:|---:|---:|
| Input | 45,000,000 | $0.75 | $33.75 |
| Output | 12,000,000 | $4.50 | $54.00 |
| Total | 57,000,000 | | **$87.75** |

Cost = (input tokens × input price + output tokens × output price) / 1,000,000.

**$0.002925 per chat · $2.93 per day · $87.75 per 30 days**

This estimate uses standard uncached text pricing and excludes tools, hosting and taxes. [OpenAI GPT-5.4 mini pricing](https://developers.openai.com/api/docs/models/gpt-5.4-mini)

## Recommendations

1. Choose **GPT-5.4 mini** for a public support bot handling frequent order and account questions.
2. Its fast responses suit live chat, and the estimated token cost is $87.75 for this workload.
3. Use tool calls to retrieve current order details and route unresolved cases to a person.
4. Choose **Llama 3.3 70B Instruct** for a private on-premises assistant that answers questions about internal documents.
5. Its downloadable weights allow local processing. Budget for GPU memory and test response times under concurrent use.

## Exact texts used for token counting

### English sentence

Can I change the delivery address for my order?

### English paragraph

A customer opens a support chat because a parcel has not arrived. The assistant asks for the order number, checks the latest tracking update and explains the expected delivery date. If the parcel is overdue, the assistant offers to connect the customer with a member of the support team.

### English page

A customer opens a support chat because a parcel has not arrived. The assistant asks for the order number, checks the latest tracking update and explains the expected delivery date. If the parcel is overdue, the assistant offers to connect the customer with a member of the support team.

Before the assistant retrieves a record, the application checks that the customer has signed in and owns the order. The assistant receives only the information needed to answer the question. For example, a delivery estimate usually requires the current shipment status and the latest scan time. It rarely requires the full payment history.

Suppose the tracking system shows that a package reached a sorting centre yesterday. The assistant can describe that event and give the delivery range supplied by the carrier. If the carrier has supplied no estimate, the assistant should say so. An invented arrival date can cause someone to wait at home unnecessarily.

A useful handoff gives the human agent a short summary of the problem, the checks already completed and any promise made to the customer. The customer can then continue the conversation without repeating every detail. The agent can inspect the original tracking record before deciding whether to arrange a replacement.

The support team can evaluate the assistant by reviewing a sample of completed chats each week. Reviewers should check factual accuracy, the clarity of each next step and whether the assistant offered help at the right moment. They should include cases written in several languages and cases where the customer changed the subject.

Finally, the team should compare response time and cost with the number of issues resolved. A short answer saves tokens, but a confusing answer may cause another contact. Measuring the entire conversation gives a better picture of the service customers actually receive.


### JSON

{"order_id": 1042, "status": "in transit", "items": 3, "paid": true}

### Tamil sentence

எனது ஆர்டர் எப்போது வந்து சேரும்?
