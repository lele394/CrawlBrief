# Configuration settings for the LLM Site Scanner (need to do scanner)

# LLM model to use
LLM_MODEL = 'gemma3:4b'

# Base URL for crawling
BASE_URLS = [
                'https://cc-fr.eu/gray-scott-school-2026/',
                'https://nextgentriggers.web.cern.ch/cern-steam-academy/'
            ]

# Questions for summarization
QUESTIONS = [
    'What is the main topic of this page?',
    'Extract the most important information related to this event?',
    'Are there any dates or deadlines mentioned?',
    'Who are the key contacts or organizers?',
    'Is there any registration information provided?',
    'What is the registration price, if mentioned?',
    'Summarize any additional relevant details about the event.',
]

# Directives for the LLM to follow when summarizing
DIRECTIVES = """
You MUST:
- Answer each question clearly and concisely
- Use markdown formatting for better readability
- Only include information that is explicitly stated in the text
- If a question cannot be answered from the text, state "Not mentioned"
- Structure your response with clear headings for each question
- Be factual and avoid speculation

For format, use:
# Summary
## [Question summary in a few words]
[Answer, formatted in markdown, prioritizing bullet points where applicable]


Where your answer may use different section. Prioritize clarity and to the point sentences.
"""