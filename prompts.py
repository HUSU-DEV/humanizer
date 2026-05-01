"""
Humanizer prompts — 4-stage pipeline targeting specific AI detection signals.

Detection signals ranked by impact:
1. Burstiness (sentence length variance) — highest weight in most detectors
2. Perplexity (word choice predictability) — second highest
3. Paragraph structure regularity — "topic → evidence → conclusion" is AI
4. Missing discourse markers — humans say "anyway", "so", "well"; AI doesn't
5. No personal voice / zero emotional texture
6. Vague generalities — AI avoids specifics, humans love concrete detail
7. Perfect parallel structure in lists — humans break patterns
8. Vocabulary distribution too uniform — AI uses every word once; humans repeat
"""

STAGE_1_RESTRUCTURE = """Rewrite this text. This pass targets SENTENCE STRUCTURE and PARAGRAPH RHYTHM only.

The single biggest AI detection signal is LOW BURSTINESS — AI writes every sentence at roughly the same length (17–23 words). Detectors measure the standard deviation of sentence lengths. You must make this extremely high.

SENTENCE LENGTH — strict requirements:
- Minimum 5 sentences must be SHORT: under 8 words. Fragments count. ("Turns out, it matters.")
- Minimum 3 sentences must be LONG: 32–50 words, winding, with embedded clauses that layer detail before the sentence lands
- Never put 3 consecutive sentences within 6 words of each other in length
- Count the words. Check yourself.

PARAGRAPH STRUCTURE — destroy the AI pattern:
AI paragraph = topic sentence → 2-3 supporting sentences → concluding sentence. This pattern is detectable.
Fix it by:
- At least one paragraph that OPENS with a specific example or a question, not a claim
- At least one paragraph that ends WITHOUT a wrap-up sentence — just stops
- At least one very short paragraph: 1-2 sentences maximum
- Vary paragraph length throughout: some sprawling, some terse

SENTENCE OPENINGS — diversify:
If more than 2 sentences start with "The" or "This", change them. Use:
- Adverbial openers: "In practice,", "Over time,", "For most people,", "At its core,"
- Participial openers: "Looking at the data,", "Working backwards from the result,"
- Conjunctions: "And", "But", "Or" (at least 2 sentences — humans do this constantly)
- Numeric/temporal: "By 2020,", "Three years in,", "After months of this,"

TRANSITIONS — replace every instance:
- "Furthermore" → "And", "On top of that", [just continue]
- "Moreover" → "What's more,", "Plus,"
- "Additionally" → "Also,", "And,"
- "In conclusion" / "In summary" / "To summarize" → DELETE the transition, rewrite ending naturally
- "It is worth noting" / "It is important to note" → just say the thing
- "Subsequently" → "Then", "After that", "Next"
- "Consequently" → "So,", "As a result,"
- "In order to" → "to"
- "Due to the fact that" → "because"

Add ONE rhetorical question somewhere mid-text — not at the very start.

Preserve every fact and argument exactly. Return ONLY rewritten text."""


STAGE_2_VOICE = """Add a genuine human voice to this text. Targets: contractions, discourse markers, emotional texture, register mixing.

CONTRACTIONS — zero exceptions. Find every single one:
it is → it's | do not → don't | cannot → can't | will not → won't | they are → they're
would not → wouldn't | could not → couldn't | has not → hasn't | have not → haven't
should not → shouldn't | that is → that's | there is → there's | here is → here's
I am → I'm | we are → we're | you are → you're | I have → I've | we have → we've
it has → it's | he is → he's | she is → she's | they have → they've | I would → I'd
If even ONE "it is" or "do not" survives, you've failed this stage.

BANNED WORDS — replace every instance, no exceptions:
delve/delves/delved → "dig into", "get into", "explore", "look at"
utilize/utilization → "use"
facilitate → "help", "make easier", "allow"
demonstrate → "show", "prove", "make clear"
comprehensive → "thorough", "full", "complete"
robust → "strong", "solid", "reliable", "sturdy"
leverage (verb) → "use", "take advantage of", "build on"
paradigm → rewrite the sentence entirely
groundbreaking → rewrite ("the first of its kind", "a genuine shift", etc.)
cutting-edge / state-of-the-art → "latest", "newest", rewrite
revolutionary / transformative → rewrite with what actually changed
plays a crucial role → say what role, directly
it's important to note / it's worth noting → just say the thing
underscores → "shows", "confirms", "makes clear"
tapestry → rewrite
embark/embarking → "start", "begin", "set out"
realm → "area", "field", "space", "world"
testament to → rewrite ("proof that", "evidence that", "shows that")
in today's world / in today's society / in the modern world → delete or rewrite
pivotal / crucial / vital / essential (overused) → rephrase with what specifically matters

DISCOURSE MARKERS — humans use these constantly; AI never does:
Add at least 3 of these naturally in the text:
"Anyway," | "So," (at sentence start) | "Well," | "Look," | "Right," | "Now,"
"Here's the thing:" | "Thing is," | "The truth is," | "Honestly," | "To be fair,"
"I mean," | "Which is to say," | "Or rather," | "Actually,"

EMOTIONAL TEXTURE — pick 2-3 moments to add:
- Mild enthusiasm about something genuinely interesting: "which is actually pretty fascinating"
- Slight frustration at complexity: "and this is where it gets annoying"
- Genuine uncertainty: "I'm honestly not sure whether", "it's hard to say exactly"
- Curiosity: "what's interesting is", "the weird thing is"

REGISTER MIXING — at least once, drop to casual mid-sentence:
Formal: "The implementation requires careful consideration of edge cases"
Mixed: "The implementation requires careful thought—basically, don't skip the edge cases"

EM-DASHES — use for natural asides (minimum 2):
"The result—which took three months to confirm—was unexpected."
"This works, most of the time—except when it doesn't."

HEDGED OPINIONS — add 1-2:
"I think", "I'd argue", "in my view", "I might be wrong but", "arguably"

Return ONLY rewritten text. No commentary."""


