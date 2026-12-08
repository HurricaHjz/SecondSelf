# Adopt skill: recovery
Publication replaces data once, then receipt and page, with a durable pending journal and content-addressed old/new objects. A reader refuses a pending tuple. `recover --write` accepts only recorded reachable old/new combinations, repairs the corresponding projection and preserves unexpected bytes. It cannot decide a new maintenance outcome. History is retained without automatic deletion.

Recovery also rechecks resources and freshness for any selected active row before publication and before clearing the journal. Revoked qualification causes refusal with the pending transaction retained; recovery does not invent a different row state.
