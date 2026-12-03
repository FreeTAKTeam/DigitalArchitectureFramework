"""DAF 7.0 element icon set: single source of truth.

Every icon is defined once below, on a 24 x 24 grid, as outline + tint:
a 1.75 px round stroke in the domain colour and one key shape filled with
the same colour at 18 %.

    python build_icons.py                 writes svg/ and svg-color/ next to this file
    python build_icons.py --ea            also renders the 16 x 16 EA toolbox icons (needs Edge and Pillow)
    python build_icons.py --shapescripts  also redraws the generated icon parts of shapescripts/DAF7/*.shapescript
    python build_icons.py --canvas ROOT   also writes the Design canvas artboards under ROOT/project/

svg/        currentColor icons, for Dafrion (the app sets the colour per domain or theme)
svg-color/  the same icons with the domain colour baked in, for Sparx EA and other tools
ea/bmp/     16 x 16 24-bit BMP on white, for the EA profile generator (IconPath\\<stereotype>.bmp)
ea/png/     16 x 16 transparent PNG
"""
import math
import os
import sys

STROKE = 1.75
TINT = 0.18

# ---------------------------------------------------------------- domains
DOMAINS = [
    # key, title, stroke, tint (opaque, for svg-color), dark-mode stroke, board file, description
    ("strategy", "Strategy & Portfolio", "#5F7F0C", "#E6F1C2", "#B5D44A", "Strategy.dc.html",
     "Where the enterprise is going and what it invests in: goals, capabilities, value streams and the portfolio that changes them."),
    ("business", "Business & Operating Model", "#1F7A4D", "#D4EEDF", "#5CC98F", "Business.dc.html",
     "Who does the work and how: actors, roles, organisation units, stakeholders, processes, services and events."),
    ("finance", "Finance & Measurement", "#A2570B", "#FBE5C8", "#F0A957", "Finance.dc.html",
     "New in DAF 7.0: periods, contracts and quantities, plus the KPI family that measures performance."),
    ("governance", "Requirements & Governance", "#C0342B", "#FADBD7", "#F27C72", "Governance.dc.html",
     "What must be true and what could go wrong: requirements, features, stories, tests, decisions, risks and issues."),
    ("application", "Application & Digital Engineering", "#5140D8", "#E3E0FD", "#A69BFF", "Application.dc.html",
     "Software as designed and built: logical and physical components, functions, services and the MVC model with rules."),
    ("data", "Data & API", "#1767B8", "#D5E6F8", "#6AAEF0", "Data.dc.html",
     "Information and its contracts: entities, objects and tables, Open API operations and JSON Schema."),
    ("technology", "Technology & Deployment", "#44536A", "#DFE5EE", "#A9B6C9", "Technology.dc.html",
     "Where software runs: deployment models, nodes, clusters, networks, zones, regions, containers and volumes."),
]
DOM = {d[0]: d for d in DOMAINS}


# ---------------------------------------------------------------- shape helpers
# cls: ''   stroke only
#      't'  tint fill + stroke          'tf' tint fill, no stroke
#      'f'  solid fill, no stroke       'd'  dashed stroke     'td' tint + dashed stroke
def P(d, cls=""):
    return ("path", {"d": d}, cls)


def C(cx, cy, r, cls=""):
    return ("circle", {"cx": cx, "cy": cy, "r": r}, cls)


def R(x, y, w, h, rx=0, cls=""):
    a = {"x": x, "y": y, "width": w, "height": h}
    if rx:
        a["rx"] = rx
    return ("rect", a, cls)


def E(cx, cy, rx, ry, cls=""):
    return ("ellipse", {"cx": cx, "cy": cy, "rx": rx, "ry": ry}, cls)


def gear_path(cx=12, cy=12, teeth=8, R_out=9.2, r_in=6.9):
    pts = []
    step = 360 / teeth
    for i in range(teeth):
        a = i * step
        for rad, off in ((r_in, -step * 0.36), (R_out, -step * 0.17), (R_out, step * 0.17), (r_in, step * 0.36)):
            t = math.radians(a + off - 90)
            pts.append((cx + rad * math.cos(t), cy + rad * math.sin(t)))
    return "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + "Z"


WINDOW_HEAD = "M3 9V6a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v3z"
DOC = "M14 3H6.5A1.5 1.5 0 0 0 5 4.5v15A1.5 1.5 0 0 0 6.5 21h11a1.5 1.5 0 0 0 1.5-1.5V8z"
CAL = "M14 21H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v5"


def braces_small(y0):
    return [
        P(f"M10.5 {y0}c-1 0-1.5.5-1.5 1.3v.7c0 .6-.4 1-1 1 .6 0 1 .4 1 1v.7c0 .8.5 1.3 1.5 1.3"),
        P(f"M13.5 {y0}c1 0 1.5.5 1.5 1.3v.7c0 .6.4 1 1 1-.6 0-1 .4-1 1v.7c0 .8-.5 1.3-1.5 1.3"),
    ]


def window(*inner):
    return [P(WINDOW_HEAD, "tf"), R(3, 4, 18, 16, 2), P("M3 9h18")] + list(inner)