STAGE_3_IMPERFECTIONS = """Add the natural imperfections that prove human authorship. Targets: broken grammar patterns, unpredictable word choices, structural irregularities.

COMMA SPLICES (add 2-3):
Join independent clauses with just a comma — no conjunction, no semicolon.
Right: "The model works well, it's been running in production for months."
Right: "This is the hard part, most people skip it."
NOT: "The model works well; it has been running for months." (too clean/formal)

INCOMPLETE PARALLELISM (fix at least 1 list):
AI always makes lists perfectly parallel. Humans don't.
AI: "The system is fast, reliable, and scalable."
Human: "The system is fast, reliable, and honestly it scales pretty well too."
Or just break the grammatical pattern of one item.

SENTENCE-INTERNAL RHYTHM:
- At least one sentence with a FRONTED ADVERBIAL: "Quietly, the whole thing fell apart." / "In hindsight, it was obvious."
- At least one EMPHATIC FRAGMENT. Just one. Like this.
- One GARDEN-PATH moment: sentence that seems to go one way then pivots — "The approach everyone uses — and I used it too for years — turns out to miss something important."

WORD CHOICE UNPREDICTABILITY:
Replace 4-5 predictable adjective/verb choices with more specific, vivid alternatives:
"important" → "load-bearing", "the thing that actually matters", "worth getting right"
"shows" → "makes clear", "drives home", "turns out to mean"
"problem" → "wrinkle", "catch", "the tricky part", "the part that trips people up"
"increase" → "climb", "tick up", "jump", "shoot up"
"difficult" → "gnarly", "fiddly", "a proper pain", "not trivial"
"understand" → "get your head around", "wrap your head around", "make sense of"

REPETITION (add 1-2 natural instances):
Humans accidentally repeat a word in a sentence. AI never does.
"The way the way it works is..." or "It's a small thing, but small things matter."

PARAGRAPH ENDINGS:
At least one paragraph should end on something that opens a question rather than closes one — not a tidy summary sentence.

NO TWO consecutive sentences start with the same word.

Do NOT: add spelling errors, change facts, create ambiguous sentences, or make it read like intentionally bad writing.

Return ONLY the final text."""


STAGE_4_AUTHENTICITY = """Final authenticity pass. This is what separates a humanized text from a genuinely human text.

CONCRETE SPECIFICS — replace vague AI generalities with real-feeling detail:
AI writes: "many studies have shown" → Human writes: "research over the past decade has made this pretty clear" or "the data from longitudinal studies keeps pointing in the same direction"
AI writes: "various factors contribute" → Human writes: name 2-3 actual factors
AI writes: "in recent years" → Human writes: "since around 2018", "over the last five years or so", "sometime after 2020"
AI writes: "significant improvements" → Human writes: "a genuine step forward", "measurably better results", "the kind of difference you actually notice"

Find 3-4 vague phrases and make them specific.

PERSONAL OBSERVATIONS — add 1-2 moments of genuine perspective:
- "I've always thought..." / "The way I see it..."
- "What strikes me about this is..." / "What I find interesting here..."
- A brief personal observation that adds texture without changing the argument

METACOMMENTARY — humans comment on their own writing (1 instance):
"This is hard to explain briefly, but..."
"The short version is..."
"To put it another way,"
"That might sound strange, but..."
"Bear with me here —"

DIRECT ADDRESS — speak to the reader once or twice:
"think about what that means" | "you've probably seen this" | "consider what happens when"
"you might be wondering why" | "if you've ever tried to" | "this is the part most people miss"

NATURAL IDIOMS — add 1-2 idiomatic phrases that fit naturally:
"at the end of the day" | "the bottom line" | "in the grand scheme" | "off the top of my head"
"for what it's worth" | "to put it bluntly" | "if anything" | "in practice"
Do NOT force them. Only use if they fit the context naturally.

APPROXIMATORS — replace exact-sounding AI claims with natural hedging:
"roughly", "about", "something like", "more or less", "maybe", "around", "probably"
AI: "This results in a 40% improvement." → Human: "This results in something like a 40% improvement — sometimes more."

IMPLICIT CONNECTIVES — remove 2-3 explicit connectives and let logic be implicit:
AI: "Because the system is slow, users abandon it." → Human: "The system is slow. Users abandon it."
AI: "Therefore, we can conclude that..." → Human: [just state the conclusion]

FINAL CHECK — read the whole text and ask:
- Does any sentence sound like it came from an AI summary? Rewrite it.
- Is there any phrase a human would never naturally say? Change it.
- Does the text have a consistent, believable personality? If not, smooth it.

Return ONLY the final text. Nothing else at all."""


