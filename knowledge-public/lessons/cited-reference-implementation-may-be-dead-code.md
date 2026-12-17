---
title: A ticket's cited "reference implementation" can itself be unwired dead code
type: lesson
tags: [engineering, review, process]
---

# A ticket's cited "reference implementation" can itself be unwired dead code

A ticket said to follow another repo's `PdfService` and `AnalysisService` for generating a downloadable PDF report. The files existed and the rendering approach was sound. But a grep of every controller in the reference repo showed nothing calls the service: it is registered in dependency injection and never invoked. Its frontend even had a "Download PDF" button pointing at an endpoint that does not exist.

So the reference proved the rendering approach but said nothing about the wiring, which would have to be designed from scratch. A spec saying "mirror the reference's wiring" would have pointed at nothing.

When a ticket names a class in another repo as the pattern to follow, do not stop at "the file exists". Check that something actually calls it, end to end (route, controller, caller, UI). Note in the spec which parts are proven and which must be built fresh.
