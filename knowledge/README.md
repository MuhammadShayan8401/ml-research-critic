# Knowledge Folder

This folder is the ML Research Critic agent's local knowledge base. On
every request, the backend loads every `.txt`, `.md`, and `.pdf` file
here, splits it into chunks, and scores those chunks against your
research idea using simple keyword overlap (see
`backend/app/agent/retrieval.py`). The most relevant chunks are handed
to Gemini as grounding context, and the files they came from are
reported back to you in the response so you can see exactly what
influenced the critique.

## What's here now

`example_research_notes.md` is **demo material** shipped with the
project so you have something to test retrieval against immediately.
It covers indoor semantic segmentation, RGB-D fusion, dataset
splitting, leakage, and evaluation metrics -- topics relevant to the
project's own example use case.

## Adding your own notes

Delete or keep the example file (it's clearly labeled), and drop in
your own material:

- Paper summaries and literature notes
- Dataset documentation (splits, class balance, known issues)
- Past experiment logs and what you learned from them
- Definitions or conventions specific to your project

Plain text and Markdown work best. PDFs are supported but text
extraction quality varies -- if a PDF critique looks thin, check
whether the PDF is a scanned image (no extractable text) rather than
real text content.

## Limits

There's no vector database and no external embedding API here on
purpose -- this is a from-scratch keyword-overlap retriever, good
enough for a personal knowledge base of a few dozen documents. If your
notes grow into the hundreds of files, see the "Future Improvements"
section of the root `README.md` for how this could be upgraded.
