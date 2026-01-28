"""M2 UX and Export - Generates UI and exports apps."""
from typing import Dict, Any
from app.services.ai_service import ai_service


class M2UXExport:
    """M2 Module - UX Design and Export Engine."""

    PROMPTS = {
        "design_system": """You are the UX Designer AI.

Create a design system for this application.

Include:
1. Color palette (primary, secondary, accent, neutral)
2. Typography (headings, body, code)
3. Spacing scale
4. Component styles (buttons, inputs, cards)
5. Dark mode variant

Screens:
{screens}

Output as JSON with design tokens.
""",
        "components": """You are the Component Generator AI.

Generate React components based on this design system.

Design System:
{design_system}

Screens to implement:
{screens}

Generate components with Tailwind CSS classes.
""",
        "export_config": """You are the Export Configuration AI.

Create export configurations for these platforms:
- Web (Vite + React)
- Desktop (Electron or Tauri)
- Mobile (React Native or Capacitor)

Project structure:
{structure}

Output build configurations for each platform.
"""
    }

    async def run_ux_design(self, screen_map: Dict) -> Dict[str, Any]:
        """Run UX design pipeline."""
        results = {
            "phases": [],
            "design_system": None,
            "components": None,
            "errors": []
        }

        screens_str = str(screen_map.get("screens", []))

        # Phase 1: Design System
        try:
            design_result = await ai_service.call_openai(
                self.PROMPTS["design_system"].format(screens=screens_str[:3000])
            )
            if design_result.get("text"):
                results["phases"].append({"phase": "design_system", "status": "ok"})
                results["design_system"] = design_result["text"]
        except Exception as e:
            results["errors"].append(f"Design system phase failed: {str(e)}")

        # Phase 2: Components
        try:
            components_result = await ai_service.call_deepseek(
                self.PROMPTS["components"].format(
                    design_system=results.get("design_system", "")[:2000],
                    screens=screens_str[:2000]
                ),
                max_tokens=8000
            )
            if components_result.get("text"):
                results["phases"].append({"phase": "components", "status": "ok"})
                results["components"] = components_result["text"]
        except Exception as e:
            results["errors"].append(f"Components phase failed: {str(e)}")

        return results

    async def run_export(self, project_data: Dict) -> Dict[str, Any]:
        """Run export pipeline."""
        results = {
            "phases": [],
            "export_config": None,
            "errors": []
        }

        # Generate export configuration
        try:
            export_result = await ai_service.call_deepseek(
                self.PROMPTS["export_config"].format(
                    structure=str(project_data)[:3000]
                )
            )
            if export_result.get("text"):
                results["phases"].append({"phase": "export", "status": "ok"})
                results["export_config"] = export_result["text"]
        except Exception as e:
            results["errors"].append(f"Export phase failed: {str(e)}")

        return results


m2_ux_export = M2UXExport()
