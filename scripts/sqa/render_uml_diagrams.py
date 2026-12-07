#!/usr/bin/env python3
"""Renderizador reproducible de Diagramas UML de Arquitectura SQA en SVG y PNG HD.

Utiliza Mermaid v11 en Google Chrome headless (vía Playwright) con factor de escala 2.5x
y `useMaxWidth: false` para generar diagramas nítidos y verificables en `docs/sqa/diagramas/`.
"""

from __future__ import annotations

import html
import os
from pathlib import Path
from typing import Dict

from playwright.sync_api import sync_playwright


REPO_ROOT = Path(__file__).resolve().parent.parent.parent
OUT_DIR = REPO_ROOT / "docs" / "sqa" / "diagramas"
CHROME_PATH = os.environ.get("CHROME_PATH", "/usr/bin/google-chrome")

DIAGRAMS: Dict[str, Dict[str, str]] = {
    "uml_componentes_despliegue_ecosistema": {
        "title": "Diagrama UML de Componentes y Despliegue — Ecosistema Agéntico + MCP + CI/CD (Sistema Kálamo)",
        "mermaid": r"""flowchart TB
    classDef human fill:#EFF6FF,stroke:#1D4ED8,stroke-width:2px,color:#1E3A8A,font-weight:bold
    classDef orch fill:#FEF3C7,stroke:#D97706,stroke-width:2.5px,color:#78350F,font-weight:bold
    classDef agent fill:#ECFDF5,stroke:#059669,stroke-width:1.8px,color:#064E3B
    classDef mcp fill:#F3E8FF,stroke:#7C3AED,stroke-width:2px,color:#4C1D95,font-weight:bold
    classDef cicd fill:#FFF7ED,stroke:#EA580C,stroke-width:1.8px,color:#7C2D12
    classDef ext fill:#F1F5F9,stroke:#475569,stroke-width:1.8px,color:#0F172A

    subgraph CAPA1["CAPA 1 — GOBERNANZA HUMANA (Equipo 11 SQA · 5 Roles · Control Human-in-the-Loop)"]
        direction TB
        subgraph ROLES5["Equipo Humano Responsable"]
            direction LR
            H_LG["«Role» Líder General\nFreddy Fernández\nPlanificación · Dirección · Monitoreo · Control"]:::human
            H_TE["«Role» Analista y Tester\nCarlos Pinto\nCasuística ISO 29119 · 85 Pruebas"]:::human
            H_DO["«Role» DevOp\nLeonardo Chacón\nCI/CD · Pages · MCP · UML · Autoeval."]:::human
            H_LM["«Role» Líder de Métricas\nCristian Barrios\n23 KPIs · Excel · Pareto · Pearson"]:::human
            H_EA["«Role» Escriba y Auditor\nNaykarid Villegas\nAuditoría ISO 29119/15289 · Rechazo IA"]:::human
        end
        GATE_H["«Control Gate» Revisión Humana Obligatoria (TR-IA-E1 = 21.21% | TR-IA-E2 = 21.05%)"]:::orch
        H_LG & H_TE & H_DO & H_LM & H_EA --> GATE_H
    end

    subgraph CAPA2["CAPA 2 — ECOSISTEMA AGÉNTICO SQA (.agents/skills + .agents/rules + .agents/references)"]
        direction TB
        ORCH["«Coordinator Agent» orquestador-sqa\nDAG de Fases · Workspaces Aislados · Handoffs\nReglas: orchestration-protocol.md & iso-standards-and-traceability.md"]:::orch

        subgraph FRENTES["10 Agentes Especializados en 3 Frentes Operativos"]
            direction LR
            subgraph F_EST["Frente 1 — Fase Estática (3 Agentes)"]
                direction TB
                A1["«Agent» inspector-codigo\n22 criterios AF–RE · 29 H-01..29"]:::agent
                A2["«Agent» walkthrough-trazabilidad\n44 celdas WT · Matriz Bidireccional"]:::agent
                A3["«Agent» auditor-iso\nISO 29119/15289/25059 · TR-IA-E2=21.05%"]:::agent
            end
            subgraph F_DIN["Frente 2 — Dinámica y DevOps (3 Agentes)"]
                direction TB
                A4["«Agent» disenador-casuistica\nISO 29119-4 (Blanca / Negra / Gris)"]:::agent
                A5["«Agent» automatizador-pruebas\n55 PU + 20 PI + 10 PS + JaCoCo 60.36%"]:::agent
                A6["«Agent» devops-cicd\nGitHub Actions + Pages + MCP + UML"]:::agent
            end
            subgraph F_ECO["Frente 3 — Ecosistema, Métricas y Docs (4 Agentes)"]
                direction TB
                A7["«Agent» gestor-jira\n92 ítems · 38 enlaces · 53.5 h Worklogs"]:::agent
                A8["«Agent» agente-metricas\n23 KPIs · Excel · JSON · Pareto · Gráfico p"]:::agent
                A9["«Agent» publicador-confluence\nAnexos A–F + Índice PACS 3670018"]:::agent
                A10["«Agent» redactor-pacs\nPACS IEEE 730 (máx. 30 págs.)"]:::agent
            end
        end
        ORCH --> F_EST & F_DIN & F_ECO
    end

    subgraph CAPA3["CAPA 3 — SERVIDORES MCP, CLIs Y PASARELA DE INTEGRACIONES"]
        direction LR
        M_GH["«MCP / CLI» GitHub (gh)\nfreddybit/sqa-project & Sistema-Kalamo"]:::mcp
        M_ATL["«MCP / REST v3 / twg» Atlassian\nJira SCRUM & Confluence Wiki"]:::mcp
        M_GD["«MCP / CLI» Google Drive (gdrive)\nPlantilla PAC v4.0 & Apéndices E1"]:::mcp
        M_TM["«HTTPS Webhook» Microsoft Teams\nAdaptive Cards Automáticas"]:::mcp
    end

    subgraph CAPA4["CAPA 4 — INFRAESTRUCTURA CI/CD Y DESPLIEGUE CONTINUO"]
        direction LR
        subgraph SUT_NODE["«Sandbox» SUT Inmutable (0 cambios prod)"]
            direction TB
            SUT_CODE["freddybit/Sistema-Kalamo\ncommit 39a059c (clonado ./sut)"]:::ext
            PG16[("«Docker Service» PostgreSQL 16\nlocalhost:5432/kalamodb")]:::ext
        end
        subgraph GHA["«Pipeline» GitHub Actions (sqa-unit-tests.yml — 5 Jobs)"]
            direction LR
            J1["Job 1: Backend\n50 PU + 20 PI\nJaCoCo 60.36%"]:::cicd
            J2["Job 2: Frontend\n5 PU Jest\nCov. 20.70%"]:::cicd
            J3["Job 3: System E2E\nSpring :8080 + React :3000\nPlaywright 10 PS"]:::cicd
            J4["Job 4: Métricas\ngenerate_metrics.py\nprocesar + dashboard\nTeams Card"]:::cicd
            J5["Job 5: Deploy Live\nGitHub Pages\nfreddybit.github.io/sqa-project"]:::cicd
            J1 & J2 & J3 --> J4 --> J5
        end
        SUT_NODE --> J1 & J3
    end

    GATE_H -->|"Orquestación Controlada"| ORCH
    F_EST -->|"Criterios y Evidencia E1/E2"| M_GD & M_ATL
    F_DIN -->|"Suites, JaCoCo y Workflows"| M_GH
    F_ECO -->|"Tickets, Worklogs, Anexos"| M_ATL & M_GD
    M_GH --> GHA
    J4 --> M_TM
    J5 -->|"Telemetría en Tiempo Real (23 KPIs · Semáforos)"| TELEM["«Live Feedback» Monitoreo Continuo hacia Capa 1 (Líder General y Líder de Métricas)"]:::human
""",
    },
    "uml_secuencia_flujo_sqa_cicd": {
        "title": "Diagrama UML de Secuencia — Flujo End-to-End SQA, Gates Humanos IA, MCP y CI/CD en Tiempo Real",
        "mermaid": r"""sequenceDiagram
    actor LG as Líder General & Equipo (5 Roles)
    participant ORQ as orquestador-sqa
    participant EST as Fase Estática (Inspector/WT)
    participant DIN as Fase Dinámica (Casuística/Tester)
    participant AUD as auditor-iso (Escriba-Auditor)
    participant ATL as MCP Atlassian (Jira/Confluence)
    participant GHA as GitHub Actions + SUT (./sut + PG16)
    participant MET as agente-metricas + Pages + Teams

    LG->>ORQ: 1. Planificar ciclo SQA (IEEE 730 / ISO 25010 Confiabilidad)
    ORQ->>EST: 2. Lanzar inspección y walkthrough en paralelo (workspace: inherit)
    EST-->>AUD: 3. 22 criterios AF-RE, 29 hallazgos H-01..29, 44 celdas WT
    AUD->>LG: 4. Revisión humana propuestas E1 (7/33 rechazadas)
    LG-->>AUD: 5. Aprobar TR-IA-E1 = 21.21% (Verde)
    ORQ->>ATL: 6. gestor-jira crea SCRUM-73..94 + cierra 7 issues en GitHub

    ORQ->>DIN: 7. Diseñar casuística ISO 29119-4 (Blanca, Negra, Gris)
    DIN-->>AUD: 8. Propuesta inicial de 38 casos de prueba (BRH-01..38)
    AUD->>LG: 9. Gate Humano IA: filtrar alucinaciones y flakiness
    LG-->>AUD: 10. Dictamen: 26 ok, 4 modificados, 8 rechazados -> TR-IA-E2 = 21.05% (Verde)
    DIN->>GHA: 11. Implementar 55 PU + 20 PI + 10 PS en sqa-project (0 cambios en SUT)

    LG->>ATL: 12. Registrar 18 Worklogs reales por rol (53.5 h totales)
    ORQ->>GHA: 13. Disparar CI/CD (push main / workflow_dispatch)
    activate GHA
    par Ejecución paralela sobre copia aislada ./sut
        GHA->>GHA: 14a. Job 1 Backend: 50 PU + 20 PI + PG16 + JaCoCo (60.36%)
    and
        GHA->>GHA: 14b. Job 2 Frontend: 5 PU Jest + Cobertura (20.70%)
    and
        GHA->>GHA: 14c. Job 3 System E2E: Spring :8080 + React :3000 + Chrome 10 PS
    end
    GHA->>MET: 15. Pasar XML Surefire, CSV JaCoCo, JSON Jest y E2E
    deactivate GHA

    activate MET
    MET->>ATL: 16. Leer Worklogs (53.5 h) y DEF-01..32 (SCRUM-43..72, 95, 96)
    MET->>MET: 17. Recalcular 23 KPIs (PEARSON-E2=0.9193, IDDP-C=18.86, TR-IA-E2=21.05%)
    MET->>MET: 18. Job 5: Desplegar dashboard_metricas.html en GitHub Pages
    MET-->>LG: 19. Enviar Adaptive Card a Microsoft Teams con enlace en vivo
    deactivate MET

    AUD->>ATL: 20. publicador-confluence publica Anexos A–F y actualiza PACS (3670018)
    ORQ->>LG: 21. redactor-pacs ensambla PACS final IEEE 730 (≤30 págs) para evaluación
""",
    },
    "uml_procesos_gestion_sqa": {
        "title": "Diagrama UML de Mapeo — Articulación de los 6 Procesos de Gestión SQA (Rúbrica UCAB 2026-2)",
        "mermaid": r"""flowchart TB
    classDef proc fill:#1E3A8A,stroke:#1D4ED8,stroke-width:2px,color:#FFFFFF,font-weight:bold
    classDef role fill:#EFF6FF,stroke:#3B82F6,stroke-width:1.6px,color:#1E3A8A
    classDef ag fill:#ECFDF5,stroke:#059669,stroke-width:1.6px,color:#064E3B
    classDef ev fill:#F8FAFC,stroke:#64748B,stroke-width:1.5px,color:#0F172A
    classDef fb fill:#FEF3C7,stroke:#D97706,stroke-width:1.8px,color:#78350F,font-weight:bold

    subgraph ROW1["FASE A — PLANIFICACIÓN, EJECUCIÓN Y DIRECCIÓN"]
        direction LR
        subgraph P1["1. PLANIFICACIÓN"]
            direction TB
            P1_N["Proceso 1: Planificación\n(Líder General)"]:::proc
            P1_R["Dueño: Freddy Fernández"]:::role
            P1_A["Agentes: orquestador-sqa\ndisenador-casuistica"]:::ag
            P1_E["Evidencia:\n• PAC v4.0 + Objetivos SMART\n• Especificación ISO 29119 (85 casos)\n• Sprint Fase Dinámica Jira SCRUM"]:::ev
            P1_N --> P1_R --> P1_A --> P1_E
        end
        subgraph P2["2. EJECUCIÓN"]
            direction TB
            P2_N["Proceso 2: Ejecución\n(Todos los 5 Roles)"]:::proc
            P2_R["Dueños: Equipo 11 Completo"]:::role
            P2_A["Agentes: inspector · walkthrough\nautomatizador-pruebas · devops-cicd\npublicador-confluence · redactor-pacs"]:::ag
            P2_E["Evidencia:\n• 29 H-01..29 · 44 celdas WT\n• 85 pruebas (PU+PI+PS) · CI/CD 5 Jobs\n• Anexos A–F publicados"]:::ev
            P2_N --> P2_R --> P2_A --> P2_E
        end
        subgraph P3["3. DIRECCIÓN"]
            direction TB
            P3_N["Proceso 3: Dirección\n(Líder General)"]:::proc
            P3_R["Dueño: Freddy Fernández"]:::role
            P3_A["Agentes: orquestador-sqa\ngestor-jira · redactor-pacs"]:::ag
            P3_E["Evidencia:\n• 92 tickets Jira en 5 roles\n• 38 enlaces Relates · 53.5 h Worklogs\n• Protocolo DAG & Handoffs"]:::ev
            P3_N --> P3_R --> P3_A --> P3_E
        end
        P1 ==> P2 ==> P3
    end

    subgraph ROW2["FASE B — MONITOREO, CONTROL Y EVALUACIÓN"]
        direction LR
        subgraph P4["4. MONITOREO"]
            direction TB
            P4_N["Proceso 4: Monitoreo\n(Líder General + Métricas)"]:::proc
            P4_R["Dueños: Freddy F. + Cristian Barrios"]:::role
            P4_A["Agentes: agente-metricas\ndevops-cicd"]:::ag
            P4_E["Evidencia:\n• Dashboard Live GitHub Pages\n• 23 KPIs (0 Pend.) · JaCoCo 60.36%\n• PEARSON-E2=0.9193 · Teams Cards"]:::ev
            P4_N --> P4_R --> P4_A --> P4_E
        end
        subgraph P5["5. CONTROL"]
            direction TB
            P5_N["Proceso 5: Control\n(Líder General + DevOp)"]:::proc
            P5_R["Dueños: Freddy F. + Leonardo Chacón"]:::role
            P5_A["Agentes: devops-cicd · gestor-jira\nauditor-iso"]:::ag
            P5_E["Evidencia:\n• 0 cambios en SUT (Sistema-Kalamo)\n• Gráfico p (2σ/3σ) · Saneamiento DEF-07\n• Tag sin-remediar-linea-base · Gates CI"]:::ev
            P5_N --> P5_R --> P5_A --> P5_E
        end
        subgraph P6["6. EVALUACIÓN"]
            direction TB
            P6_N["Proceso 6: Evaluación\n(Escriba y Auditor)"]:::proc
            P6_R["Dueño: Naykarid Villegas"]:::role
            P6_A["Agentes: auditor-iso · agente-metricas\ndevops-cicd (Autoeval. 25010+IA)"]:::ag
            P6_E["Evidencia:\n• Auditoría ISO 29119/15289\n• TR-IA-E2=21.05% (ISO 25059/42001)\n• Autoevaluación Ecosistema & Mejora"]:::ev
            P6_N --> P6_R --> P6_A --> P6_E
        end
        P4 ==> P5 ==> P6
    end

    ROW1 ==>|"Datos Reales, Defectos y Ejecución CI/CD"| ROW2
    ROW2 -->|"Cierre de Ciclo y Lecciones Aprendidas"| FB["Ciclo de Mejora Continua (Ciclo 2): Realimentación hacia Proceso 1 (Planificación) — Olas 1 y 2 + MC-01..MC-05"]:::fb
""",
    },
}


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <style>
    * { box-sizing: border-box; }
    body {
      margin: 0;
      padding: 28px;
      background: #ffffff;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    }
    .frame {
      display: inline-block;
      background: #ffffff;
      border: 1.5px solid #cbd5e1;
      border-radius: 12px;
      padding: 24px 28px;
    }
    h1 {
      margin: 0 0 16px 0;
      font-size: 20px;
      color: #0f172a;
      border-bottom: 2.5px solid #1d4ed8;
      padding-bottom: 10px;
    }
    #diagram svg {
      max-width: none !important;
      height: auto !important;
    }
    .footer {
      margin-top: 14px;
      font-size: 12px;
      color: #475569;
      text-align: right;
    }
  </style>
