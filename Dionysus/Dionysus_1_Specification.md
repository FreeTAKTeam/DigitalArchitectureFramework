# Dionysus 1.0: the client specification in four steps

**Status:** draft, revision 2, 28 November 2026. Nothing in it has been built or tried. Revision 2 takes in four decisions of the owner (section 3), the principles of existing model-driven client frameworks (`Dionysus_1_Prior_Art.md`), and an outside review of revision 1. Every rule is an assumption until a step is built, unless it says otherwise.

**Licence:** Creative Commons Attribution, like Aphrodites.

## 1. What Dionysus is

Dionysus is the companion of Aphrodites. Aphrodites 3.0 says what a framework must provide so that a *server* application generated from a DAF 7 model runs on it. Dionysus says what a *client* framework must provide so that a client generated from the same model shows the server's data, lets a person perform every operation they are allowed, and talks to the server correctly.

Aphrodites left clients out on purpose (its section 14: "applications other than servers, and with them views and the attaching of a view to a controller"). Dionysus picks up exactly that.

| Reader | Uses this text to |
|---|---|
| A client framework builder | Know what to build |
| A generator writer | Know what a generated client may rely on |
| A reviewer | Judge whether a client fits its server and its model |

Examples of clients this is meant for: the desktop client of a twin host, the user interface of a mesh community hub, an operator's map client. They differ in look, platform and network. Dionysus prescribes none of these.

## 2. How to read it

Four steps. Each can be built and shown before the next one is started. A client step needs a server at the Aphrodites step named in the last column.

| Step | Name | What you can show when it is done | Server needs |
|---|---|---|---|
| 1 | Show | A person browses data already on the server, follows its relationships, and sees each way a request can end. The client never waits frozen for an answer | Aphrodites step 1 |
| 2 | Work | A person performs every operation they are allowed, and only those. The client checks formats early; the server decides | Aphrodites step 2 (access) |
| 3 | Navigate | The client's own controllers and views carry the person from view to view, by the model's action keys | Aphrodites step 1 |
| 4 | Stay current | The client takes events from the server, and stays usable while the server is slow or out of reach | Aphrodites step 2 (events) |

Each step has: what you can show, the rules, how a reviewer checks them, and what is settled or still an assumption. A rule says what must be true, not how to build it. What no rule mentions is left to the client framework.

**The reference.** The Filmology client (`Dionysus_1_Reference_Filmology_Client.md`) is the reference for all four steps. It is a client for the Aphrodites Filmology reference.

**The words** are those of Aphrodites, section 3. Added here:

| Word | Meaning |
|---|---|
| Client | An application a person uses to reach one or more servers. It stores no business data as its own |
| Client framework | What this text specifies: the part that is the same for every client |
| View | What a person sees and acts in: a list, a detail view, an edit form, a map. In DAF 7 it is a `dView` |
| Client controller | A `dController` of the client. It runs the flow between views and checks input early. It is not a controller of the server |
| Governing controller | The client controller that governs a view (`dControllerGovernsView`) |
| Widget | The part of a view that shows or takes one value or one relationship |
| Gesture | What a person does in a view: choose, open, save, delete |

## 3. Principles

Each principle names where it comes from. P numbers refer to `Dionysus_1_Prior_Art.md`.

**1. The client has its own controllers and views, separate from the server.** *Settled: the owner's decision of 28 November 2026. The same in IFML, WebRatio and Mendix (P1).* The client is a component of its own. Its controllers run the flow between views and check input early, such as the form of a date or a telephone number. They hold no business rule and no business data.

**2. The server decides.** *Settled: the original Aphrodite specification ("a view cannot execute business logic apart from syntactical validation"); Mendix keeps the real rules on the server (P6).* The server owns the data, the business rules and every decision. An early check in the client helps the person; it never replaces the server's.

**3. The client reaches the server only through its interfaces.** *Settled: Aphrodites rules 1.20 to 1.22.* OpenAPI, AsyncAPI, MCP, over HTTP or over a mesh network such as Reticulum. The client calls the same public operations any other caller calls. It has no private door and no copy of the server's rules.

