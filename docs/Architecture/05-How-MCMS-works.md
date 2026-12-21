# How MCMS works

What happens inside MCMS, step by step, as diagrams. Each section names
the code to read next; the [package pages](../Packages/README.md) explain
each part in more detail.

## The layers

Each sub-package of `mcms` uses only those below it (enforced by
`tests/test_layers.py`;
[Package Architecture](04-Package-Architecture.md)).

```mermaid
flowchart TB
    management["management: manage.py commands"]
    editorseeds["editor, seeds"]
    runtime["runtime: answers requests"]
    plugins["plugins"]
    features["templates, layouts, pages"]
    render["render: trees to HTML"]
    components["components"]
    blocks["content, data, design, sites, files"]
    core["core: errors, registries, events, settings, access"]
    management --> editorseeds --> runtime --> plugins --> features --> render --> components --> blocks --> core
```

## A visitor asks for a page

`mcms.runtime.MCMSRuntime.page_response`, then
`render_page` and `mcms.render.renderer.Renderer`.

```mermaid
flowchart TD
    request["Request for a path"] --> site["Find the site: SITE_ID or the domain"]
    site --> find{"A published page at this path?"}
    find -- "a redirect" --> redirect["301 or 302 to the new path"]
    find -- "nothing" --> slash{"Has one with a trailing slash?"}
    slash -- "yes" --> addslash["301 to the path with the slash"]
    slash -- "no" --> notfound["404: the site's 404 page, or the default"]
    find -- "a page" --> viewer["Build the viewer: the Django user, plus MCMS_VIEWER_CONTEXT"]
    viewer --> allowed{"Does the page's access rule allow them?"}
    allowed -- "no" --> locked{"What do others get?"}
    locked -- "sign in" --> signin["Guests: to LOGIN_URL. Signed in: 403 No access"]
    locked -- "another page" --> other["Redirect to it, with next"]
    locked -- "not found" --> notfound
    allowed -- "yes" --> theme["The site's theme: chosen, else active, else bundled"]
    theme --> tree["The page's tree inside its layout"]
    tree --> renderer["Render every node for this viewer"]
    renderer --> document["mcms/page.html: title, theme CSS, plugin scripts"]
    document --> private{"Did it depend on the viewer?"}
    private -- "yes" --> privateresp["200, Cache-Control private, Vary Cookie"]
    private -- "no" --> publicresp["200"]
    renderer -. "a required record is missing" .-> notfound
    renderer -. "the tree is broken" .-> error["500 with an error id"]
```

## One element is rendered

`Renderer.render_node`: every node has its own error boundary, so one bad
element never stops the page.

```mermaid
flowchart TD
    node["A node of the tree"] --> rule{"Its access rule allows the viewer?"}
    rule -- "no" --> skip["Left out, with everything inside it"]
    rule -- "yes" --> data{"Has a data context?"}
    data -- "no" --> once["Render once"]
    data -- "yes" --> load["Load the data"]
    load --> each["Render once per record, the record in scope"]
    once --> values["Check its values against the component's fields"]
    each --> values
    values --> attrs["Attributes: id, class with variant and effects, animation, own style"]
    attrs --> content["Content: text with --data-- resolved and escaped"]
    content --> children["Its children, the same way"]
    values -. "an error" .-> failed{"Where?"}
    failed -- "public page" --> nothing["Left out, the event logged with an id"]
    failed -- "editor" --> placeholder["A visible placeholder naming the problem"]
```

## A data context is loaded

`mcms.data`: the resolvers, `Query` and `DataSource`.

```mermaid
flowchart TD
    context["A node's data context"] --> type{"Type"}
    type -- "Internal" --> source["A data source registered in code"]
    source --> gate{"The source's access rule allows the viewer?"}
    gate -- "no" --> empty["No records"]
    gate -- "yes" --> narrow["for_viewer narrows the records"]
    narrow --> query["The query: filters, order, limit, pagination or one lookup"]
    query --> fields["Only allowed fields. Field rules: hidden fields read as empty"]
    type -- "JSON" --> json["A .json static file"]
    type -- "Search" --> search["Published pages matching the text"]
    type -- "Context" --> parent["Data an ancestor loaded"]
    json --> query2["The same query, on the items"]
    fields --> scope["A new scope with the data under the context's name"]
    query2 --> scope
    search --> scope
    parent --> scope
    empty --> scope
    scope --> required{"Required, and nothing found?"}
    required -- "yes" --> fourohfour["The page answers 404"]
    required -- "no" --> render["The node renders with the data"]
```

## An editor changes a page

The page editor's JavaScript (`page/canvas.js`, `page/operations.js`,
`core/queue.js`) and `mcms.editor.views` with `mcms.editor.operations`.

