"""M1 Code Generation - Generates code from function specs."""
from typing import Dict, Any
from app.services.ai_service import ai_service


class M1CodeGen:
    """M1 Module - Code Generation Engine."""

    PROMPTS = {
        "architecture": """You are the Architecture Planner AI.

Based on these functions and screens, design a software architecture.

Include:
1. Technology stack (backend + frontend)
2. Folder structure
3. Data models
4. API endpoints

Functions:
{functions}

Screens:
{screens}

Output as markdown document.
""",
        "codegen": """You are the Code Generator AI.

Generate production-ready code for this architecture.

Architecture:
{architecture}

Functions to implement:
{functions}

Generate each file with this format:
```language
# file: path/to/file.ext
<code>
```

Generate models, services, and API routes.
""",
        "tests": """You are the Test Generator AI.

Generate tests for this codebase.

Code structure:
{code_structure}

Generate pytest tests with good coverage.
"""
    }

    async def run_codegen(
        self,
        function_space: Dict,
        screen_map: Dict,
        handoff: Dict
    ) -> Dict[str, Any]:
        """Run full code generation pipeline."""
        results = {
            "phases": [],
            "architecture": None,
            "generated_files": [],
            "errors": []
        }

        functions_str = str(function_space.get("functions", {}))
        screens_str = str(screen_map.get("screens", []))

        # Phase 1: Architecture
        try:
            arch_result = await ai_service.call_openai(
                self.PROMPTS["architecture"].format(
                    functions=functions_str[:3000],
                    screens=screens_str[:2000]
                )
            )
            if arch_result.get("text"):
                results["phases"].append({"phase": "architecture", "status": "ok"})
                results["architecture"] = arch_result["text"]
        except Exception as e:
            results["errors"].append(f"Architecture phase failed: {str(e)}")

        # Phase 2: Code Generation
        try:
            code_result = await ai_service.call_deepseek(
                self.PROMPTS["codegen"].format(
                    architecture=results.get("architecture", "")[:2000],
                    functions=functions_str[:3000]
                ),
                max_tokens=8000
            )
            if code_result.get("text"):
                results["phases"].append({"phase": "codegen", "status": "ok"})
                results["generated_code"] = code_result["text"]
        except Exception as e:
            results["errors"].append(f"Codegen phase failed: {str(e)}")

        return results


m1_codegen = M1CodeGen()