# ---------------------------------------------------------------- icons
# (stereotype, display name, domain, shapes)
ICONS = [
    # Strategy & Portfolio
    ("dGoal", "Goal", "strategy", [P("M6 4h11l-2.5 4 2.5 4H6z", "t"), P("M6 21V3.5")]),
    ("dObjective", "Objective", "strategy", [C(12, 12, 7, "t"), C(12, 12, 2.5),
                                             P("M12 2.5v4 M12 17.5v4 M2.5 12h4 M17.5 12h4")]),
    ("dCapability", "Capability", "strategy", [P(gear_path(), "t"), C(12, 12, 3)]),
    ("dBusinessArea", "Business Area", "strategy", [R(3, 3, 18, 18, 2, "t"), P("M3 10h18 M10 10v11")]),
    ("dValueStream", "Value Stream", "strategy", [P("M2.5 6h7l4 6-4 6h-7l4-6z", "t"), P("M13 6h4l4.5 6-4.5 6h-4l4.5-6z")]),
    ("dPrinciple", "Principle", "strategy", [P("M3 8.5 12 3.5l9 5z", "t"), P("M3 20.5h18 M6 11.5v6 M10 11.5v6 M14 11.5v6 M18 11.5v6")]),
    ("dProgram", "Program", "strategy", [P("M3 6.5A1.5 1.5 0 0 1 4.5 5H9l2 2h8.5A1.5 1.5 0 0 1 21 8.5v9a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 17.5z", "t"),
                                         P("M7 11.5h6 M9.5 15h7")]),
    ("dGrowthPackage", "Growth Package", "strategy", [R(3.5, 8, 17, 12.5, 1.5, "t"), P("M3.5 8l2-3.5h13l2 3.5"),
                                                      P("M12 17.5v-6 M9.5 14 12 11.5l2.5 2.5")]),
    ("dInitiative", "Initiative", "strategy", [P("M12 3c2.9 2 4.4 5.1 4.4 9l-1.9 4h-5l-1.9-4c0-3.9 1.5-7 4.4-9z", "t"),
                                               C(12, 10, 1.6), P("M9.5 16 7 18v2.5l3-1.5 M14.5 16l2.5 2v2.5l-3-1.5 M12 18.5V21")]),
    ("dResource", "Resource", "strategy", [R(8.5, 4, 7, 7, 1, "t"), R(4, 13, 7, 7, 1), R(13, 13, 7, 7, 1)]),
    ("dProduct", "Product", "strategy", [P("M12 3l8 4.5v9L12 21l-8-4.5v-9z", "t"), P("M4 7.5l8 4.5 8-4.5 M12 12v9")]),

    # Business & Operating Model
    ("dActor", "Actor", "business", [C(12, 5.5, 2.5, "t"), P("M12 8v7 M6 11h12 M12 15l-4 6 M12 15l4 6")]),
    ("dRole", "Role", "business", [C(12, 12, 9, "t"), C(12, 10, 3),
                                   P("M6.5 18.5c1.2-2.4 3.2-3.5 5.5-3.5s4.3 1.1 5.5 3.5")]),
    ("dSkill", "Skill", "business", [C(12, 9, 5.5, "t"), P("M9.2 13.8 8 21l4-2 4 2-1.2-7.2"), C(12, 9, 1.2, "f")]),
    ("dOrganizationUnit", "Organisation Unit", "business", [R(9, 3, 6, 5, 1, "t"), P("M12 8v3 M5.5 11h13 M5.5 11v3 M12 11v3 M18.5 11v3"),
                                                           R(3, 14, 5, 5, 1), R(9.5, 14, 5, 5, 1), R(16, 14, 5, 5, 1)]),
    ("dStakeholder", "Stakeholder", "business", [C(12, 7, 3.5, "t"), P("M4.5 21c.8-4.3 3.8-7 7.5-7s6.7 2.7 7.5 7"),
                                                 P("M12 14.2l-1.2 2.4 1.2 3.4 1.2-3.4z", "f")]),
    ("dOpinion", "Opinion", "business", [P("M4 5.5A2.5 2.5 0 0 1 6.5 3h11A2.5 2.5 0 0 1 20 5.5v8a2.5 2.5 0 0 1-2.5 2.5H10l-4.5 4v-4H6.5A2.5 2.5 0 0 1 4 13.5z", "t"),
                                         P("M8 8h8 M8 11.5h5")]),
    ("dOpinionInner", "Inner Opinion", "business", [P("M7.5 15a3.5 3.5 0 0 1-.4-6.98 5 5 0 0 1 9.6-1.2A4.1 4.1 0 1 1 17 15z", "t"),
                                                    C(7, 18.6, 1.3), C(4.3, 21, 0.8, "f")]),
    ("dBusinessProcess", "Business Process", "business", [P("M3 8.5h10.5V5L21 12l-7.5 7v-3.5H3z", "t")]),
    ("dBusinessService", "Business Service", "business", [P("M5.5 16.5a6.5 6.5 0 0 1 13 0z", "t"), P("M3.5 19h17 M12 10V7.5 M10.5 7.5h3")]),
    ("dBusinessUseCase", "Business Use Case", "business", [E(12, 12, 9.5, 6.5, "t"), C(12, 9.6, 1.3),
                                                           P("M12 11v2.8 M10 12.2h4 M12 13.8l-1.6 2.2 M12 13.8l1.6 2.2")]),
    ("dEvent", "Event", "business", [P("M3 6h11.5a6 6 0 0 1 0 12H3l4-6z", "t")]),
    ("dActivity", "Activity", "business", [R(3, 6, 18, 12, 4, "t"), P("M8 12h7.5 M13 9.5l2.5 2.5-2.5 2.5")]),
    ("dAction", "Action", "business", [R(3, 6, 18, 12, 4, "t"), P("M13 8.5l-3 4h4l-3 4", "")]),

    # Finance & Measurement
    ("dFinancialPeriod", "Financial Period", "finance", [R(3, 5, 18, 16, 2, "t"), P("M3 9.5h18 M8 3v4 M16 3v4 M8 18v-3 M12 18v-5 M16 18v-2")]),
    ("dCostPeriod", "Cost Period", "finance", [P(CAL), P("M3 10h18 M8 3v4 M16 3v4"), C(17.5, 17.5, 4, "t"), P("M17.5 15.5v4 M16 18l1.5 1.5 1.5-1.5")]),
    ("dRevenuePeriod", "Revenue Period", "finance", [P(CAL), P("M3 10h18 M8 3v4 M16 3v4"), C(17.5, 17.5, 4, "t"), P("M17.5 19.5v-4 M16 17l1.5-1.5 1.5 1.5")]),
    ("dContract", "Contract", "finance", [P("M11 21H6.5A1.5 1.5 0 0 1 5 19.5v-15A1.5 1.5 0 0 1 6.5 3H14l5 5v3 M14 3v5h5"), P("M8 9h3.5 M8 12.5h5"),
                                          C(16.5, 15.5, 3, "t"), P("M15 18.1 14.5 21.5l2-1 2 1-.5-3.4")]),
    ("dQuantityValue", "Quantity", "finance", [R(7, 3.5, 10, 5, 2.5, "t"), P("M12 8.5v3"), R(3, 12, 18, 7, 1.2),
                                               P("M6.5 12v2.5 M10 12v3.5 M13.5 12v2.5 M17 12v3.5")]),
    ("dMeasurementArea", "Measurement Area", "finance", [R(3, 4, 18, 16, 2, "t"), P("M3 8h18 M6 16.5a3 3 0 0 1 6 0 M9 16.5l1.3-1.6 M15 16.5v-3 M18 16.5v-5")]),
    ("dMeasurementCategory", "Measurement Category", "finance", [P("M5 3.5v14.5h3 M5 8h3"), R(8, 5.5, 13, 5, 1, "t"), R(8, 15.5, 13, 5, 1),
                                                                 P("M11.5 5.5v2 M15 5.5v2 M18.5 5.5v2 M11.5 15.5v2 M15 15.5v2 M18.5 15.5v2")]),
    ("dMeasurementGrouping", "Measurement Grouping", "finance", [R(3, 3, 18, 18, 2), R(6, 6.5, 12, 4, 0.8, "t"), R(6, 13.5, 12, 4, 0.8, "t"),
                                                                 P("M9 6.5v1.5 M12 6.5v1.5 M15 6.5v1.5 M9 13.5v1.5 M12 13.5v1.5 M15 13.5v1.5")]),
    ("dMeasurementIndicator", "Measurement Indicator (KPI)", "finance", [P("M3.5 17a8.5 8.5 0 1 1 17 0z", "t"), P("M12 17l3.8-5.2 M6 13.2l1 .6 M12 9v1.2 M18 13.2l-1 .6"),
                                                                        C(12, 17, 1.2, "f")]),

    # Requirements & Governance
    ("dRequirement", "Requirement", "governance", [P(DOC, "t"), P("M14 3v5h5 M8.2 13.2l1.4 1.4 2.4-2.6 M13.8 13.5h2 M8.5 17.5h7")]),
    ("dFeature", "Feature", "governance", [P("M4.5 7.5h4.5a2 2 0 1 1 4 0h4.5v4.5a2 2 0 1 1 0 4v4.5H4.5z", "t")]),
    ("dUserStory", "User Story", "governance", [R(3, 5, 18, 14, 2, "t"), C(8, 10, 1.8), P("M5 15.5c.6-1.6 1.7-2.4 3-2.4s2.4.8 3 2.4 M13.5 10h4 M13.5 13.5h4")]),
    ("dTest", "Test", "governance", [R(5, 4, 14, 17, 2, "t"), R(9, 2.5, 6, 3, 1), P("M8 10.5l1.2 1.2 2.3-2.3 M8 15.5l1.2 1.2 2.3-2.3 M13.5 11h2.5 M13.5 16h2.5")]),
    ("dDecision", "Decision", "governance", [P("M12 3 17 8 12 13 7 8z", "t"), P("M7 8H4v10 M17 8h3v10 M2.5 16.5 4 18l1.5-1.5 M18.5 16.5 20 18l1.5-1.5")]),
    ("dRisk", "Risk", "governance", [P("M10.3 4.2a2 2 0 0 1 3.4 0l7.5 13a2 2 0 0 1-1.7 3H4.5a2 2 0 0 1-1.7-3z", "t"), P("M12 9.5V14"), C(12, 17, 0.95, "f")]),
    ("dIssue", "Issue", "governance", [P("M8.1 3h7.8L21 8.1v7.8L15.9 21H8.1L3 15.9V8.1z", "t"), P("M12 7.5V13"), C(12, 16.3, 0.95, "f")]),

    # Application & Digital Engineering
    ("dLogicalAppComponent", "Logical App Component", "application", [
        P("M8 4.5A1.5 1.5 0 0 1 9.5 3h9A1.5 1.5 0 0 1 20 4.5v15a1.5 1.5 0 0 1-1.5 1.5h-9A1.5 1.5 0 0 1 8 19.5z", "tf"),
        P("M8 7V4.5A1.5 1.5 0 0 1 9.5 3h9A1.5 1.5 0 0 1 20 4.5v15a1.5 1.5 0 0 1-1.5 1.5h-9A1.5 1.5 0 0 1 8 19.5V17 M8 10v4", "d"),
        R(5, 7, 6, 3, 1), R(5, 14, 6, 3, 1)]),
    ("dApplicationComponent", "Application Component", "application", [
        P("M8 4.5A1.5 1.5 0 0 1 9.5 3h9A1.5 1.5 0 0 1 20 4.5v15a1.5 1.5 0 0 1-1.5 1.5h-9A1.5 1.5 0 0 1 8 19.5z", "tf"),
        P("M8 7V4.5A1.5 1.5 0 0 1 9.5 3h9A1.5 1.5 0 0 1 20 4.5v15a1.5 1.5 0 0 1-1.5 1.5h-9A1.5 1.5 0 0 1 8 19.5V17 M8 10v4"),
        R(5, 7, 6, 3, 1), R(5, 14, 6, 3, 1)]),
    ("dApplicationFunction", "Application Function", "application", [P("M5 9l7-5 7 5v11l-7-4-7 4z", "t")]),
    ("dSystem", "System Configuration", "application", [C(9, 7, 2, "t"), C(15, 12, 2, "t"), C(8, 17, 2, "t"),
                                                        P("M4 7h3 M11 7h9 M4 12h9 M17 12h3 M4 17h2 M10 17h10")]),
    ("dPhysicalService", "Physical Service", "application", [R(2.5, 7, 19, 10, 5, "t"), P("M8 12h8 M13.5 9.5 16 12l-2.5 2.5")]),
    ("dController", "Controller", "application", window(P("M7 12.5h9.5 M14.5 10.5l2 2-2 2 M17 16.5H7.5 M9.5 14.5l-2 2 2 2"))),
    ("dView", "View", "application", window(P("M6.5 14.5c1.5-2.4 3.3-3.5 5.5-3.5s4 1.1 5.5 3.5c-1.5 2.4-3.3 3.5-5.5 3.5s-4-1.1-5.5-3.5z"), C(12, 14.5, 1.3, "f"))),
    ("dModelClass", "Model Class", "application", [P("M4 8.5v-4A1.5 1.5 0 0 1 5.5 3h13A1.5 1.5 0 0 1 20 4.5v4z", "tf"), R(4, 3, 16, 18, 1.5),
                                                   P("M4 8.5h16 M4 14.5h16 M7 11.5h7 M7 17.7h5")]),
    ("dRule", "Rule", "application", [P("M2.5 13a2.5 2.5 0 0 0 5 0L5 7.5z", "t"), P("M16.5 13a2.5 2.5 0 0 0 5 0L19 7.5z", "t"),
                                      P("M12 4v16 M8 20h8 M5 7h14")]),
    ("dValue", "Value", "application", [P("M3 12l5-6h11a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H8z", "t"), C(8.5, 12, 1.2, "f")]),
    ("dValueRef", "Value Ref", "application", [P("M3 12l5-6h11a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H8z", "t"), P("M11 15l4.5-4.5 M12 10.5h3.5V14")]),

    # Data & API
    ("dDataEntity", "Data Entity", "data", [E(12, 6, 7.5, 2.75, "t"),
                                            P("M4.5 6v12c0 1.5 3.4 2.75 7.5 2.75s7.5-1.25 7.5-2.75V6 M4.5 12c0 1.5 3.4 2.75 7.5 2.75s7.5-1.25 7.5-2.75")]),
    ("dObject", "Object", "data", [R(3, 6, 18, 12, 2, "t"), P("M7 10.5h10 M7 12.8h10 M9 15.2h6")]),
    ("dTable", "Table", "data", [P(WINDOW_HEAD, "tf"), R(3, 4, 18, 16, 2), P("M3 9h18 M3 14.5h18 M9 9v11 M15 9v11")]),
    ("dAPI", "Open API", "data", [C(12, 12, 2.5, "t"),
                                  P("M8 4H7a2 2 0 0 0-2 2v3.5A2.5 2.5 0 0 1 2.5 12 2.5 2.5 0 0 1 5 14.5V18a2 2 0 0 0 2 2h1"),
                                  P("M16 4h1a2 2 0 0 1 2 2v3.5a2.5 2.5 0 0 0 2.5 2.5 2.5 2.5 0 0 0-2.5 2.5V18a2 2 0 0 1-2 2h-1")]),
    ("dAPIOperation", "API Operation", "data", [R(3, 7, 18, 10, 3, "t"), P("M10 9.5l5 2.5-5 2.5z", "f")]),
    ("dAPIParameter", "API Parameter", "data", [R(11, 6, 10, 12, 2, "t"), P("M3 12h10.5 M10.5 9l3 3-3 3")]),
    ("dAPIResponse", "API Response", "data", [R(3, 6, 10, 12, 2, "t"), P("M10.5 12H21 M18 9l3 3-3 3")]),
    ("dJSON_Schema", "JSON Schema", "data", [P(DOC, "t"), P("M14 3v5h5")] + braces_small(11.5)),
    ("dJSON_SchemaSubSet", "JSON Schema Subset", "data", [P(DOC), P("M14 3v5h5"), R(8, 11, 8, 7, 1, "td")]),
    ("dJSON_Element", "JSON Element", "data", [R(3, 3.5, 8, 5, 1.2, "t"), P("M7 8.5v9.5h5 M7 13h5"), R(12, 11, 9, 4, 1), R(12, 16, 9, 4, 1)]),
    ("dJSON_Attribute", "JSON Attribute", "data", [P("M5 8h5v8H5a2 2 0 0 1-2-2v-4a2 2 0 0 1 2-2z", "tf"), R(3, 8, 18, 8, 2), P("M10 8v8 M13 12h5")]),
    ("dJSON_Type", "JSON Type", "data", [C(7.5, 7.5, 3.5, "t"), R(13, 4, 7, 7, 1), P("M7.5 13.5l4 6.5h-8z"), C(16.5, 16.5, 3.5)]),
    ("dJSON_Datatype", "JSON Data Type", "data", [R(3, 3, 18, 18, 3, "t"), P("M10 7 8.5 17 M15.5 7 14 17 M6.5 10h11 M6 14h11")]),

    # Technology & Deployment
    ("dDeploymentModel", "Deployment Model", "technology", [P("M12 3l9 4.5-9 4.5-9-4.5z", "t"), P("M3 12l9 4.5 9-4.5 M3 16.5 12 21l9-4.5")]),
    ("dDeploymentNode", "Node", "technology", [R(4, 8, 12, 12, 0, "t"), P("M4 8l4-4h12l-4 4 M16 20l4-4V4")]),
    ("dLocation", "Location", "technology", [P("M12 21s-6.5-6-6.5-11a6.5 6.5 0 0 1 13 0c0 5-6.5 11-6.5 11z", "t"), C(12, 10, 2.3)]),
    ("dNetwork", "Network", "technology", [P("M7 5h10 M5 7v10 M19 7v10 M7 19h10 M6.5 6.5l11 11"), C(5, 5, 2, "t"), C(19, 5, 2, "t"), C(5, 19, 2, "t"), C(19, 19, 2, "t")]),
    ("dSubNetwork", "Sub Network", "technology", [R(2.5, 2.5, 19, 19, 2.5, "d"), P("M9.6 8h4.8 M9.6 16h4.8 M8 9.6v4.8 M16 9.6v4.8"),
                                                 C(8, 8, 1.6, "t"), C(16, 8, 1.6, "t"), C(8, 16, 1.6, "t"), C(16, 16, 1.6, "t")]),
    ("dIPRange", "IP Range", "technology", [R(5, 6, 14, 12, 0, "tf"), P("M7.5 6H5v12h2.5 M16.5 6H19v12h-2.5"),
                                           C(9, 12, 1, "f"), C(12, 12, 1, "f"), C(15, 12, 1, "f")]),
    ("dSecurityGroup", "Security Group", "technology", [P("M12 3l7.5 3v5.5c0 4.6-3.2 8.2-7.5 9.5-4.3-1.3-7.5-4.9-7.5-9.5V6z", "t"), P("M9 12l2 2 4-4")]),
    ("dCluster", "Cluster", "technology", [R(2.5, 4, 19, 16, 3, "t"), R(6, 7.5, 5, 4, 0.8), R(13, 7.5, 5, 4, 0.8), R(6, 13, 5, 4, 0.8), R(13, 13, 5, 4, 0.8)]),
    ("dPublicCluster", "Public Cluster", "technology", [P("M7 19a4.5 4.5 0 0 1-.6-8.96A6 6 0 0 1 17.8 9 4.5 4.5 0 0 1 17 19z", "t"),
                                                        R(8.5, 12.5, 3, 3, 0.6), R(12.5, 12.5, 3, 3, 0.6)]),
    ("dOnPremise", "On Premise Node", "technology", [R(5, 3, 14, 18, 1.5, "t"), P("M9 7h2 M13 7h2 M9 11h2 M13 11h2 M9 15h2 M13 15h2 M10.5 21v-2.5h3V21")]),
    ("dRegion", "Region", "technology", [C(12, 12, 9, "t"), P("M3 12h18 M12 3c2.5 2.6 3.8 5.6 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3z")]),
    ("dZone", "Zone", "technology", [P("M3 6l6-2.5 6 2.5 6-2.5v14.5l-6 2.5-6-2.5-6 2.5z", "t"), P("M9 3.5V18 M15 6v14.5")]),
    ("dContainer", "Container", "technology", [R(3, 6, 18, 12, 1.5, "t"), P("M7 9v6 M10.5 9v6 M14 9v6 M17.5 9v6")]),
    ("dVolume", "Volume", "technology", [R(3, 13, 18, 7, 2, "t"), P("M5 13l2.5-8h9l2.5 8 M6.5 16.5h5"), C(17, 16.5, 0.95, "f")]),
]

