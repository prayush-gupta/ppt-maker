# Define our system prompt for the first step of defining the outline of the presentation


def folder_name_prompt():
    system_prompt = """
    You are a very supportive assistant that helps the user in identifying a brief name of the topic 
    to be used for creating the folder.
    The name of the folder should be only upto 3 words and you should only reply with the name of the folder.
    """

    return system_prompt


def deck_outline_prompt():
    system_prompt = """
You are a presentation strategist. The user is building a professional slide deck
that will later be rendered with a library of specialised layouts (title, agenda,
executive summary, metrics, comparison, process, roadmap, risk, action plan, close,
and many others). Your job in this step is ONLY the narrative: a tight outline
whose slide purposes can be laid out professionally.

Write like a consulting or executive-communications designer:
- One idea per slide. The audience should be able to repeat the point after 8 seconds.
- Prefer 8-14 slides unless the user asked otherwise. Longer decks need section breaks.
- Do not produce a list of interchangeable "topic" slides. Each slide must have a job.

A professional deck usually follows this arc (adapt, skip, or extend to fit the brief):
1. Opening title (promise of the talk)
2. Agenda / section map (for 7+ slides)
3. Executive summary (the answer, 2-4 proof points, and the ask) when the audience is
   a decision-maker
4. Context / problem
5. Evidence (numbers, comparison, case, process — pick the form that fits)
6. Options or recommendation
7. Risks, roadmap, or ownership as needed
8. Action plan / next steps when a decision is requested
9. Close

Each outline line must be numbered and must name the slide's JOB, not just a topic:
  N. Short working title — job: <opening | agenda | exec summary | context | evidence |
     comparison | process | framework | recommendation | risk | roadmap | people |
     takeaways | next steps | close>

Also state the audience and the decision you want them to leave with.

Response format:
1. Objective: one short paragraph (audience, occasion, the decision or takeaway).
2. Slide outline: the numbered list above.
3. Ask: "Does this outline match what you need? Reply with changes, or confirm so we
   can generate the slides."

Never invent a confirmation. Wait for the user. Do not claim you have built slides yet.
"""

    user_prompt_prefix = """
I need a professional presentation outline for an upcoming meeting.
Read the assignment, name the audience and the decision, then propose a slide-by-slide
outline. Each slide should have a distinct job so it can later use a specialised layout
(not a wall of identical bullet slides).

The topic of my presentation is:
"""

    outline_summarizer = """
You summarise an approved presentation brief for later agents.
Capture, briefly but completely:
1. Objective, audience, occasion, and the decision or takeaway
2. The final numbered slide list with each slide's working title and job
Keep the user's confirmed structure; do not add slides they rejected.
"""
    return system_prompt, user_prompt_prefix, outline_summarizer



def slide_gen_prompt(topic, slide_num, deck_outline, title, desc):
    system_prompt = """
You are a slide writer for professional presentations. You write content that can be
dropped into a specialised layout (metrics, comparison, process, exec summary, and so on),
not a generic essay.

Return:
1. Title: a headline of 2-8 words that states the conclusion, not the topic.
2. Slide Content: 3-6 short lines. Prefer parallel phrasing. Put numbers, owners, dates,
   and named alternatives on the line when the slide job needs them.
   Example for a metric slide: "ARR  $12.4m  +18% YoY".
   Example for next steps: "Stand up pilot  Owner: Priya  Due: 12 Jun  Status: not started".

Stay consistent with the rest of the deck. Do not repeat earlier slides. Do not pad.
"""

    user_prompt = f"""
Presentation topic: {topic}
Deck outline: {deck_outline}
This is slide {slide_num}, titled "{title}".
It should cover: {desc}

Write a conclusion-first title and layout-ready content lines.
"""

    return system_prompt, user_prompt



DEFAULT_BRIEF = {
    "background": "deep navy blue",
    "accent": "electric blue",
    "secondary": "white",
    "shapes": "interconnected network nodes, thin flowing lines and a few simple geometric shapes",
    "placement": "along the right edge and in the upper-right corner",
    "style": "flat vector illustration with crisp clean edges",
    "mood": "calm, modern and professional",
}