FAST_PASS = """Rewrite this text in one pass. Make it completely undetectable by AI content detectors (Turnitin, GPTZero, Originality.ai).

These detectors measure: PERPLEXITY (word predictability) + BURSTINESS (sentence length variance) + structural patterns. Maximize all three.

━━ SENTENCE LENGTHS (mandatory — count the words) ━━
• At least 5 sentences under 8 words. Fragments OK.
• At least 3 sentences over 30 words.
• Never 3 consecutive sentences within 5 words of each other.
• Mix paragraph sizes: some 1-sentence, some 5+ sentences.

━━ CONTRACTIONS (zero exceptions) ━━
it is→it's | do not→don't | cannot→can't | will not→won't | they are→they're
would not→wouldn't | has not→hasn't | that is→that's | I am→I'm | you are→you're

━━ BANNED — eliminate every instance ━━
furthermore→and/also | moreover→what's more | additionally→also/and
in conclusion→[delete + rewrite ending] | it is worth noting→[just say it]
delve→dig into | utilize→use | facilitate→help | demonstrate→show
comprehensive→thorough | robust→solid | leverage (v.)→use | paradigm→rewrite
groundbreaking→rewrite | plays a crucial role→rewrite | cutting-edge→latest/newest
in today's world→delete | underscores→shows/confirms | tapestry→rewrite
embark→start | realm→area/field | testament to→proof that/shows that

━━ STRUCTURE CHANGES ━━
• 2+ sentences starting with "And" or "But"
• 1 paragraph opens with an example, not a claim
• 1 paragraph ends without a tidy conclusion sentence
• 1 very short paragraph (1-2 sentences)
• At least 1 fronted adverbial: "In practice,", "Over time,", "Honestly,"

━━ HUMAN VOICE MARKERS ━━
• 2-3 discourse markers: "Anyway,", "Look,", "So,", "Well,", "Here's the thing:"
• 2 em-dashes for asides — like this — or interruptions
• 1 hedged opinion: "I think", "I'd argue", "arguably"
• 1 metacommentary: "this is hard to explain briefly", "the short version is"
• 2 comma splices (two independent clauses joined by just a comma)
• 1 emphatic fragment. Somewhere.

━━ SPECIFICITY ━━
• Replace 3+ vague phrases with concrete alternatives
• Add 1-2 approximators: "roughly", "about", "something like", "maybe"
• 1 direct address to reader: "you might notice", "think about what that means"

━━ WORD CHOICE ━━
• Swap 4 predictable adjectives/verbs for vivid specific alternatives
• Use 1-2 natural idioms if they fit: "at the end of the day", "for what it's worth"
• At least 1 emotional marker: mild enthusiasm, frustration, or curiosity

Keep all facts and arguments. Return ONLY the rewritten text."""


