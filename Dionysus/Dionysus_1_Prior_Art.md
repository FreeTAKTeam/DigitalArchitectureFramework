# Dionysus 1.0: what existing model-driven client frameworks do

**Status:** 28 November 2026. A short survey, written before revising the draft, so that Dionysus takes over principles that work instead of inventing new ones. It is read from public documentation, not from running the frameworks.

## 1. The frameworks looked at

| Framework or standard | What it is | Why it matters here |
|---|---|---|
| IFML, the Interaction Flow Modeling Language (OMG standard, 2015) | A modelling language for the front end: view containers, view components, events, actions and interaction flows | The one standard for exactly what Dionysus does. It is framed as MVC with the focus on the view |
| WebRatio | The tool behind IFML. Generates client and server from one model | Shows that one model can produce both sides, and that "thin or fat client" is an input to the generator |
| Naked Objects, and Apache Causeway | The user interface is created entirely and automatically from the domain objects | The strongest form of convention over configuration |
| Restful Objects (specification 1.0) | A REST interface for any domain model, built so that a generic client can work from it | How a client learns which actions a user may perform, and why one is disabled |
| SAP Fiori elements | Builds the UI at run time from OData metadata and UI annotations, in a few standard page types (floorplans) | Convention for whole pages: a list report and an object page cover most needs |
| JSON Forms (Eclipse Source) | A data schema, an optional UI schema, and renderers chosen by type | Keeping what the data is apart from how it is shown; a default layout when nothing is said |
| Mendix | Low-code platform. Logic runs as microflows on the server and nanoflows on the client | Where client logic stops: quick validation and UI flow on the client, the real rules on the server |

## 2. The principles they share

| # | Principle | Who does it | What Dionysus takes over |
|---|---|---|---|
| P1 | **The UI is modelled apart from the domain, with its own controllers.** Views, events and flows are elements of their own | IFML (view containers, events, interaction flows), WebRatio, Mendix (nanoflows) | The client has its own controllers and views, separate from the server's (owner's decision, 28 November 2026). In DAF 7 they are `dController` and `dView` of the client component |
| P2 | **An event in a view leads, by a flow in the model, to an action or another view.** The view does not know what comes next | IFML: an event is bound to an interaction flow; parameters travel with it | A gesture raises an action on the view's governing controller, and action keys decide where it goes (step 3). DAF's own definition: "Controller, Views and Associations define the application flow" |
| P3 | **Convention first, page patterns second, hand-written last** | Naked Objects (all automatic), Fiori elements (floorplans: list report, object page), JSON Forms (default layout when no UI schema is given) | A list and a detail view per entity type; widgets by type and relationship kind; a hand-written view only where the convention is not enough |
| P4 | **Widgets are chosen by the type of what they show** | JSON Forms (renderers ranked by a tester), Fiori (annotations per field) | Rule 1.2 |
| P5 | **The server says what the user may do; the client shows exactly that.** An action the user may not perform has no "invoke" link, and can carry the reason it is disabled | Restful Objects, Naked Objects | Every operation the user is allowed in the server's access component can be performed from the UI, and none other is offered (owner's decision, 28 November 2026) |
| P6 | **The client checks early, the server decides.** Client logic gives quick feedback and drives the UI; the authoritative rules and the transaction stay on the server, because client logic cannot roll back | Mendix (nanoflows for quick validation, microflows to validate and commit), the original Aphrodite specification ("a view cannot execute business logic apart from syntactical validation") | Client controllers check type and format early (a date, a telephone number). They never run a business rule |
| P7 | **One model, both sides.** Client and server are generated from the same model; the platform (thin or fat client, web or mobile) is an input to the generator | WebRatio, JSON Forms (the same schemas for web and mobile) | Generator rule G7 |
| P8 | **The client keeps working without the server.** Client logic runs on the device, so it works offline | Mendix (nanoflows for offline apps) | A client is functional all the time: requests are asynchronous and events from the server are accepted (owner's decision, 28 November 2026; step 4) |

## 3. What Dionysus does not take over

- IFML's own notation and metamodel. DAF 7 already has views, controllers and action keys; Dionysus uses those and adds no element.
- Building the UI at run time from metadata, as Fiori elements does. Dionysus assumes generation (open decision 5); run-time building stays a candidate.
- Restful Objects as the wire format. Aphrodites prescribes no interface (rule 1.20). Its idea of telling the client what is allowed is taken over; its format is not.
- Naked Objects' rule that the UI is *entirely* automatic. Dionysus allows hand-written views.

## 4. Sources

- OMG, [IFML specification page](https://omg.org/spec/IFML/); [Interaction Flow Modeling Language, Wikipedia](https://en.wikipedia.org/wiki/Interaction_Flow_Modeling_Language); Brambilla and Fraternali, [*Interaction Flow Modeling Language*, Morgan Kaufmann 2015](https://www.oreilly.com/library/view/interaction-flow-modeling/9780128001080/XHTML/B9780128001080000023/B9780128001080000023.xhtml)
- [Formal semantics of IFML for mobile and rich-client applications, Politecnico di Milano](https://re.public.polimi.it/bitstream/11311/1039117/5/Formal%20Semantics%20of%20OMG%27s%20Interaction%20Flow%20Modeling%20Language%20%28IFML%29%20for%20Mobile%20and%20Rich%20Client%20Application.pdf); [WebRatio platform, Eclipse Marketplace](https://marketplace.eclipse.org/content/webratio-platform)
- [Naked objects, Wikipedia](https://en.wikipedia.org/wiki/Naked_objects); [Pawson, Naked Objects thesis](https://causeway.apache.org/docs/2.0.0/_attachments/Pawson-Naked-Objects-thesis.pdf)
- Restful Objects 1.0: [Concepts](https://www.restfulobjects.org/spec/1.0/section-a/chapter-02.html), [Action resource and representation](https://www.restfulobjects.org/spec/1.0/section-c/chapter-18.html), [Action invoke resource](https://www.restfulobjects.org/spec/1.0/section-c/chapter-19.html)
- SAP, [Fiori elements overview](https://www.sap.com/design-system/fiori-design-web/v1-151/discover/frameworks/sap-fiori-elements/smart-templates); [Floorplan overview](https://www.sap.com/design-system/fiori-design-web/v1-38/page-types/floorplan-overview?external)
- JSON Forms, [concepts overview](https://mintlify.com/eclipsesource/jsonforms/concepts/overview); [single-sourcing web and mobile forms](https://eclipsesource.com/blogs/2019/04/01/single-sourcing-web-mobile-forms-with-json-forms/)
- Mendix, [Microflows and nanoflows](https://docs.mendix.com/refguide/microflows-and-nanoflows/); [Introducing nanoflows](https://www.mendix.com/blog/introducing-nanoflows-mendix-logic-running-edge/)
