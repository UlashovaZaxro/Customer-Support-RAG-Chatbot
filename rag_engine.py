"""
RAG Engine — google-genai (new SDK) + ChromaDB + Function Calling
"""
from google import genai
from google.genai import types
import config
from utils.vector_store import VectorStore
from utils.ticket_manager import create_ticket


# ── Tool definitions ──────────────────────────────────────────────────────────

TOOLS = [
    types.Tool(
        function_declarations=[
            types.FunctionDeclaration(
                name="search_documents",
                description=(
                    "Search company documentation to find relevant information. "
                    "Call this tool FIRST whenever a user asks a question."
                ),
                parameters=types.Schema(
                    type="OBJECT",
                    properties={
                        "query": types.Schema(
                            type="STRING",
                            description="The search query string",
                        )
                    },
                    required=["query"],
                ),
            ),
            types.FunctionDeclaration(
                name="create_support_ticket",
                description=(
                    "Create a support ticket in the issue tracking system. "
                    "Use this when the user explicitly requests a ticket, or "
                    "when the answer is not found in the documents."
                ),
                parameters=types.Schema(
                    type="OBJECT",
                    properties={
                        "user_name":    types.Schema(type="STRING", description="Customer's full name"),
                        "user_email":   types.Schema(type="STRING", description="Customer's email address"),
                        "summary":      types.Schema(type="STRING", description="Short issue title (max 100 chars)"),
                        "description":  types.Schema(type="STRING", description="Detailed issue description"),
                    },
                    required=["user_name", "user_email", "summary", "description"],
                ),
            ),
        ]
    )
]


class RAGEngine:
    def __init__(self):
        self.client = genai.Client(api_key=config.GEMINI_API_KEY)
        self.vector_store = VectorStore()

    def _get_model_order(self) -> list[str]:
        ordered = [config.GEMINI_MODEL] + [m for m in config.GEMINI_MODELS if m != config.GEMINI_MODEL]
        return ordered

    def _generate_with_fallback(self, contents: list, gen_config):
        last_error = None
        for model in self._get_model_order():
            try:
                return self.client.models.generate_content(
                    model=model,
                    contents=contents,
                    config=gen_config,
                )
            except Exception as exc:
                last_error = exc
                message = str(exc).lower()
                if any(token in message for token in ["503", "unavailable", "high demand", "temporarily"]):
                    continue
                raise
        raise last_error

    def _search(self, query: str) -> str:
        results = self.vector_store.search(query)
        if not results:
            return "No relevant documents found for this query."
        parts = []
        for i, r in enumerate(results, 1):
            page = f", page {r['page']}" if r["page"] != "N/A" else ""
            parts.append(f"[{i}] Source: {r['filename']}{page} (score: {r['score']})\n{r['text']}")
        return "\n\n---\n\n".join(parts)

    def _ticket(self, name: str, email: str, summary: str, description: str) -> str:
        result = create_ticket(name, email, summary, description)
        if result["success"]:
            return (
                f"Support ticket created successfully!\n"
                f"• Ticket ID: {result['id']}\n"
                f"• System: {result['system']}\n"
                f"• URL: {result['url']}"
            )
        return f"Failed to create ticket: {result.get('error', 'Unknown error')}"

    def chat(self, history: list) -> tuple:
        """
        Send conversation to Gemini with function calling (agentic loop).
        history: list of {"role": "user"/"model", "parts": [str]}
        Returns: (response_text, updated_history)
        """
        # Convert plain dicts to genai Content objects
        contents = []
        for msg in history:
            contents.append(
                types.Content(
                    role=msg["role"],
                    parts=[types.Part(text=p) for p in msg["parts"] if isinstance(p, str)],
                )
            )

        gen_config = types.GenerateContentConfig(
            system_instruction=config.SYSTEM_PROMPT,
            tools=TOOLS,
            temperature=0.3,
        )

        # Agentic loop
        while True:
            response = self._generate_with_fallback(contents, gen_config)

            candidate = response.candidates[0]
            contents.append(candidate.content)  # add model turn

            # Check for function calls
            fn_calls = [p for p in candidate.content.parts if p.function_call]
            if not fn_calls:
                break  # plain text response — done

            # Execute each function call
            fn_results = []
            for part in fn_calls:
                fc = part.function_call
                args = dict(fc.args)

                if fc.name == "search_documents":
                    result_text = self._search(args.get("query", ""))
                elif fc.name == "create_support_ticket":
                    result_text = self._ticket(
                        args.get("user_name", ""),
                        args.get("user_email", ""),
                        args.get("summary", ""),
                        args.get("description", ""),
                    )
                else:
                    result_text = f"Unknown tool: {fc.name}"

                fn_results.append(
                    types.Part(
                        function_response=types.FunctionResponse(
                            name=fc.name,
                            response={"result": result_text},
                        )
                    )
                )

            # Add tool results as user turn
            contents.append(types.Content(role="user", parts=fn_results))

        # Extract final text
        final_text = ""
        for part in candidate.content.parts:
            if hasattr(part, "text") and part.text:
                final_text += part.text

        # Convert back to serializable history
        updated_history = []
        for c in contents:
            text_parts = [p.text for p in c.parts if hasattr(p, "text") and p.text]
            if text_parts:
                updated_history.append({"role": c.role, "parts": text_parts})

        return final_text, updated_history