**4. Everything allowed can be done, and only that.** *Settled: the owner's decision of 28 November 2026. The same in Restful Objects and Naked Objects (P5).* Every public operation the person is allowed in the server's access component can be performed from the user interface. What the person is not allowed is not offered.

**5. The client is functional all the time.** *Settled: the owner's decision of 28 November 2026. Mendix runs client logic on the device for the same reason (P8).* Every request to the server is asynchronous. The person can go on working while an answer is awaited. The client takes events from the server and shows what they change.

**6. Convention over configuration.** *Settled: a principle of DAF and of Aphrodites. The same in Naked Objects, Fiori elements and JSON Forms (P3, P4).* What the model says needs no screen design. An entity type gets a list and a detail view; a value gets a widget for its type; a relationship gets a widget for its kind. A person designs a view only where the convention is not good enough, and that view is a hand-written file.

## 4. Who supplies what

| Part | The client framework supplies | The client supplies | Comes from the model |
|---|---|---|---|
| Connection | Asynchronous calls over the networks it offers; telling the ways a request ends apart; receiving events | The server's service description, generated | `dPhysicalService`, `dAPI`, `dEvent` |
| Client controllers | Running an action, following action keys, early checks of type and form | Generated by convention; hand-written where the flow is not in the model | `dController` of the client, `dActionKey`, the restrictions of each `dValue` |
| Views | Default list, detail view, edit form and widgets | Generated by convention; hand-written views where the convention is not enough | Entity types, values, relationships; `dView`, `dControllerGovernsView` |
| Access | Asking the server what the person may do, and offering only that | Nothing | The permissions the server's generator made, one per public operation (Aphrodites G5) |
| Look | Theme, layout, platform | Hand-written | Nothing. The model says what, never how it looks |

## 5. The generator

Of the generator rules of Aphrodites, three apply to a client generator as they stand: G1 (one approved input; stop and name what is missing), G2 (a file is either generated or hand-written) and G4 (the same input gives the same files). One is added:

| # | Rule |
|---|---|
| G7 | A client is generated from the same approved input as the server it is for, and records that input's digest. A client and a server from inputs with different digests are not a pair. |

A view the model declares as a `dView` is generated from that declaration. A view that comes only from convention, because the model declares none, is generated too, and the generator says which views are which.

**How a reviewer checks:** generate the Filmology client twice; the generated files are identical. Replace one generated view by a hand-written one and generate again; the hand-written view is unchanged.

## 6. Step 1: Show

**What you can show:** the Filmology server holds data loaded outside the client. A person browses movies, dates, directors and actors, opens each, and follows every relationship the server lets them read. While an answer is awaited, the client stays usable.

### Rules

| # | Rule |
|---|---|
| 1.1 | For every entity type the server offers a public read for, the client has a list view and a detail view, without hand-written code. An abstract type has no view of its own; its values are shown in the views of the types that extend it, inherited values included. |
| 1.2 | Each value is shown with a widget for its type. A read-only value and a value reference are shown and can never be edited. |
| 1.3 | Each relationship is shown from every end the server lets it be read from, under the role name of that end. Two roles between the same two types are two widgets. |
| 1.4 | The client keeps the ways a request ends apart, as Aphrodites 1.14 has them: a result, with "not found" as a result of its own with its own message; a refusal as invalid input, with the check that refused it, as not allowed, or as an unknown operation; and a failure. A failure is never shown as an empty list, as "not found", or as a blank view. |
| 1.5 | Every request is asynchronous. While it is in flight the client stays usable, and shows the request as in flight where its answer will appear. When the answer arrives, the views that show it are updated. |
| 1.6 | The client shows only what the server's answers contain. It never fills a gap with values of its own. Data from an earlier answer is shown only marked as earlier (step 4). |
| 1.7 | A person sees an entity by its name, or by a label the model gives. A raw identifier is not shown by default. |
| 1.8 | Every view can be used with the keyboard alone, and every widget has a label a screen reader can read. |

### How a reviewer checks

