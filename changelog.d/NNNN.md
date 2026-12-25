- #NNNN An annotation inside an `if`, `try`, `with` or `match` block of a
  class body no longer counts the bindings of a later statement or of another
  branch. Renaming a module-level name now reaches such an annotation instead
  of being refused. A walrus nested in a class statement now counts as a
  possible binding, and `del name.attribute` no longer counts as `del name`.
  (@marlon-costa-dc)