</head>
<body>
  <div class="frame" id="capture-box">
    <h1>__TITLE__</h1>
    <div id="diagram">
      <pre class="mermaid">__MERMAID__</pre>
    </div>
    <div class="footer">Equipo 11 SQA (UCAB 2026-2) · Proyecto Sistema Kálamo · Estándares ISO/IEC/IEEE 42010 &amp; 25010</div>
  </div>
  <script type="module">
    import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs';
    mermaid.initialize({
      startOnLoad: true,
      theme: 'base',
      securityLevel: 'loose',
      themeVariables: {
        fontFamily: 'Segoe UI, Roboto, Arial, sans-serif',
        fontSize: '15px',
        primaryColor: '#eff6ff',
        primaryBorderColor: '#1d4ed8',
        lineColor: '#334155',
        actorBkg: '#eff6ff',
        actorBorder: '#1d4ed8',
        actorTextColor: '#0f172a',
        signalColor: '#0f172a',
        noteBkgColor: '#fef3c7',
        noteBorderColor: '#d97706'
      },
      flowchart: { htmlLabels: true, curve: 'basis', nodeSpacing: 28, rankSpacing: 50, useMaxWidth: false },
      sequence: { actorMargin: 45, messageMargin: 32, boxMargin: 12, useMaxWidth: false }
    });
    await mermaid.run();
    window.__RENDERED__ = true;
  </script>