HERITAGE = ["dCapability", "dActor", "dRole", "dBusinessProcess", "dDataEntity", "dRisk", "dNetwork", "dProduct"]


# ---------------------------------------------------------------- rendering
def fmt(v):
    if isinstance(v, float):
        s = f"{v:.2f}".rstrip("0").rstrip(".")
        return s
    return str(v)


def shape_xml(shape, stroke, tint, tint_opacity):
    tag, attrs, cls = shape
    a = " ".join(f'{k}="{fmt(v)}"' for k, v in attrs.items())
    extra = ""
    if cls in ("t", "td"):
        extra = f' fill="{tint}"' + (f' fill-opacity="{tint_opacity}"' if tint_opacity else "")
    elif cls == "tf":
        extra = f' fill="{tint}" stroke="none"' + (f' fill-opacity="{tint_opacity}"' if tint_opacity else "")
    elif cls == "f":
        extra = f' fill="{stroke}" stroke="none"'
    if cls in ("d", "td"):
        extra += ' stroke-dasharray="3 2.25"'
    return f"<{tag} {a}{extra}></{tag}>"


def svg(icon, mode="file", size=24, label=None):
    """mode 'file': currentColor + tint opacity; 'color': baked domain colours; 'html': inline, currentColor."""
    name, title, dom, shapes = icon
    d = DOM[dom]
    if mode == "color":
        stroke, tint, op = d[2], d[3], None
    else:
        stroke, tint, op = "currentColor", "currentColor", TINT
    ordered = [s for s in shapes if s[2] == "tf"] + [s for s in shapes if s[2] != "tf"]
    body = "".join(shape_xml(s, stroke, tint, op) for s in ordered)
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="{stroke}" stroke-width="{STROKE}" stroke-linecap="round" stroke-linejoin="round"')
    if mode == "html":
        if label:
            head += f' role="img" aria-label="{label}"'
        else:
            head += ' aria-hidden="true"'
        return head + ">" + body + "</svg>"
    return head + f'>\n  <title>{title} ({name})</title>\n  ' + body + "\n</svg>\n"