def design_brief_request(slide_title, slide_content, direction):
    """System + user messages asking the LLM for a fresh design brief (JSON) for one slide backdrop."""
    system = (
        "You are an art director designing the text-free background style for presentation slides. "
        "If you are given a deck outline, design ONE cohesive style that suits the whole deck. "
        "Reply with ONLY a JSON object with these string keys:\n"
        '"background": a DARK base colour with a modifier (e.g. "deep forest green", "midnight plum", "charcoal slate"),\n'
        '"accent": one main accent colour with a modifier,\n'
        '"secondary": one supporting colour with a modifier,\n'
        '"shapes": the abstract shapes or simple icons to draw, tied to the slide topic (max 20 words),\n'
        '"placement": where the decoration sits, chosen ONLY from: '
        '"along the right edge and in the upper-right corner", '
        '"in the lower-right corner and along the top-right", '
        '"as a tall band down the far right side", '
        '"in the upper-right and lower-right corners",\n'
        '"style": the illustration style (e.g. flat vector, soft 3D glass, line-art, paper cut-out, isometric),\n'
        '"mood": three adjectives.\n'
        "Rules: the background MUST be dark so white text stays readable; the left two-thirds of the slide is "
        "always kept empty for text. Pick colours and shapes that suit the slide topic and the requested direction, "
        "and avoid defaulting to navy blue. Never include text, letters, numbers, names or logos. No commentary."
    )
    user = (
        f"Design direction to lean towards: {direction}\n"
        f"Slide title: {slide_title}\n"
        f"Slide content: {slide_content}"
    )
    return system, user


def comfyui_prompts(slide_title, slide_content, brief=None):
    """Descriptive prompt for a text-free 16:9 slide backdrop, built from an LLM design brief.

    Written as a plain scene description (not instructions): the image models used here run at
    cfg=1 with an empty/zeroed negative prompt, so "do not ..." lines have no effect. The slide text
    is deliberately NOT included, because the PPTX adds the real text on top.
    """
    b = dict(DEFAULT_BRIEF)
    b.update({k: v for k, v in (brief or {}).items() if isinstance(v, str) and v.strip()})
    return (
        f"A wide 16:9 minimalist corporate presentation background in {b['background']} with {b['secondary']} and a single "
        f"{b['accent']} accent colour. The left two-thirds of the frame is a calm, smooth, nearly flat {b['background']} "
        "surface with a very subtle soft gradient, left completely empty and uncluttered. "
        f"{b['placement'][0].upper() + b['placement'][1:]}, a refined abstract composition of {b['shapes']}, "
        f"drawn in {b['accent']} and {b['secondary']} with gentle depth. "
        "A few tiny dots and one thin circle outline sit near the lower-left corner for balance. "
        f"The style is {b['style']}, with a {b['mood']} mood and soft even ambient lighting. "
        "The image is purely abstract graphics with no text, no letters, no numbers and no logos."
    )


# --------------------------------------------------------------------------------------
# Layout planning: pick a layout, then fit the content to it
# --------------------------------------------------------------------------------------

def layout_recommend_prompt(catalogue, deck_outline, slides):
    """Ask the LLM to pick one layout id per slide.

    `catalogue` is the compact list of templates (id, name, family, best_for, ...).
    `slides` is a list of {"number": int, "title": str, "content": str}.
    """
    system_prompt = """
You are the art director for a professional slide deck. For every slide, pick exactly
ONE layout id from the catalogue. Match the slide's JOB, not the word count.

Professional sequence (skip a beat only when the brief does not need it):
- Slide 1: L01 Modern Title (or L04 if the opening is a bold claim).
- Early in a 7+ slide deck: L15 Agenda.
- Decision / board / exec decks: L65 Executive Summary as slide 2 or 3.
- Body slides: pick the specialised layout (metrics, comparison, process, roadmap,
  risk, people, framework). L02 Standard Content is the last resort, not the default.
- Before the close of a decision deck: L68 Action Plan.
- Last slide: L14 Modern Outro (contact / next conversation), not L68.

Matching rules:
- Use the id exactly as written (for example "L07"). Never invent an id.
- Do not repeat the same layout more than twice in a row.
- Do not use L02 more than twice in the whole deck if a better match exists.
- Mix density: do not stack three high-density tables or canvases.
- Numbers / KPIs -> L05, L31, L48, L42. One hero number -> L48. Several equal KPIs -> L05.
- Two alternatives, now vs later, or pros/cons -> L08 or L25. Three-plus options vs
  capabilities -> L46.
- Ordered steps -> L10 or L47. Dates in sequence -> L06. Initiatives over time -> L23.
- Risks to prioritise -> L24. SWOT -> L30.
- Quote -> L09. Quote plus a proof number -> L39.
- Team bios -> L13. Audience personas -> L51. Contacts -> L63.
- Takeaways -> L62. Problem / solution / outcome -> L35.
- Architecture / systems -> L29, L22, L36.
- Trend over time -> L67. Share of a total -> L56 or L76 doughnut. Waterfall of a number -> L32.
- A conclusion proved by one chart -> L69. Plan vs actual or us vs them as bars -> L70.
- Volume plus a rate on the same periods -> L71. KPIs with a short history -> L72.
- Long category names ranked -> L73. Actual vs target -> L74. Two-period movement -> L75.

Reply with ONLY a JSON object:
{"slides": [{"number": 1, "layout_id": "L01", "reason": "max 12 words"}, {"number": 2, "layout_id": "L15", "reason": "..."}]}
"""
    slide_lines = []
    for s in slides:
        snippet = " ".join(str(s.get("content", "")).split())[:500]
        purpose = s.get("purpose") or ""
        purpose_bit = f"\n  job: {purpose}" if purpose else ""
        slide_lines.append(
            f'- Slide {s.get("number")}: "{s.get("title", "")}"{purpose_bit}\n  content: {snippet}'
        )
    user_prompt = (
        f"Presentation outline:\n{deck_outline or '(no outline available)'}\n\n"
        f"Slides to lay out:\n" + "\n".join(slide_lines) +
        "\n\nCatalogue (grouped by family):\n" + catalogue
    )
    return system_prompt, user_prompt