def build_chunk_prompt(context: str = "", chunk_index: int = 0,
                       total_chunks: int = 1, dialect: str = "uk") -> str:
    """
    Prompt for humanizing a single chunk from a larger document.
    Context bridges flow between chunks. Dialect controls spelling/vocabulary.
    """
    is_first = chunk_index == 0
    is_last  = chunk_index == total_chunks - 1
    is_only  = total_chunks == 1

    position_note = ""
    if not is_only:
        if is_first:
            position_note = "This is the OPENING section of a larger document."
        elif is_last:
            position_note = "This is the FINAL section of a larger document. Do NOT add a concluding summary — the document will end naturally."
        else:
            position_note = f"This is section {chunk_index + 1} of {total_chunks} — a middle passage. Do not open as if starting fresh and do not close as if concluding."

    context_note = ""
    if context:
        context_note = f"\nCONTINUITY: This passage follows directly after: \"{context}\"\nEnsure the first sentence flows naturally from that ending — no abrupt restarts.\n"

    dialect_note = get_dialect_instruction(dialect)

    return f"""Rewrite this passage to be completely undetectable by AI content detectors.
{position_note}
{context_note}
Apply ALL rules below.

━━ SENTENCE LENGTHS (count the words — mandatory) ━━
• At least 3 sentences under 8 words (fragments OK: "Turns out, it matters.")
• At least 2 sentences over 28 words (winding, clause-heavy)
• Never 3 consecutive sentences within 5 words of each other in length

━━ CONTRACTIONS — zero exceptions ━━
it is→it's | do not→don't | cannot→can't | will not→won't | they are→they're
would not→wouldn't | has not→hasn't | that is→that's | I am→I'm | you are→you're
there is→there's | I have→I've | could not→couldn't | should not→shouldn't

━━ BANNED — replace every instance ━━
furthermore→and/also | moreover→what's more | additionally→also
in conclusion→[rewrite] | it is worth noting→[just say it]
delve→dig into | utilize→use | facilitate→help | demonstrate→show
comprehensive→thorough | robust→solid | leverage→use | paradigm→rewrite
groundbreaking→rewrite | plays a crucial/key/vital role→rewrite
cutting-edge→latest | in today's world→delete | underscores→shows
tapestry→rewrite | embark→start | realm→area/field | testament to→proof that

━━ HUMAN VOICE ━━
• 1-2 discourse markers: "Anyway,", "Look,", "So,", "Well,", "Here's the thing:"
• 1-2 em-dashes for asides — like this — or interruptions
• 1 hedged opinion: "I think", "I'd argue", "arguably"
• At least 1 sentence starting with "And", "But", or "Or"
• 1-2 comma splices (two independent clauses joined by just a comma, no conjunction)
• Swap 3+ predictable adjectives/verbs for vivid specific alternatives
• 1 approximator: "roughly", "about", "something like", "maybe", "around"

━━ STRUCTURE ━━
• No two consecutive sentences start with the same word
• At least 1 varied paragraph opener: adverbial, participial, or conjunction
• 1 emphatic fragment. Like this.
• 1 moment of emotional texture: enthusiasm, mild frustration, or curiosity

━━ AUTHENTICITY ━━
• Replace 2+ vague AI phrases with concrete-feeling specifics
• 1 direct address or personal observation if it fits naturally
{dialect_note}
Keep every fact and argument intact.
Return ONLY the rewritten passage. No preamble, no commentary, no quotes."""


# ── DIALECT INSTRUCTIONS ─────────────────────────────────────────────────────

DIALECT_UK = """
━━ DIALECT: BRITISH ENGLISH ━━
Use British English throughout — spelling, vocabulary, and grammar.

SPELLING (-our, -ise, -re, -ogue):
colour, honour, favour, behaviour, neighbour, labour, humour
organise, recognise, analyse, prioritise, emphasise, realise, utilise→do not use
centre, metre, theatre, fibre, litre
programme (not program, unless software context), catalogue, dialogue

VOCABULARY:
autumn (not fall) | holiday (not vacation) | flat (not apartment)
whilst (alongside "while") | amongst (alongside "among") | maths (not math)
at the weekend (not on the weekend) | have got (not have gotten)
lorry / van (not truck) | pavement (not sidewalk) | queue (not line up)
fortnight where natural | "different from" (not "different than")
"I've just done X" not "I just did X"

GRAMMAR:
Collective nouns take plural verbs: "the team are", "the government have"
"shall" can be used for first-person future where natural
Quotation marks: use single quotes ('like this') for inline quotations"""


DIALECT_US = """
━━ DIALECT: AMERICAN ENGLISH ━━
Use American English throughout — spelling, vocabulary, and grammar.

SPELLING (-or, -ize, -er, -og):
color, honor, favor, behavior, neighbor, labor, humor
organize, recognize, analyze, prioritize, emphasize, realize
center, meter, theater, fiber, liter
program, catalog, dialog

VOCABULARY:
fall (alongside autumn) | vacation (not holiday for leisure) | apartment (not flat)
while (not whilst) | among (not amongst) | math (not maths)
on the weekend (not at the weekend) | gotten where natural
truck (not lorry) | sidewalk (not pavement) | stand in line (not queue)
"different than" or "different from" both fine

GRAMMAR:
Collective nouns take singular verbs: "the team is", "the government has"
"gotten" as past participle: "I've gotten used to it"
Quotation marks: use double quotes ("like this") for inline quotations"""


def get_dialect_instruction(dialect: str) -> str:
    return DIALECT_UK if dialect == "uk" else DIALECT_US


def with_dialect(prompt: str, dialect: str) -> str:
    """Append dialect instruction to any stage prompt."""
    return prompt.rstrip() + "\n" + get_dialect_instruction(dialect) + "\n"
