### A summary of each Library document (#651)

A passage such as "deliver within four hours" says little on its own. A Library document can now have a short summary, and an assistant that searches a Knowledge Base reads it next to the passages it finds.

An organization administrator can let LAMB write it when a document is imported (**Settings > Knowledge Base > Summaries of the documents**). It is off by default, also in a new organization. LAMB sends the text of the document, never its pictures, to the fast model of the organization, once for each document and to no other model. If that fails, the document works as before, its details say why, and the teacher can ask again.

A teacher can also write or correct the summary in the details of the document. That needs no model. `lamb-cli` and LEGATUS can do the same (`library update-item --summary`, `library summarize`).

If somebody corrects the description of a figure, a summary written by a model is no longer used, because it was made from the earlier text. The teacher can ask for another one. A summary that a teacher wrote stays.

When a teacher asks for a summary, LAMB sends the text only if the fast model is still the one that the teacher saw.

Documents imported before the setting was on get no summary until their owner asks for it.