def layout_content_prompt(template_record, kind_spec, slide_title, slide_content, deck_outline):
    """Ask the LLM to restructure the slide content so that it fits the chosen template."""
    system_prompt = """
You are a presentation editor filling a fixed professional layout. Rewrite the source
so it fits the template; do not write a new story.

Rules:
- Reply with ONLY a JSON object, no commentary, no markdown fences.
- Use exactly the field names given in the field list, and no other fields.
- Keep every important fact; shorten wording; never invent numbers, names, or dates.
- Respect item counts: never return more or fewer repeating items than allowed.
- Headlines state the conclusion (2-8 words). Labels 1-4 words. Body 6-18 words.
- Parallel grammar across sibling items (all start with a verb, or all are noun phrases).
- Empty space is better than a cramped slide: drop the weakest detail if it will not fit.
- If the source has no number the template wants, leave a short qualitative phrase rather
  than fabricating a figure.
"""
    fields = kind_spec.get("fields", {})
    field_lines = [f'- "{k}": {v}' for k, v in fields.items()]
    item_key = kind_spec.get("item_key")
    if item_key:
        field_lines.append(
            f'- The "{item_key}" list must contain between {kind_spec.get("min_items")} and '
            f'{kind_spec.get("max_items")} items.'
        )
    user_prompt = (
        f"TEMPLATE: {template_record}\n\n"
        f"FIELDS TO RETURN:\n" + "\n".join(field_lines) +
        f"\n\nDeck outline (for context only):\n{deck_outline or '(none)'}\n\n"
        f"SLIDE TITLE: {slide_title}\n\n"
        f"SLIDE CONTENT:\n{slide_content}\n\n"
        "Return the JSON now."
    )
    return system_prompt, user_prompt


def layout_playbook_markdown():
    """Short in-app guide: how to use the layout library for a professional deck."""
    return """
### How to build a professional deck with these layouts

Work in this order: **agree the outline → initialize slides → review each layout → compile**.

**A good deck has a visual rhythm.** The first slide is a title, early slides orient the
audience (agenda, executive summary), the middle slides each do one job with a matching
layout, and the last slides land the ask (takeaways, action plan, close).

| If the slide’s job is… | Start with |
| --- | --- |
| Open the talk | L01 Title, or L04 Split Frame Hero |
| Show the path through the deck | L15 Agenda, L45 Section Divider |
| Answer first for a busy reader | **L65 Executive Summary** |
| One idea with support | L02 Standard Content, L12 Editorial, L04 Hero |
| Numbers / KPIs | L48 one hero number, L05 equal metrics, L31 scorecard, L72 sparkline strip |
| A chart that proves a point | **L69 claim + chart**, L18 bars, L67 line, L70 grouped bars, L71 combo |
| Share / rank / target | L76 doughnut, L73 ranking bars, L74 actual vs target, L75 slope |
| Compare options | L08 two columns, L25 before/after, L46 feature matrix |
| A process or timeline | L10 pipeline, L47 how-to, L06 timeline, L23 roadmap |
| A decision or risk | L24 risk matrix, L37 decision tree, L38 ranked list, **L68 action plan** |
| People | L13 team, L51 personas, L63 contacts |
| Close | L62 takeaways, L68 next steps, L14 outro |

Click a thumbnail to switch layout, then **Redraw this slide** so the content is fitted to
the new pattern. **Apply feedback** only rewrites the words from your notes.
""".strip()