def write_files(base):
    for sub, mode in (("svg", "file"), ("svg-color", "color")):
        os.makedirs(os.path.join(base, sub), exist_ok=True)
        for icon in ICONS:
            with open(os.path.join(base, sub, icon[0] + ".svg"), "w", encoding="utf-8", newline="\n") as f:
                f.write(svg(icon, mode))


# ---------------------------------------------------------------- canvas artboards
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&amp;family=Space+Grotesk:wght@500;600;700&amp;display=swap">')
INK, MUTED, LINE, PAPER = "#16181D", "#5B6170", "#E4E6EB", "#F6F7F9"


def page(title, body, props, w, h):
    props = dict(props)
    props["$preview"] = {"width": w, "height": h}
    import json
    pj = json.dumps(props).replace("&", "&amp;").replace("'", "&#39;")
    rv = ", ".join(f"{k}: this.props.{k} ?? {json.dumps(v['default'])}" for k, v in props.items() if not k.startswith("$"))
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
{FONTS}
<style>
body{{margin:0}}
a{{color:#3F4656}}a:hover{{color:#16181D}}
</style>
</helmet>
{body}
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{pj}'>
class Component extends DCLogic {{
renderVals() {{
return {{ {rv} }};
}}
}}
</script>
</body>
</html>
"""


def board_height(n):
    rows = math.ceil(n / 6)
    return 300 + rows * 236 + (rows - 1) * 16


def domain_board(dom):
    key, title, stroke, tint, dark, fname, desc = dom
    icons = [i for i in ICONS if i[2] == key]
    w, h = 1280, board_height(len(icons))
    cells = []
    for ic in icons:
        cells.append(
            f'<div style="background: #FFFFFF; border: 1px solid {LINE}; border-radius: 14px; padding: 24px 16px 18px; display: flex; flex-direction: column; align-items: center; gap: 14px">'
            f'<div style="width: 112px; height: 112px; border-radius: 12px; background: {PAPER}; display: flex; align-items: center; justify-content: center">{svg(ic, "html", 64, ic[1])}</div>'
            f'<div style="display: flex; align-items: center; gap: 14px; height: 24px">{svg(ic, "html", 24)}{svg(ic, "html", 16)}</div>'
            f'<div style="display: flex; flex-direction: column; align-items: center; gap: 2px; text-align: center">'
            f'<div style="font-family: Inter, sans-serif; font-size: 14px; font-weight: 600; color: {INK}; line-height: 1.3">{ic[1]}</div>'
            f'<div style="font-family: ui-monospace, Consolas, monospace; font-size: 12px; color: {MUTED}">{ic[0]}</div>'
            f'</div></div>')
    body = f"""<div style="width: {w}px; height: {h}px; box-sizing: border-box; padding: 56px 64px; background: {PAPER}; font-family: Inter, sans-serif; color: {INK}; display: flex; flex-direction: column; gap: 36px">
<div style="display: flex; align-items: flex-end; justify-content: space-between; gap: 32px">
<div style="display: flex; flex-direction: column; gap: 10px; max-width: 760px">
<div style="display: flex; align-items: center; gap: 10px; font-size: 13px; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; color: {MUTED}"><span style="width: 12px; height: 12px; border-radius: 3px; background: {{{{accent}}}}"></span>DAF 7.0 icons · {len(icons)} elements</div>
<h1 style="margin: 0; font-family: 'Space Grotesk', Inter, sans-serif; font-size: 44px; font-weight: 600; letter-spacing: -0.01em; line-height: 1.1">{title}</h1>
<p style="margin: 0; font-size: 16px; line-height: 1.55; color: {MUTED}">{desc}</p>
</div>
<div style="display: flex; gap: 8px; font-family: ui-monospace, Consolas, monospace; font-size: 12px; color: {MUTED}">
<div style="display: flex; align-items: center; gap: 8px; background: #FFFFFF; border: 1px solid {LINE}; border-radius: 8px; padding: 8px 12px"><span style="width: 14px; height: 14px; border-radius: 4px; background: {stroke}"></span>stroke {stroke}</div>
<div style="display: flex; align-items: center; gap: 8px; background: #FFFFFF; border: 1px solid {LINE}; border-radius: 8px; padding: 8px 12px"><span style="width: 14px; height: 14px; border-radius: 4px; background: {tint}; box-shadow: inset 0 0 0 1px rgba(0,0,0,0.06)"></span>tint {tint}</div>
</div>
</div>
<div style="display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 16px; color: {{{{accent}}}}">
{chr(10).join(cells)}
</div>
</div>"""
    props = {"accent": {"editor": "color", "default": stroke, "options": [stroke, dark, INK]}}
    return fname, page(f"{title} icons", body, props, w, h), w, h


def keyline_svg(icon, size=264):
    grid = "".join(f'<path d="M{i} 0V24 M0 {i}H24" stroke="#D9DCE3" stroke-width="0.04"></path>' for i in range(1, 24))
    shapes = [s for s in icon[3] if s[2] == "tf"] + [s for s in icon[3] if s[2] != "tf"]
    body = "".join(shape_xml(s, "currentColor", "currentColor", TINT) for s in shapes)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" role="img" aria-label="Capability icon on the 24 pixel keyline grid">'
            f'<rect x="0" y="0" width="24" height="24" fill="#FFFFFF"></rect>{grid}'
            f'<rect x="2" y="2" width="20" height="20" stroke="#F08A7E" stroke-width="0.06" stroke-dasharray="0.3 0.3"></rect>'
            f'<circle cx="12" cy="12" r="10" stroke="#7FA7E6" stroke-width="0.05"></circle>'
            f'<g stroke="currentColor" stroke-width="{STROKE}" stroke-linecap="round" stroke-linejoin="round">{body}</g></svg>')


def tree_row(icon_id, label, depth, color, text):
    ic = next(i for i in ICONS if i[0] == icon_id)
    return (f'<div style="display: flex; align-items: center; gap: 8px; height: 28px; padding-left: {12 + depth * 18}px; font-size: 13px; color: {text}">'
            f'<span style="display: flex; color: {color}">{svg(ic, "html", 16)}</span>{label}</div>')


TREE = [
    ("dGoal", "Grow digital revenue 20 %", 0, "strategy"),
    ("dObjective", "Launch self-service by Q3", 1, "strategy"),
    ("dCapability", "Customer Onboarding", 1, "strategy"),
    ("dBusinessProcess", "Verify customer identity", 2, "business"),
    ("dRole", "Onboarding Agent", 2, "business"),
    ("dMeasurementIndicator", "Time to activate", 2, "finance"),
    ("dInitiative", "Digital onboarding", 0, "strategy"),
    ("dCostPeriod", "FY27 Capex", 1, "finance"),
    ("dRisk", "KYC vendor lock-in", 1, "governance"),
    ("dApplicationComponent", "Onboarding Portal", 0, "application"),
    ("dController", "SignupController", 1, "application"),
    ("dDataEntity", "Customer", 1, "data"),
    ("dAPI", "Onboarding API", 1, "data"),
    ("dContainer", "portal-web", 1, "technology"),
]


def main_board(strip_url):
    w, h = 1280, 2280
    cap = next(i for i in ICONS if i[0] == "dCapability")
    counts = {d[0]: sum(1 for i in ICONS if i[2] == d[0]) for d in DOMAINS}
    dom_cards = []
    for d in DOMAINS:
        samples = [i for i in ICONS if i[2] == d[0]][:4]
        dom_cards.append(
            f'<a href="{d[5]}" style="text-decoration: none; color: {INK}; background: #FFFFFF; border: 1px solid {LINE}; border-radius: 14px; padding: 20px; display: flex; flex-direction: column; gap: 14px">'
            f'<div style="display: flex; gap: 10px; color: {d[2]}">{"".join(svg(s, "html", 28) for s in samples)}</div>'
            f'<div style="display: flex; flex-direction: column; gap: 4px"><div style="font-size: 16px; font-weight: 600">{d[1]}</div>'
            f'<div style="font-size: 13px; color: {MUTED}">{counts[d[0]]} icons</div></div>'
            f'<div style="display: flex; gap: 6px; font-family: ui-monospace, Consolas, monospace; font-size: 11px; color: {MUTED}">'
            f'<span style="display: flex; align-items: center; gap: 5px"><span style="width: 12px; height: 12px; border-radius: 3px; background: {d[2]}"></span>{d[2]}</span>'
            f'<span style="display: flex; align-items: center; gap: 5px"><span style="width: 12px; height: 12px; border-radius: 3px; background: {d[3]}; box-shadow: inset 0 0 0 1px rgba(0,0,0,0.08)"></span>{d[3]}</span></div></a>')
    new_row = "".join(
        f'<div style="width: 120px; display: flex; justify-content: center; color: {DOM[i[2]][2]}">{svg(i, "html", 64, i[1])}</div>'
        for i in (next(x for x in ICONS if x[0] == n) for n in HERITAGE))
    labels = "".join(
        f'<div style="width: 120px; text-align: center; font-family: ui-monospace, Consolas, monospace; font-size: 11px; color: {MUTED}">{n}</div>' for n in HERITAGE)
    light = "".join(tree_row(a, b, c, DOM[d][2], INK) for a, b, c, d in TREE)
    dark = "".join(tree_row(a, b, c, DOM[d][4], "#E6E8EE") for a, b, c, d in TREE)
    spec = [
        ("Grid", "24 × 24 px, live area 20 × 20 (2 px padding)"),
        ("Stroke", f"{STROKE} px, round caps and joins, never scaled"),
        ("Tint", "One key shape filled with the stroke colour at 18 %"),
        ("Corners", "1–2 px radius on boxes; circles for people, gears and targets"),
        ("Colour", "currentColor in svg/, baked domain colour in svg-color/"),
        ("Sizes", "16 (model tree), 20, 24 (toolbar), 32, 48 (palette)"),
    ]
    spec_rows = "".join(
        f'<div style="display: grid; grid-template-columns: 96px minmax(0, 1fr); gap: 16px; padding: 14px 0; border-top: 1px solid {LINE}">'
        f'<div style="font-size: 13px; font-weight: 600; color: {INK}">{a}</div><div style="font-size: 14px; color: {MUTED}; line-height: 1.5">{b}</div></div>'
        for a, b in spec)
    strip = (f'<img src="{strip_url}" alt="The eight original DAF 6 icons: Capability, Actor, Role, Business Process, Data Entity, Risk, Network and Product" style="width: 960px; height: 88px; display: block">'
             if strip_url else
             f'<div style="width: 960px; height: 88px; border: 1px dashed {LINE}; display: flex; align-items: center; justify-content: center; color: {MUTED}">[Original DAF 6 icons]</div>')
    sec = "font-family: 'Space Grotesk', Inter, sans-serif; font-size: 26px; font-weight: 600; margin: 0"
    body = f"""<div style="width: {w}px; height: {h}px; box-sizing: border-box; padding: 72px 64px; background: {PAPER}; font-family: Inter, sans-serif; color: {INK}; display: flex; flex-direction: column; gap: 64px">
<div style="display: flex; flex-direction: column; gap: 18px; max-width: 900px">
<div style="font-size: 13px; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; color: {MUTED}">Digital Architecture Framework 7.0 · for Dafrion</div>
<h1 style="margin: 0; font-family: 'Space Grotesk', Inter, sans-serif; font-size: 64px; font-weight: 600; letter-spacing: -0.02em; line-height: 1.02">Element icon set</h1>
<p style="margin: 0; font-size: 19px; line-height: 1.55; color: {MUTED}">One icon for each of the {len(ICONS)} element stereotypes in the DAF 7.0 profile. They keep the DAF 6 metaphors and domain colours, redrawn on one grid with one stroke so they read as a family in Dafrion and in Sparx EA.</p>
<div style="display: flex; gap: 12px; margin-top: 6px">
<div style="background: #FFFFFF; border: 1px solid {LINE}; border-radius: 10px; padding: 12px 16px"><div style="font-family: 'Space Grotesk', sans-serif; font-size: 26px; font-weight: 600">{len(ICONS)}</div><div style="font-size: 13px; color: {MUTED}">element icons</div></div>
<div style="background: #FFFFFF; border: 1px solid {LINE}; border-radius: 10px; padding: 12px 16px"><div style="font-family: 'Space Grotesk', sans-serif; font-size: 26px; font-weight: 600">{len(DOMAINS)}</div><div style="font-size: 13px; color: {MUTED}">domains, one colour each</div></div>
<div style="background: #FFFFFF; border: 1px solid {LINE}; border-radius: 10px; padding: 12px 16px"><div style="font-family: 'Space Grotesk', sans-serif; font-size: 26px; font-weight: 600">24 px</div><div style="font-size: 13px; color: {MUTED}">grid, {STROKE} px stroke</div></div>
<div style="background: #FFFFFF; border: 1px solid {LINE}; border-radius: 10px; padding: 12px 16px"><div style="font-family: 'Space Grotesk', sans-serif; font-size: 26px; font-weight: 600">SVG</div><div style="font-size: 13px; color: {MUTED}">currentColor and colour</div></div>
</div>
</div>
<div style="display: flex; flex-direction: column; gap: 24px">
<h2 style="{sec}">Construction</h2>
<div style="display: flex; gap: 48px; align-items: flex-start">
<div style="display: flex; flex-direction: column; gap: 10px; color: {DOM['strategy'][2]}">
<div style="border: 1px solid {LINE}; border-radius: 12px; overflow: hidden; width: 264px; height: 264px">{keyline_svg(cap)}</div>
<div style="font-size: 12px; color: {MUTED}">Capability on the keyline grid: red = live area, blue = circle keyline</div>
</div>
<div style="display: flex; flex-direction: column; flex: 1; border-bottom: 1px solid {LINE}">{spec_rows}</div>
</div>
</div>
<div style="display: flex; flex-direction: column; gap: 24px">
<h2 style="{sec}">Domains</h2>
<div style="display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 16px">
{"".join(dom_cards)}
</div>
</div>
<div style="display: flex; flex-direction: column; gap: 24px">
<h2 style="{sec}">From DAF 6 to DAF 7</h2>
<div style="background: #FFFFFF; border: 1px solid {LINE}; border-radius: 14px; padding: 28px 32px; display: flex; flex-direction: column; gap: 14px">
<div style="font-size: 12px; font-weight: 600; letter-spacing: 0.06em; text-transform: uppercase; color: {MUTED}">DAF 6 (Icons/SVG)</div>
{strip}
<div style="font-size: 12px; font-weight: 600; letter-spacing: 0.06em; text-transform: uppercase; color: {MUTED}; margin-top: 10px">DAF 7 (Icons/DAF7/svg)</div>
<div style="display: flex; height: 88px; align-items: center">{new_row}</div>
<div style="display: flex">{labels}</div>
</div>
</div>
<div style="display: flex; flex-direction: column; gap: 24px">
<h2 style="{sec}">At 16 px in a model tree</h2>
<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px">
<div style="background: #FFFFFF; border: 1px solid {LINE}; border-radius: 14px; padding: 16px 8px">{light}</div>
<div style="background: #15181F; border-radius: 14px; padding: 16px 8px">{dark}</div>
</div>
</div>
</div>"""
    return "Main.dc.html", page("DAF 7.0 element icon set", body, {}, w, h), w, h


def write_canvas(root, strip_url):
    import json
    from datetime import datetime, timezone
    proj = os.path.join(root, "project")
    os.makedirs(proj, exist_ok=True)
    boards, order = {}, []
    fname, html, w, h = main_board(strip_url)
    with open(os.path.join(proj, fname), "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    boards[fname] = {"x": 0, "y": 0, "w": w, "h": h, "title": "DAF 7.0 icon set: overview"}
    order.append(fname)
    cols = {0: 1360, 1: 2720}
    ys = {0: 0, 1: 0}
    for n, d in enumerate(DOMAINS):
        fname, html, w, h = domain_board(d)
        c = 0 if n < 4 else 1
        with open(os.path.join(proj, fname), "w", encoding="utf-8", newline="\n") as f:
            f.write(html)
        boards[fname] = {"x": cols[c], "y": ys[c], "w": w, "h": h, "title": d[1]}
        ys[c] += h + 120
        order.append(fname)
    index = {"v": 3, "createdOnFiles": {"v": 1, "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")},
             "title": "DAF 7.0 Icon Set for Dafrion", "launch": {"view": "canvas"}, "pages": [],
             "boards": boards, "order": order, "notes": {}, "designSystems": []}
    with open(os.path.join(proj, "canvas.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(index, f, indent=1)


# ---------------------------------------------------------------- EA shape scripts
# The DAF 7 icons are drawn natively in the EA shape scripts (no Image Library bitmaps).
# A shape script marks each generated part with
#     // <daf7icon box="x0,y0,x1,y1" pen="1">
#     // </daf7icon>
# and `python build_icons.py --shapescripts` redraws everything between the markers.
import re

_TOKEN = re.compile(r"[MmLlHhVvCcSsAaZz]|-?(?:\d+\.?\d*|\.\d+)")
_K = 0.5522847498


def _arc_to_beziers(x1, y1, rx, ry, phi, fa, fs, x2, y2):
    """SVG endpoint arc -> list of cubic segments (c1x, c1y, c2x, c2y, x, y)."""
    if rx == 0 or ry == 0:
        return [(x1, y1, x2, y2, x2, y2)]
    phi = math.radians(phi)
    cp, sp = math.cos(phi), math.sin(phi)
    dx, dy = (x1 - x2) / 2, (y1 - y2) / 2
    x1p, y1p = cp * dx + sp * dy, -sp * dx + cp * dy
    rx, ry = abs(rx), abs(ry)
    lam = (x1p ** 2) / (rx ** 2) + (y1p ** 2) / (ry ** 2)
    if lam > 1:
        rx, ry = rx * math.sqrt(lam), ry * math.sqrt(lam)
    num = rx ** 2 * ry ** 2 - rx ** 2 * y1p ** 2 - ry ** 2 * x1p ** 2
    den = rx ** 2 * y1p ** 2 + ry ** 2 * x1p ** 2
    co = math.sqrt(max(0, num / den)) * (-1 if fa == fs else 1)
    cxp, cyp = co * rx * y1p / ry, -co * ry * x1p / rx
    cx = cp * cxp - sp * cyp + (x1 + x2) / 2
    cy = sp * cxp + cp * cyp + (y1 + y2) / 2

    def ang(ux, uy, vx, vy):
        a = math.atan2(ux * vy - uy * vx, ux * vx + uy * vy)
        return a

    t1 = ang(1, 0, (x1p - cxp) / rx, (y1p - cyp) / ry)
    dt = ang((x1p - cxp) / rx, (y1p - cyp) / ry, (-x1p - cxp) / rx, (-y1p - cyp) / ry)
    if not fs and dt > 0:
        dt -= 2 * math.pi
    elif fs and dt < 0:
        dt += 2 * math.pi
    n = max(1, math.ceil(abs(dt) / (math.pi / 2) - 1e-9))
    d = dt / n
    k = 4 / 3 * math.tan(d / 4)
    segs = []

    def pt(t):
        x, y = rx * math.cos(t), ry * math.sin(t)
        return cp * x - sp * y + cx, sp * x + cp * y + cy

    def dpt(t):
        x, y = -rx * math.sin(t), ry * math.cos(t)
        return cp * x - sp * y, sp * x + cp * y

    t = t1
    for _ in range(n):
        p0, p3 = pt(t), pt(t + d)
        d0, d3 = dpt(t), dpt(t + d)
        segs.append((p0[0] + k * d0[0], p0[1] + k * d0[1], p3[0] - k * d3[0], p3[1] - k * d3[1], p3[0], p3[1]))
        t += d
    return segs


def _path_ops(d):
    """SVG path data -> absolute ops: ('M',x,y) ('L',x,y) ('C',x1,y1,x2,y2,x,y) ('Z',)."""
    toks = _TOKEN.findall(d)
    ops, i, cmd = [], 0, None
    x = y = sx = sy = 0.0
    last_c2 = None

    def num():
        nonlocal i
        v = float(toks[i])
        i += 1
        return v

    while i < len(toks):
        if re.match(r"[A-Za-z]", toks[i]):
            cmd = toks[i]
            i += 1
        rel = cmd.islower()
        c = cmd.upper()
        if c == "Z":
            ops.append(("Z",))
            x, y = sx, sy
            last_c2 = None
            continue
        if c == "M":
            nx, ny = num(), num()
            x, y = (x + nx, y + ny) if rel else (nx, ny)
            sx, sy = x, y
            ops.append(("M", x, y))
            cmd = "l" if rel else "L"
            last_c2 = None
        elif c in "LHV":
            if c == "L":
                nx, ny = num(), num()
                x, y = (x + nx, y + ny) if rel else (nx, ny)
            elif c == "H":
                nx = num()
                x = x + nx if rel else nx
            else:
                ny = num()
                y = y + ny if rel else ny
            ops.append(("L", x, y))
            last_c2 = None
        elif c in "CS":
            if c == "C":
                a = [num() for _ in range(6)]
                if rel:
                    a = [a[0] + x, a[1] + y, a[2] + x, a[3] + y, a[4] + x, a[5] + y]
            else:
                b = [num() for _ in range(4)]
                if rel:
                    b = [b[0] + x, b[1] + y, b[2] + x, b[3] + y]
                c1 = (2 * x - last_c2[0], 2 * y - last_c2[1]) if last_c2 else (x, y)
                a = [c1[0], c1[1]] + b
            ops.append(("C", *a))
            last_c2 = (a[2], a[3])
            x, y = a[4], a[5]
        elif c == "A":
            rx, ry, phi, fa, fs, nx, ny = [num() for _ in range(7)]
            if rel:
                nx, ny = x + nx, y + ny
            for s in _arc_to_beziers(x, y, rx, ry, phi, int(fa), int(fs), nx, ny):
                ops.append(("C", *s))
            x, y = nx, ny
            last_c2 = None
    return ops


def _ellipse_ops(cx, cy, rx, ry):
    k = _K
    return [("M", cx + rx, cy),
            ("C", cx + rx, cy + k * ry, cx + k * rx, cy + ry, cx, cy + ry),
            ("C", cx - k * rx, cy + ry, cx - rx, cy + k * ry, cx - rx, cy),
            ("C", cx - rx, cy - k * ry, cx - k * rx, cy - ry, cx, cy - ry),
            ("C", cx + k * rx, cy - ry, cx + rx, cy - k * ry, cx + rx, cy), ("Z",)]


def _rect_ops(x, y, w, h, r):
    if not r:
        return [("M", x, y), ("L", x + w, y), ("L", x + w, y + h), ("L", x, y + h), ("Z",)]
    k = r * (1 - _K)
    return [("M", x + r, y), ("L", x + w - r, y), ("C", x + w - k, y, x + w, y + k, x + w, y + r),
            ("L", x + w, y + h - r), ("C", x + w, y + h - k, x + w - k, y + h, x + w - r, y + h),
            ("L", x + r, y + h), ("C", x + k, y + h, x, y + h - k, x, y + h - r),
            ("L", x, y + r), ("C", x, y + k, x + k, y, x + r, y), ("Z",)]


def _shape_ops(shape):
    tag, a, _ = shape
    if tag == "path":
        return _path_ops(a["d"])
    if tag == "circle":
        return _ellipse_ops(a["cx"], a["cy"], a["r"], a["r"])
    if tag == "ellipse":
        return _ellipse_ops(a["cx"], a["cy"], a["rx"], a["ry"])
    return _rect_ops(a["x"], a["y"], a["width"], a["height"], a.get("rx", 0))


def _rgb(hexcol):
    h = hexcol.lstrip("#")
    return ",".join(str(int(h[i:i + 2], 16)) for i in (0, 2, 4))


def shapescript_icon(stereotype, box=(0, 0, 100, 100), pen=1, indent="\t"):
    """EA shape script commands drawing the DAF 7 icon of `stereotype` inside `box` (0-100 units)."""
    icon = next(i for i in ICONS if i[0] == stereotype)
    d = DOM[icon[2]]
    stroke, tint = _rgb(d[2]), _rgb(d[3])
    x0, y0, x1, y1 = box
    sx, sy = (x1 - x0) / 24, (y1 - y0) / 24

    def p(px, py):
        return f"{round(x0 + px * sx)},{round(y0 + py * sy)}"

    out = [f"SetPenWidth({pen});"]
    shapes = [s for s in icon[3] if s[2] == "tf"] + [s for s in icon[3] if s[2] != "tf"]
    for s in shapes:
        cls = s[2]
        if cls in ("t", "td"):
            out += [f"SetPenColor({stroke});", f"SetFillColor({tint});"]
            finish = "FillAndStrokePath();"
        elif cls == "tf":
            out += [f"SetPenColor({tint});", f"SetFillColor({tint});"]
            finish = "FillAndStrokePath();"
        elif cls == "f":
            out += [f"SetPenColor({stroke});", f"SetFillColor({stroke});"]
            finish = "FillAndStrokePath();"
        else:
            out += [f"SetPenColor({stroke});"]
            finish = "StrokePath();"
        if cls in ("d", "td"):
            out.append('SetLineStyle("dash");')
        out.append("StartPath();")
        start = None
        for op in _shape_ops(s):
            if op[0] == "M":
                start = (op[1], op[2])
                out.append(f"MoveTo({p(op[1], op[2])});")
            elif op[0] == "L":
                out.append(f"LineTo({p(op[1], op[2])});")
            elif op[0] == "C":
                out.append(f"BezierTo({p(op[1], op[2])},{p(op[3], op[4])},{p(op[5], op[6])});")
            else:
                out.append(f"LineTo({p(*start)});")
        out += ["EndPath();", finish]
        if cls in ("d", "td"):
            out.append('SetLineStyle("solid");')
    out += ["SetPenWidth(1);", "SetPenColor(GetUserBorderColor());", "SetFillColor(GetUserFillColor());"]
    return "\n".join(indent + line for line in out)


_MARK = re.compile(r'(?m)^([ \t]*)// <daf7icon box="([\d.,\- ]+)" pen="(\d+)">[^\n]*\n.*?^[ \t]*// </daf7icon>[^\n]*$', re.S)


def fill_shapescript(stereotype, text):
    """Redraw every <daf7icon> marker block of a shape script."""
    def rep(m):
        ind, box, pen = m.group(1), tuple(float(v) for v in m.group(2).split(",")), int(m.group(3))
        return (f'{ind}// <daf7icon box="{m.group(2)}" pen="{pen}"> generated by Icons/DAF7/build_icons.py, do not edit\n'
                + shapescript_icon(stereotype, box, pen, ind) + f"\n{ind}// </daf7icon>")
    return _MARK.sub(rep, text)


def write_shapescripts(folder):
    """Refill the generated parts of shapescripts/DAF7/<stereotype>.shapescript."""
    names = {i[0] for i in ICONS}
    n = 0
    for f in sorted(os.listdir(folder)):
        st = f.rsplit(".", 1)[0]
        if not f.endswith(".shapescript") or st not in names:
            continue
        path = os.path.join(folder, f)
        with open(path, encoding="utf-8") as h:
            text = h.read()
        new = fill_shapescript(st, text)
        if new != text:
            with open(path, "w", encoding="utf-8", newline="\n") as h:
                h.write(new)
        n += 1
    return n


def ea_image_xml(script):
    """The `_image` attribute value EA stores for a shape script: a zip holding str.dat (UTF-16LE), base64."""
    import base64
    import io
    import zipfile
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("str.dat", script.replace("\n", "\r\n").encode("utf-16-le"))
    return ('<Image type="EAShapeScript 1.0" xmlns:dt="urn:schemas-microsoft-com:datatypes" dt:dt="bin.base64">'
            + base64.b64encode(buf.getvalue()).decode("ascii") + "</Image>")


EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"


def write_ea(base, size=16):
    """16 x 16 toolbox icons for the EA profile generator, which reads IconPath\\<stereotype>.bmp.

    Each colour SVG is rendered by headless Edge at its real size (no downscaling), then saved as
    ea/png/<stereotype>.png (transparent) and ea/bmp/<stereotype>.bmp (24-bit, on white, like the DAF 6 files).
    """
    import subprocess
    import tempfile
    from PIL import Image

    cols, pitch = 10, size + 8
    rows = math.ceil(len(ICONS) / cols)
    cells = []
    for n, icon in enumerate(ICONS):
        x, y = 4 + (n % cols) * pitch, 4 + (n // cols) * pitch
        cells.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{size}px;height:{size}px">{svg(icon, "color", size)}</div>')
    work = tempfile.mkdtemp(prefix="daf7-ea-")
    sheet, shot = os.path.join(work, "sheet.html"), os.path.join(work, "sheet.png")
    with open(sheet, "w", encoding="utf-8") as f:
        f.write('<!doctype html><html><body style="margin:0;background:transparent">' + "".join(cells) + "</body></html>")
    w, h = max(640, cols * pitch + 8), max(400, rows * pitch + 8)
    cmd = [EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
           "--default-background-color=00000000", f"--user-data-dir={os.path.join(work, 'profile')}",
           f"--window-size={w},{h}", f"--screenshot={shot}", "file:///" + sheet.replace("\\", "/")]
    try:
        subprocess.run(cmd, timeout=60, capture_output=True)
    except subprocess.TimeoutExpired:
        pass  # Edge sometimes lingers after writing the screenshot
    img = Image.open(shot).convert("RGBA")
    for sub in ("png", "bmp"):
        os.makedirs(os.path.join(base, "ea", sub), exist_ok=True)
    for n, icon in enumerate(ICONS):
        x, y = 4 + (n % cols) * pitch, 4 + (n // cols) * pitch
        ic = img.crop((x, y, x + size, y + size))
        if ic.getbbox() is None:
            raise SystemExit(f"{icon[0]}: empty render")
        ic.save(os.path.join(base, "ea", "png", icon[0] + ".png"))
        white = Image.new("RGBA", ic.size, (255, 255, 255, 255))
        Image.alpha_composite(white, ic).convert("RGB").save(os.path.join(base, "ea", "bmp", icon[0] + ".bmp"))
    return img


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    write_files(here)
    if "--ea" in sys.argv:
        write_ea(here)
    if "--shapescripts" in sys.argv:
        folder = os.path.join(here, "..", "..", "shapescripts", "DAF7")
        print(f"{write_shapescripts(folder)} shape scripts redrawn")
    if "--canvas" in sys.argv:
        root = sys.argv[sys.argv.index("--canvas") + 1]
        strip = sys.argv[sys.argv.index("--strip") + 1] if "--strip" in sys.argv else None
        write_canvas(root, strip)
    print(f"{len(ICONS)} icons written")
