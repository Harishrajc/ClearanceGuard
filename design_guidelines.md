{
  "product": {
    "name": "ClearanceGuard Engine Demo",
    "design_personality": [
      "calm enterprise control-tower",
      "data-honest (specific, non-vague statuses)",
      "minimal + high-density tables",
      "trustworthy compliance tooling",
      "light-mode only"
    ],
    "north_star_interactions": [
      "Simulate: risk score + specific reasons appear with crisp hierarchy",
      "Immune-memory graph: one signature animation when a real outcome is recorded (new node/edge grows live)"
    ],
    "hard_constraints": {
      "no_dark_mode": true,
      "no_gratuitous_animation": true,
      "allowed_signature_motion": "Graph grows (node/edge add) on outcome record",
      "mocked_data_must_be_labeled": true,
      "status_copy_must_be_specific": true,
      "testing": "All interactive + key informational elements MUST include data-testid (kebab-case).",
      "codebase": "React .js (not .tsx) + Tailwind + shadcn/ui"
    }
  },

  "design_tokens": {
    "typography": {
      "google_fonts": {
        "heading": {
          "family": "Space Grotesk",
          "weights": [500, 600]
        },
        "body": {
          "family": "IBM Plex Sans",
          "weights": [400, 500]
        },
        "mono": {
          "family": "IBM Plex Mono",
          "weights": [400, 500],
          "use_for": ["HS codes", "ports", "API endpoints", "IDs"]
        }
      },
      "tailwind_usage": {
        "page_h1": "font-[var(--font-heading)] text-4xl sm:text-5xl lg:text-6xl tracking-tight",
        "page_h2": "font-[var(--font-heading)] text-base md:text-lg text-muted-foreground",
        "section_title": "font-[var(--font-heading)] text-lg tracking-tight",
        "table_text": "text-sm leading-5",
        "meta": "text-xs text-muted-foreground"
      },
      "css_vars_to_add": {
        "--font-heading": "'Space Grotesk', ui-sans-serif, system-ui",
        "--font-body": "'IBM Plex Sans', ui-sans-serif, system-ui",
        "--font-mono": "'IBM Plex Mono', ui-monospace, SFMono-Regular"
      }
    },

    "color_system": {
      "intent": "Restrained enterprise palette: neutral canvas + muted blue primary + teal for positive/verified + amber for caution + red for rejection. No flashy gradients.",
      "base": {
        "canvas": "hsl(210 20% 98%)",
        "surface": "hsl(0 0% 100%)",
        "surface_2": "hsl(210 20% 96%)",
        "ink": "hsl(222 47% 11%)",
        "ink_muted": "hsl(215 16% 47%)",
        "border": "hsl(214 20% 90%)",
        "ring": "hsl(210 90% 40%)"
      },
      "brand": {
        "primary": "hsl(210 90% 40%)",
        "primary_ink": "hsl(0 0% 100%)",
        "accent_teal": "hsl(173 70% 33%)",
        "accent_sand": "hsl(38 35% 92%)"
      },
      "semantic": {
        "success": "hsl(173 70% 33%)",
        "success_bg": "hsl(173 55% 95%)",
        "warning": "hsl(38 92% 45%)",
        "warning_bg": "hsl(38 90% 95%)",
        "danger": "hsl(0 72% 51%)",
        "danger_bg": "hsl(0 85% 96%)",
        "info": "hsl(210 90% 40%)",
        "info_bg": "hsl(210 90% 96%)"
      },
      "risk_badges": {
        "low": { "fg": "hsl(173 70% 28%)", "bg": "hsl(173 55% 95%)", "border": "hsl(173 40% 85%)" },
        "medium": { "fg": "hsl(38 92% 35%)", "bg": "hsl(38 90% 95%)", "border": "hsl(38 60% 85%)" },
        "high": { "fg": "hsl(0 72% 45%)", "bg": "hsl(0 85% 96%)", "border": "hsl(0 55% 86%)" }
      },
      "checklist_states": {
        "ok": "success",
        "fail": "danger",
        "pending_human": "warning",
        "unknown": "muted"
      },
      "mocked_label": {
        "fg": "hsl(215 16% 47%)",
        "bg": "hsl(210 20% 96%)",
        "border": "hsl(214 20% 90%)",
        "copy": "Seeded demo data"
      }
    },

    "radius_shadow_spacing": {
      "radius": {
        "card": "12px",
        "control": "10px",
        "badge": "999px"
      },
      "shadow": {
        "card": "0 1px 0 rgba(15, 23, 42, 0.04), 0 8px 24px rgba(15, 23, 42, 0.06)",
        "popover": "0 12px 40px rgba(15, 23, 42, 0.12)"
      },
      "spacing_rule": "Use 8px grid. Default section padding: px-4 sm:px-6 lg:px-8; vertical rhythm: space-y-6 (mobile) / space-y-8 (desktop)."
    },

    "texture_gradients": {
      "policy": {
        "allowed": "Very subtle background wash only (<=20% viewport). No gradients on cards/tables. No saturated/dark gradients.",
        "recommended": "Use a faint top header wash: from canvas to surface_2 (2 stops) + optional noise overlay.",
        "prohibited": "Any purple/pink/blue-heavy saturated gradients; gradients on small UI elements; gradients behind dense text."
      },
      "safe_header_wash_example": "bg-[radial-gradient(1200px_600px_at_20%_-10%,hsl(210_90%_96%)_0%,transparent_55%),radial-gradient(900px_500px_at_90%_0%,hsl(173_55%_95%)_0%,transparent_50%)]"
    }
  },

  "layout": {
    "global_shell": {
      "pattern": "Left rail navigation + main content + persistent right-side graph panel (collapsible on small screens).",
      "breakpoints": {
        "mobile": "Graph becomes a bottom Drawer (shadcn Drawer) opened via 'Memory' button.",
        "desktop": "Graph is a fixed right panel (w-[360px] to w-[420px]) with ScrollArea."
      },
      "grid": {
        "container": "max-w-[1400px] mx-auto",
        "columns": "lg:grid lg:grid-cols-[260px_1fr_400px]",
        "gaps": "gap-6"
      },
      "top_summary_strip": {
        "use": "On Dashboard: show Cost avoided, Shipments at risk, Avg hold probability, Last outcome recorded.",
        "component": "Card + Separator",
        "density": "Compact; avoid big hero blocks."
      }
    },

    "page_patterns": {
      "dashboard": {
        "primary": "Shipments table with filters",
        "secondary": "Impact strip + quick filters",
        "table_density": {
          "row_height": "h-11 (44px)",
          "cell_padding": "py-2 px-3",
          "sticky_header": true
        }
      },
      "shipment_detail": {
        "layout": "Two-column: left documents + right simulate/checklist/actions; graph stays on far right (desktop).",
        "documents": "Tabs: Invoice / Packing List / BOL / COO. Each shows a read-only preview with monospace highlights for key fields.",
        "simulate_panel": "Score + reasons list + checklist with states + approve-fix actions.",
        "record_outcome": "Dialog confirmation with explicit copy + cost avoided ticker update."
      },
      "pricing": {
        "layout": "Two-tier cards + ROI comparison table (fee vs avg demurrage avoided).",
        "checkout": "Razorpay button as primary CTA; keep page minimal."
      },
      "email": {
        "layout": "Compose card + right-side log list (sent drafts).",
        "tone": "Professional, specific subject lines; include shipment ID + reason."
      },
      "integrations": {
        "layout": "Minimal docs-like page: endpoint cards + code snippets + MCP tools list.",
        "tone": "Engineering-friendly; use mono for endpoints."
      }
    }
  },

  "components": {
    "component_path": {
      "navigation": [
        "/app/frontend/src/components/ui/navigation-menu.jsx",
        "/app/frontend/src/components/ui/breadcrumb.jsx",
        "/app/frontend/src/components/ui/sheet.jsx"
      ],
      "structure": [
        "/app/frontend/src/components/ui/card.jsx",
        "/app/frontend/src/components/ui/separator.jsx",
        "/app/frontend/src/components/ui/scroll-area.jsx",
        "/app/frontend/src/components/ui/resizable.jsx"
      ],
      "data_display": [
        "/app/frontend/src/components/ui/table.jsx",
        "/app/frontend/src/components/ui/badge.jsx",
        "/app/frontend/src/components/ui/progress.jsx",
        "/app/frontend/src/components/ui/tooltip.jsx",
        "/app/frontend/src/components/ui/skeleton.jsx"
      ],
      "forms_actions": [
        "/app/frontend/src/components/ui/button.jsx",
        "/app/frontend/src/components/ui/input.jsx",
        "/app/frontend/src/components/ui/select.jsx",
        "/app/frontend/src/components/ui/checkbox.jsx",
        "/app/frontend/src/components/ui/textarea.jsx",
        "/app/frontend/src/components/ui/dialog.jsx",
        "/app/frontend/src/components/ui/alert-dialog.jsx",
        "/app/frontend/src/components/ui/drawer.jsx"
      ],
      "feedback": [
        "/app/frontend/src/components/ui/sonner.jsx",
        "/app/frontend/src/components/ui/alert.jsx"
      ],
      "content_organization": [
        "/app/frontend/src/components/ui/tabs.jsx",
        "/app/frontend/src/components/ui/collapsible.jsx",
        "/app/frontend/src/components/ui/accordion.jsx"
      ],
      "calendar_if_needed": [
        "/app/frontend/src/components/ui/calendar.jsx"
      ]
    },

    "buttons": {
      "style": "Professional / Corporate",
      "variants": {
        "primary": {
          "use_for": ["Simulate", "Record outcome", "Checkout"],
          "tailwind": "bg-primary text-primary-foreground hover:bg-primary/90",
          "motion": "transition-colors duration-150"
        },
        "secondary": {
          "use_for": ["Approve fix", "Send email"],
          "tailwind": "bg-secondary text-secondary-foreground hover:bg-secondary/80",
          "motion": "transition-colors duration-150"
        },
        "ghost": {
          "use_for": ["Open memory panel", "Copy endpoint"],
          "tailwind": "hover:bg-accent hover:text-accent-foreground",
          "motion": "transition-colors duration-150"
        },
        "destructive": {
          "use_for": ["Mark rejected"],
          "tailwind": "bg-destructive text-destructive-foreground hover:bg-destructive/90",
          "motion": "transition-colors duration-150"
        }
      },
      "sizes": {
        "sm": "h-8 px-3 text-sm",
        "md": "h-9 px-4 text-sm",
        "lg": "h-10 px-5 text-sm"
      },
      "focus": "Always visible: focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
    },

    "badges": {
      "risk_badge": {
        "pattern": "Pill badge with border + subtle bg; include numeric score.",
        "examples": {
          "low": "inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-xs font-medium bg-[hsl(173_55%_95%)] text-[hsl(173_70%_28%)] border-[hsl(173_40%_85%)]",
          "medium": "inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-xs font-medium bg-[hsl(38_90%_95%)] text-[hsl(38_92%_35%)] border-[hsl(38_60%_85%)]",
          "high": "inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-xs font-medium bg-[hsl(0_85%_96%)] text-[hsl(0_72%_45%)] border-[hsl(0_55%_86%)]"
        }
      },
      "mocked_data_badge": {
        "copy": "Seeded demo data",
        "tailwind": "inline-flex items-center rounded-full border bg-muted px-2 py-0.5 text-[11px] text-muted-foreground"
      }
    },

    "tables": {
      "shipments_table": {
        "columns": ["Shipment", "Status", "Hold risk", "Importer", "Exporter", "HS code", "POL", "POD"],
        "features": [
          "Sort by risk + status",
          "Filter chips (Status, Risk band)",
          "Row click opens Shipment Detail",
          "Sticky header",
          "Skeleton rows on load"
        ],
        "row_states": {
          "hover": "hover:bg-muted/60",
          "selected": "data-[state=selected]:bg-muted",
          "focus": "focus-within:ring-2 focus-within:ring-ring"
        },
        "empty_state": {
          "title": "No shipments match your filters",
          "body": "Try clearing Status or Risk filters.",
          "action": "Clear filters"
        }
      }
    },

    "simulate_panel": {
      "score_block": {
        "layout": "Left: big score number; right: band label + confidence + last simulated timestamp.",
        "score_visual": "Use Progress bar (0-100) with semantic color based on band; keep bar thin (h-2).",
        "copy_rules": "Always show specific reasons below; never generic 'missing document'."
      },
      "reasons_list": {
        "pattern": "Numbered list with short headline + one-line evidence.",
        "example": "Certificate of Origin required for HS code 8471.30 (origin: CN → destination: US)."
      },
      "checklist": {
        "pattern": "Checklist rows with state dot + label + right-side action.",
        "states": {
          "ok": "green/teal dot + 'Verified'",
          "fail": "red dot + 'Blocking'",
          "pending_human": "amber dot + 'Needs human draft'"
        },
        "actions": {
          "approve_fix": "Button secondary sm; only for auto-fixable items",
          "human_draft": "Non-button callout with 'Draft required' + 'Email officer' shortcut"
        }
      }
    },

    "documents": {
      "tabs": "Use shadcn Tabs. Each tab shows a Card with a read-only document preview.",
      "preview_style": "Use mono for key-value blocks; highlight problematic fields with subtle danger_bg.",
      "honesty": "If document is generated/seeded, show mocked badge in header of preview."
    },

    "immune_memory_graph": {
      "placement": "Persistent right panel on desktop; Drawer on mobile.",
      "legend": "Small legend with node types + edge types; use muted chips.",
      "visual_style": {
        "nodes": "Soft rounded rectangles/circles with 1px border; fill is surface; label is ink; type chip uses muted bg.",
        "edges": "1.5px strokes; arrowheads; edge label on hover only (Tooltip).",
        "selected": "ring-2 ring-ring + subtle shadow"
      },
      "signature_animation": {
        "when": "Only when user records an outcome (cleared/held/rejected).",
        "motion": [
          "New node scales from 0.96 → 1.0 and fades in (120–160ms)",
          "New edge draws in with stroke-dashoffset animation (180–240ms)",
          "A single subtle pulse ring on the new node (one cycle, 300ms)"
        ],
        "reduced_motion": "Respect prefers-reduced-motion: disable draw animation; just fade in.",
        "implementation_hint": {
          "library": "reactflow (recommended) OR d3-force (if already planned).",
          "reactflow_notes": "Use fitView=false; keep stable layout; animate only the newly added elements via className.",
          "d3_notes": "Freeze simulation after settle; on add, run simulation for 300ms then stop."
        }
      }
    },

    "voice_widget": {
      "pattern": "Floating bottom-right press-to-talk pill with mic icon + waveform micro-feedback.",
      "states": {
        "idle": "Mic icon + 'Hold to talk'",
        "listening": "Subtle ring + animated dots (not flashy)",
        "thinking": "Spinner + 'Analyzing…'",
        "speaking": "Wave bars + transcript line"
      },
      "placement": "bottom-4 right-4; on mobile, avoid covering primary CTA (shift up when toast visible).",
      "components": ["Button", "Tooltip", "Card (for expanded transcript)", "Sonner toast for errors"],
      "accessibility": "Provide keyboard alternative: click toggles start/stop; aria-pressed; show permission errors explicitly."
    },

    "toasts_alerts": {
      "toast": "Use sonner for success/error. Copy must be specific (what changed, what remains).",
      "alert": "Use Alert for inline blocking issues (e.g., missing legal certificate)."
    }
  },

  "micro_interactions_motion": {
    "principles": [
      "Motion is functional: feedback, state change, or orientation",
      "No looping decorative animations",
      "Durations: 120–180ms for UI; 180–240ms for graph edge draw",
      "Use transition-colors only (avoid transition-all)"
    ],
    "hover": {
      "table_rows": "hover:bg-muted/60",
      "cards": "hover:shadow-[0_1px_0_rgba(15,23,42,0.04),0_12px_28px_rgba(15,23,42,0.08)] transition-shadow duration-150",
      "buttons": "transition-colors duration-150"
    },
    "scroll": {
      "sticky_header": "Table header stays; right graph panel uses ScrollArea",
      "no_parallax": "Avoid parallax; keep enterprise calm"
    }
  },

  "accessibility": {
    "contrast": "All text must meet WCAG AA on light backgrounds; avoid light gray text below muted-foreground token.",
    "focus": "Visible focus ring on all interactive elements (ring-ring + ring-offset-2).",
    "keyboard": "All dialogs/drawers/tabs navigable via keyboard (shadcn defaults).",
    "reduced_motion": "Respect prefers-reduced-motion; disable graph draw animation and waveform motion."
  },

  "data_honesty_copy": {
    "rules": [
      "Never say 'document missing' without naming the exact document and why it is required.",
      "Always include evidence: HS code, origin/destination, regulation trigger, or field name.",
      "If demo/seeded: show subtle 'Seeded demo data' badge near the table title and in document previews.",
      "If an action is not actually submitted (human draft required), label it clearly: 'Draft required — not submitted'."
    ],
    "status_taxonomy": {
      "shipment_status": ["Draft", "Ready to file", "Filed", "Cleared", "Held", "Rejected"],
      "checklist_status": ["Verified", "Blocking", "Needs human draft"]
    }
  },

  "testing_data_testid": {
    "convention": "kebab-case; describe role not appearance",
    "examples": [
      "data-testid=\"shipments-table\"",
      "data-testid=\"shipments-filter-status-select\"",
      "data-testid=\"shipments-filter-risk-select\"",
      "data-testid=\"shipment-row-open-detail\"",
      "data-testid=\"simulate-button\"",
      "data-testid=\"simulate-risk-score\"",
      "data-testid=\"simulate-reason-item\"",
      "data-testid=\"approve-fix-button\"",
      "data-testid=\"record-outcome-button\"",
      "data-testid=\"record-outcome-dialog-confirm\"",
      "data-testid=\"immune-memory-panel\"",
      "data-testid=\"immune-memory-graph-canvas\"",
      "data-testid=\"voice-widget-button\"",
      "data-testid=\"razorpay-checkout-button\"",
      "data-testid=\"email-compose-send-button\""
    ]
  },

  "libraries": {
    "recommended": [
      {
        "name": "reactflow",
        "why": "Fast, readable network graphs with controllable node/edge rendering; easy to animate new elements only.",
        "install": "npm i reactflow",
        "usage_hint": "Create GraphPanel.js; render <ReactFlow nodes edges> inside a Card; animate new node via className 'cg-new'"
      },
      {
        "name": "framer-motion",
        "why": "Use sparingly for the single graph add animation + small UI entrance (optional).",
        "install": "npm i framer-motion",
        "usage_hint": "Wrap only the new node badge or outcome ticker increment; avoid global page transitions."
      }
    ],
    "optional": [
      {
        "name": "recharts",
        "why": "Tiny ROI bar chart on Pricing page (fee vs avoided cost).",
        "install": "npm i recharts",
        "usage_hint": "Keep chart minimal; no gradients; use semantic colors."
      }
    ]
  },

  "image_urls": {
    "policy": "Prefer no stock photos for enterprise compliance UI. Use simple line icons (lucide-react) and subtle abstract illustrations only if needed.",
    "recommended": [
      {
        "category": "pricing-hero-illustration (optional)",
        "description": "Abstract logistics lines / map-like pattern, very subtle, used as small decorative corner only.",
        "urls": []
      }
    ]
  },

  "instructions_to_main_agent": [
    "Remove/ignore CRA default App.css dark header styles; do NOT center the app container.",
    "Update index.css tokens to match the light-mode enterprise palette; do not implement dark mode toggle.",
    "Implement a 3-pane shell: left nav, main content, right memory panel (Drawer on mobile).",
    "Use shadcn Table for shipments; add sticky header + compact density; include risk badge pill.",
    "Simulate panel must show: score (0-100), band label, specific reasons, and checklist with explicit states.",
    "Approve-fix only for auto-fixable items; human-required items must be clearly labeled and routed to Email compose.",
    "Graph panel: implement reactflow; animate ONLY newly added node/edge on outcome record; respect prefers-reduced-motion.",
    "Voice widget: floating press-to-talk; minimal motion; explicit permission/error copy.",
    "Every interactive + key informational element must include data-testid attributes (kebab-case)."
  ],

  "appendix_general_ui_ux_design_guidelines": "<General UI UX Design Guidelines>  \n    - You must **not** apply universal transition. Eg: `transition: all`. This results in breaking transforms. Always add transitions for specific interactive elements like button, input excluding transforms\n    - You must **not** center align the app container, ie do not add `.App { text-align: center; }` in the css file. This disrupts the human natural reading flow of text\n   - NEVER: use AI assistant Emoji characters like`🤖🧠💭💡🔮🎯📚🎭🎬🎪🎉🎊🎁🎀🎂🍰🎈🎨🎰💰💵💳🏦💎🪙💸🤑📊📈📉💹🔢🏆🥇 etc for icons. Always use **FontAwesome cdn** or **lucid-react** library already installed in the package.json\n\n **GRADIENT RESTRICTION RULE**\nNEVER use dark/saturated gradient combos (e.g., purple/pink) on any UI element.  Prohibited gradients: blue-500 to purple 600, purple 500 to pink-500, green-500 to blue-500, red to pink etc\nNEVER use dark gradients for logo, testimonial, footer etc\nNEVER let gradients cover more than 20% of the viewport.\nNEVER apply gradients to text-heavy content or reading areas.\nNEVER use gradients on small UI elements (<100px width).\nNEVER stack multiple gradient layers in the same viewport.\n\n**ENFORCEMENT RULE:**\n    • Id gradient area exceeds 20% of viewport OR affects readability, **THEN** use solid colors\n\n**How and where to use:**\n   • Section backgrounds (not content backgrounds)\n   • Hero section header content. Eg: dark to light to dark color\n   • Decorative overlays and accent elements only\n   • Hero section with 2-3 mild color\n   • Gradients creation can be done for any angle say horizontal, vertical or diagonal\n\n- For AI chat, voice application, **do not use purple color. Use color like light green, ocean blue, peach orange etc**\n\n</Font Guidelines>\n\n- Every interaction needs micro-animations - hover states, transitions, parallax effects, and entrance animations. Static = dead. \n   \n- Use 2-3x more spacing than feels comfortable. Cramped designs look cheap.\n\n- Subtle grain textures, noise overlays, custom cursors, selection states, and loading animations: separates good from extraordinary.\n   \n- Before generating UI, infer the visual style from the problem statement (palette, contrast, mood, motion) and immediately instantiate it by setting global design tokens (primary, secondary/accent, background, foreground, ring, state colors), rather than relying on any library defaults. Don't make the background dark as a default step, always understand problem first and define colors accordingly\n    Eg: - if it implies playful/energetic, choose a colorful scheme\n           - if it implies monochrome/minimal, choose a black–white/neutral scheme\n\n**Component Reuse:**\n\t- Prioritize using pre-existing components from src/components/ui when applicable\n\t- Create new components that match the style and conventions of existing components when needed\n\t- Examine existing components to understand the project's component patterns before creating new ones\n\n**IMPORTANT**: Do not use HTML based component like dropdown, calendar, toast etc. You **MUST** always use `/app/frontend/src/components/ui/ ` only as a primary components as these are modern and stylish component\n\n**Best Practices:**\n\t- Use Shadcn/UI as the primary component library for consistency and accessibility\n\t- Import path: ./components/[component-name]\n\n**Export Conventions:**\n\t- Components MUST use named exports (export const ComponentName = ...)\n\t- Pages MUST use default exports (export default function PageName() {...})\n\n**Toasts:**\n  - Use `sonner` for toasts\"\n  - Sonner component are located in `/app/src/components/ui/sonner.tsx`\n\nUse 2–4 color gradients, subtle textures/noise overlays, or CSS-based noise to avoid flat visuals.\n</General UI UX Design Guidelines>"
}