</body>
</html>
"""


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=CHROME_PATH,
            headless=True,
            args=["--no-sandbox", "--disable-setuid-sandbox"],
        )
        page = browser.new_page(viewport={"width": 3200, "height": 2200}, device_scale_factor=2.0)
        for name, spec in DIAGRAMS.items():
            page_html = (
                HTML_TEMPLATE.replace("__TITLE__", html.escape(spec["title"]))
                .replace("__MERMAID__", html.escape(spec["mermaid"]))
            )
            tmp_html = OUT_DIR / f".{name}.render.html"
            tmp_html.write_text(page_html, encoding="utf-8")
            try:
                page.goto(tmp_html.as_uri(), wait_until="networkidle")
                page.wait_for_function("window.__RENDERED__ === true", timeout=30000)
                page.wait_for_timeout(400)

                svg_outer = page.locator("#diagram svg").first.evaluate("el => el.outerHTML")
                svg_path = OUT_DIR / f"{name}.svg"
                svg_path.write_text(svg_outer, encoding="utf-8")

                png_path = OUT_DIR / f"{name}.png"
                page.locator("#capture-box").screenshot(path=str(png_path))
                box = page.locator("#capture-box").bounding_box()
                print(f"OK {name}: SVG={svg_path.stat().st_size}B | PNG={png_path.stat().st_size}B | box={box['width']:.0f}x{box['height']:.0f}px")
            finally:
                if tmp_html.exists():
                    tmp_html.unlink()
        browser.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
