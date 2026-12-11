# Flashcard API

A read-only FastAPI service that provides a React Native client with an index of flashcard collections and their Markdown content. Collections are stored as Markdown files; the API returns their content as data and does not render it. The API currently has no authentication.

## Production

**[Open the production API documentation](https://api-flashcard.johnwenaus.vercel.app/docs)**

API base URL: <https://api-flashcard.johnwenaus.vercel.app/docs>

## Collection data

`content/flashcards.md` is the source of truth for the collection list. Add one relative Markdown link for each collection, with the link text as its title. The linked filename (without `.md`) becomes the collection ID. For example:

```markdown
[Word root collection 01](./word-collection-01.md)
```

The API only resolves linked Markdown files inside `content/`; it does not accept a filesystem path from a request.

## API

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/api/health` | Check API availability |
| `GET` | `/api/collections` | List the collections from `content/flashcards.md` |
| `GET` | `/api/collections/{collection_id}` | Get one collection’s Markdown |
| `GET` | `/docs` | Interactive Swagger UI |
| `GET` | `/openapi.json` | OpenAPI specification |

The collection-list response looks like:

```json
{
  "collections": [
    {
      "id": "word-collection-01",
      "title": "Word root collection 01",
      "url": "/api/collections/word-collection-01"
    }
  ]
}
```

The collection-content response contains `id`, `title`, and `markdown`. Unknown or missing collections return `404`; index or file read failures return a generic `500` response without exposing local paths.

The API permits unauthenticated `GET` requests from any browser origin through CORS. Native React Native clients do not require CORS.

## Local development

<details>
<summary>Local setup</summary>

From the project directory, create and activate a virtual environment, then install the dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Start the development server:

```bash
uvicorn api.index:app --reload
```

The API will be available at `http://127.0.0.1:8000`, and its interactive documentation at `http://127.0.0.1:8000/docs`.

When you’re finished, run `deactivate` to leave the virtual environment.

</details>

With the server running, browse `/docs` for interactive endpoint testing. Run the tests from the project directory with:

```bash
python -m pytest
```

## React Native example

```typescript
const response = await fetch(`${API_BASE_URL}/api/collections`);
if (!response.ok) {
  throw new Error(`Failed to load collections: ${response.status}`);
}
const { collections } = await response.json();
```

Use the collection's `url` from that response to fetch its content, and keep `API_BASE_URL` in the app's environment configuration.

## Deployment

The API is deployed on Vercel. Use the production documentation above to explore the live endpoints.