```mermaid
sequenceDiagram
    participant Editor as Editor in the browser
    participant Queue as Save queue
    participant Server as Editor endpoint
    participant Store as Page versions
    Editor->>Editor: Change a field, the canvas shows it at once
    Editor->>Queue: Schedule the change (after 2 s, or at once for structure)
    Queue->>Server: POST the operation (one request at a time)
    Server->>Server: Check the user may edit this site's page
    Server->>Server: Apply the operation to a copy of the tree
    Server->>Server: Validate the copy (structure and every node)
    alt valid
        Server->>Store: Save it as the draft
        Server->>Server: Render the canvas (every element, marked)
        Server-->>Queue: The new state and HTML
        Queue-->>Editor: Update the tree, the canvas and undo
    else not valid
        Server-->>Queue: 422 with the reason
        Queue-->>Editor: The status bar says why, and nothing changed
    end
    Editor->>Server: Publish (when ready)
    Server->>Store: The draft becomes the published version
```

## A theme becomes CSS

`mcms.design`: `checker`, `serialization.importer`, `css.compiler`.

```mermaid
flowchart TD
    json["Theme JSON: file, admin, import or store"] --> check{"The theme checker finds errors?"}
    check -- "yes" --> refused["Refused, each error with its place"]
    check -- "no" --> theme["A Theme: tokens, styles, breakpoints, animations, effects"]
    theme --> tokens[":root with one custom property per token"]
    tokens --> base["The document base: box-sizing, headings, pictures"]
    base --> styles["One rule per style: extends resolved, effects merged in, states, breakpoints"]
    styles --> effects["One class per effect: .effect-name"]
    effects --> keyframes["One @keyframes per animation"]
    keyframes --> motion["Element animation rules and reduced motion"]
    motion --> page["The style element of every page and the editors' canvas"]
```

## A plugin is installed

`mcms.plugins`: `manager`, `installer`, `store`.

```mermaid
flowchart TD
    superuser["A superuser"] --> how{"From"}
    how -- "the store" --> index["The store's index.json on GitHub"]
    index --> download["Download the reviewed commit"]
    download --> digest{"The digest matches the index?"}
    digest -- "no" --> refuse["Refused"]
    how -- "a ZIP" --> risk{"At their own risk accepted?"}
    risk -- "no" --> refuse
    risk -- "yes" --> checks
    digest -- "yes" --> checks{"Package checks: declared files only, types, sizes, manifest, no server code"}
    checks -- "fail" --> refuse
    checks -- "pass" --> files["Files kept in MCMS_PLUGINS_ROOT, a record made"]
    files --> off["Installed turned off"]
    off --> on["Turned on: dependencies checked"]
    on --> served["Scripts and styles on every page; templates in the editor"]
    served --> zipeditor{"From a ZIP?"}
    zipeditor -- "yes" --> allow["Editor scripts load only once a superuser allows them"]
```

## A visitor sends a form

`mcms.pages.forms`, `mcms.views.submit_form` and the bundled `mcms_form`
plugin.

```mermaid
flowchart TD
    submit["The visitor sends a form"] --> method{"Method"}
    method -- "GET, e.g. search" --> load["The browser loads the page with the query"]
    method -- "POST" --> plugin["mcms_form sends it in the background, mcms:form:submit"]
    plugin --> endpoint["/forms/handler/"]
    endpoint --> known{"A handler with that name?"}
    known -- "no" --> missing["404"]
    known -- "yes" --> csrf{"CSRF token valid?"}
    csrf -- "no" --> forbidden["403"]
    csrf -- "yes" --> limit{"Too many from this address?"}
    limit -- "yes" --> tooMany["429"]
    limit -- "no" --> trap{"The spam trap filled in?"}
    trap -- "yes" --> dropped["Dropped quietly, answered as sent"]
    trap -- "no" --> size{"Fields within the limits?"}
    size -- "no" --> refused["400"]
    size -- "yes" --> handler["The handler: store, or one registered in code"]
    handler --> accepted{"Accepted?"}
    accepted -- "yes" --> mail["E-mailed to the site's addresses, if any"]
    mail --> success["mcms:form:success and the handler's message"]
    accepted -- "no" --> failure["422, mcms:form:error and the reasons"]
```

## A seed bundle is loaded

`mcms.seeds.loader` (`manage.py mcms_seed load`).

```mermaid
flowchart TD
    command["mcms_seed load bundle"] --> manifest["Read manifest.json"]
    manifest --> transaction["One database transaction"]
    transaction --> theme{"Has a theme?"}
    theme -- "yes" --> themecheck["Check and store it, unless its identifier exists"]
    theme -- "no" --> layouts
    themecheck --> layouts["Each layout: must have a content node; skipped if it exists"]
    layouts --> pages["Each page: its layout must exist; skipped if the path is taken"]
    pages --> publish["Published if the manifest says so"]
    publish --> activate{"--activate-theme?"}
    activate -- "yes" --> sitetheme["The site's settings choose the theme"]
    activate -- "no" --> done["Done"]
    sitetheme --> done
    transaction -. "any failure" .-> rollback["Nothing is saved"]
```
