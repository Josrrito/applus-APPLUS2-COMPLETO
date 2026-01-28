"""M0 Discovery - Analyzes descriptions and discovers functions."""
from typing import Dict, Any, List
from app.services.ai_service import ai_service


class M0Discovery:
    """M0 Module - Discovery Engine for function extraction."""

    PROMPTS = {
        "normalize": """You are the Normalizer AI in a discovery system.

Analyze the following app description and extract all mentioned functions.

For each function:
1. Create a unique ID (snake_case)
2. Extract the name
3. Write a description
4. Assign priority (P0=critical, P1=important, P2=nice-to-have)
5. Identify dependencies

Output as JSON array with keys: id, name, description, priority, dependencies

App Description:
{description}
""",
        "infer": """You are the Inference AI.

Based on these existing functions, infer additional functions that are implicitly required but not mentioned.

For example:
- If there's "login", you need "logout"
- If there's "create project", you need "list projects", "delete project"

Existing functions:
{functions}

Output additional functions as JSON array with same format.
""",
        "screens": """You are the Screen Designer AI.

Based on these functions, design screens/pages for the application.

For each screen:
1. Create ID (SCR-001, SCR-002, etc.)
2. Name the screen
3. Define route (/home, /projects, etc.)
4. List UI elements (buttons, inputs, cards)
5. Map UI elements to functions

Functions:
{functions}

Output as JSON with "screens" array.
"""
    }

    async def run_discovery(self, description: str) -> Dict[str, Any]:
        """Run full discovery pipeline."""
        results = {
            "phases": [],
            "function_space": {"functions": {}},
            "screen_map": {"screens": []},
            "handoff": {},
            "errors": []
        }

        # Phase 1: Normalize
        try:
            normalize_result = await ai_service.call_openai(
                self.PROMPTS["normalize"].format(description=description)
            )
            if normalize_result.get("text"):
                results["phases"].append({"phase": "normalize", "status": "ok"})
                # Parse functions from response
                results["raw_normalize"] = normalize_result["text"]
        except Exception as e:
            results["errors"].append(f"Normalize phase failed: {str(e)}")

        # Phase 2: Infer additional functions
        try:
            infer_result = await ai_service.call_deepseek(
                self.PROMPTS["infer"].format(functions=results.get("raw_normalize", "[]"))
            )
            if infer_result.get("text"):
                results["phases"].append({"phase": "infer", "status": "ok"})
                results["raw_infer"] = infer_result["text"]
        except Exception as e:
            results["errors"].append(f"Infer phase failed: {str(e)}")

        # Phase 3: Generate screens
        try:
            screens_result = await ai_service.call_deepseek(
                self.PROMPTS["screens"].format(
                    functions=results.get("raw_normalize", "[]") + results.get("raw_infer", "[]")
                )
            )
            if screens_result.get("text"):
                results["phases"].append({"phase": "screens", "status": "ok"})
                results["raw_screens"] = screens_result["text"]
        except Exception as e:
            results["errors"].append(f"Screens phase failed: {str(e)}")

        return results


m0_discovery = M0Discovery()