1. Load the reference's data into the server outside the client. Browse it: every list and detail view shows what the server holds, and every relationship can be followed under its role name.
2. Make the server answer slowly, and open a movie. The client stays usable and shows the request in flight.
3. Stop the server's store and open the movie list. The client shows a failure, not an empty list.
4. Open a movie that does not exist. The client shows "not found", not a failure.
5. Give the client a prepared "not allowed" answer and a prepared "unknown operation" answer. Each is shown as what it is.

### Settled and assumption

- **Settled:** the ways a request ends (Aphrodites 1.14); asynchronous requests (the owner's decision).
- **Assumption:** everything else.

## 7. Step 2: Work

**What you can show:** two people use the Filmology client. One may perform every operation and runs the whole scenario. The other may only read, and is offered no change at all.

### Rules

| # | Rule |
|---|---|
| 2.1 | Every public operation the person is allowed can be performed from the user interface. The client learns which operations are allowed from the server's access component, for the person who uses it. It does not guess them and does not keep its own list. |
| 2.2 | An operation the person is not allowed is not offered: it is hidden, or shown disabled with the reason. If the server still refuses a request as not allowed, the client shows that (1.4). The server's access filter decides each request (Aphrodites 2.13). |
| 2.3 | Every change a person makes is one request to one public operation of the server. |
| 2.4 | A client controller checks input early against what the model declares for each value: its type, its form and its restrictions, such as a four-digit year or the form of a telephone number. Input that fails is not sent, and the widget shows why. The server checks again and decides. A client controller never evaluates a business rule. |
| 2.5 | After a change, the client shows the entity as the server has it: from the answer, or by reading it again. A value a business rule set on the server, such as a movie's color, appears because the server's data contains it. |
| 2.6 | A relationship widget offers what its kind allows (Aphrodites 1.5). For a composition: *add* a child in the parent, never *detach*. For an aggregation: *select* an existing entity, and from the parent end also *add* a new child. For an association: *attach* and *detach* existing entities. How many entities an end allows limits what the widget offers. Where the server created an entity by default (Aphrodites 1.7), the widget offers to complete it in the same way. |
| 2.7 | A refused change leaves the form as the person filled it, and shows which check refused it, next to the widget it concerns where the answer names one. |
| 2.8 | A delete that the server carries further, because the entity owns children by composition, says so before it is sent. |

### How a reviewer checks

1. As the person allowed everything, run the reference scenario. Each step gives the expected result.
2. As the person allowed only to read, open every view. No create, change or delete is offered.
3. Send a change for an operation the person is not allowed, by hand. The server refuses it and the client shows "not allowed".
4. Enter the year 927. The client controller refuses it before sending. Turn the early check off and enter it again: the server refuses it, and the client shows the same kind of message next to the year.
5. Let the server refuse a filled movie form. Every field still holds what was typed.

### Settled and assumption

- **Settled:** every allowed operation can be done and only those; client controllers check early and the server decides (the owner's decisions of 28 November 2026). Add where the entity owns it and select where it does not (Aphrodites, after rule 1.7).
- **Settled:** the server answers a caller which operations it may perform (Aphrodites rule 2.13, added on the owner's approval of 28 November 2026).
- **Assumption:** the form of that answer, which Aphrodites leaves to the framework.

## 8. Step 3: Navigate

**What you can show:** in the Filmology client, a person goes from a movie to its director through the client's own controllers, by the model's action keys, and not by a link drawn in a view.

### Rules

| # | Rule |
|---|---|
| 3.1 | Each view has one governing client controller. DAF 7 allows a view zero or one governing controller; Dionysus requires one. A view that comes from convention is governed by the client controller generated for its entity type. |
| 3.2 | A gesture in a view raises an action on its governing client controller. The view does not know what happens next. |
| 3.3 | The action keys of the client decide where the action goes, as between server controllers (Aphrodites 1.15). A key from one client controller to another leads to a view the target governs. A key from a client controller to a controller of the server stands for a call of a public operation of the server, over its interface (Aphrodites 2.5). An action with no key stays in the view it came from. |
| 3.4 | Client controllers run the flow and the early checks of rule 2.4, and nothing else. A business decision is made by the server and comes back in its answer. |
| 3.5 | A person can always go back to the view they came from. |

### How a reviewer checks

1. In the reference, open M2 and choose *Director*. The client controller of the movie view calls `read_movie_director` of the server. With the answer, the key to the director's client controller applies, and the director view opens on P1.
2. Remove that key from the model and generate again. *Director* stays in the movie view; there is no broken link.
3. Read the client controllers. None of them contains the condition of `silent_era_color` or `short_film_label`.

### Settled and assumption

- **Settled:** DAF 7 has `dView`, `dControllerGovernsView` and `dActionKey`, and says that controllers, views and associations define the application flow. That the client has its own controllers is the owner's decision. That an event in a view leads by a flow in the model to an action or a view is how IFML works (P2).
- **Assumption:** that one key mechanism serves both client-to-client and client-to-server. Which view opens when a target governs more than one view (open decision 2).

## 9. Step 4: Stay current

**What you can show:** two people have M2 open. One changes its runtime; the other sees the change without reloading. With the server out of reach, the client says so, keeps what it last showed, marked as earlier, and stays usable.

### Rules

| # | Rule |
|---|---|
| 4.1 | The client subscribes to the events of what it shows (Aphrodites 2.6), and takes them whenever they arrive. It recognises a repeat by its source and identifier (Aphrodites 2.10), and acts on it once. |
| 4.2 | An event says that something changed. The client reads the entity again from its owner, and does not take the event's data as the new state. |
| 4.3 | When a server is out of reach, the client says so, shows what it last received, marked as earlier and with its time, and stays usable for everything that does not need that server. Earlier data is never shown as current. |
| 4.4 | A change is shown as done only when the server's answer says so. That the network delivered it is not enough. A change still awaiting its answer is shown as waiting. |

### How a reviewer checks

1. Open M2 in two clients. Change its runtime in one. The other shows the new runtime, the new description and the new alias.
2. Deliver the same event twice. The client reads M2 once.
3. Load the movie list, then cut the network. The list is still shown, marked as earlier, with its time; the client says the server is out of reach, and its other views still work.
4. Send a change and drop the answer. The change is shown as waiting, never as done.

### Settled and assumption

- **Settled:** the client takes events and stays functional (the owner's decision). Events arrive at least once, in no order, possibly late, and delivered is not processed (Aphrodites 2.9 and 2.10).
- **Assumption:** reading again rather than trusting the event (4.2).

## 10. Left out on purpose

None of this is needed for the four steps. Each can come back when a client shows the need.

- How a view looks: layout, theme, colour, icons, animation, platform.
- Maps, charts, diagrams and other views that are not a list, a detail view or a form. They are hand-written views under the same rules.
- One view showing entities of several servers, and what it shows when one of them is out of reach.
- Changes made while the server is out of reach and sent later, and merging conflicting changes.
- Sending a request again by itself after a timeout.
- Keeping every view a person passed through as it was.
- Sign-in. The client passes the person's identity the way the network asks; who holds which permission is the deployment's matter (Aphrodites 2.13).
- A client that reports to a twin, has its own manifest, or is changed by the twin.
- Agents as clients. An agent reaches a server through MCP, an interface of the server (Aphrodites 1.20).

## 11. Open decisions

1. Whether a client gets a manifest and a binding of its own (Aphrodites step 3), so that the twin knows which clients run against which servers.
2. Which view opens when the target client controller governs more than one. Candidates: the action key's `context`, or the key's `method`.
3. Settled by the owner on 28 November 2026: Aphrodites rule 2.13 now says that the framework answers a caller which public operations it may perform. Still open: whether the answer is one list per caller, or given per entity, as Restful Objects does by leaving out the link of an action the user may not perform.
4. Where the early checks of rule 2.4 come from when the model gives a form, such as a telephone number, that DAF 7 cannot yet state as a restriction of a `dValue`.
5. Whether the client is generated, or built at run time from the server's description, as Fiori elements does. This text assumes generated (rule G7).
