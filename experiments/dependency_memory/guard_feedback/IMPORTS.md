# Final feedback preflight

The timing replay required a concrete verdict on every visible input. It identified a remaining false checker rejection in Funcy proposal p5. The submitted script used the literal built-in import of sys in an optional command-line wrapper. The wrapper did not execute at the imported callable boundary. The first prepared final allocation at f5d4df33 had zero dispatches.

Normalize only a literal, single-argument built-in import of sys or json to an equivalent private name bound to the same permitted module. Reject any input that shadows the import builtin or the generated name. The restricted interpreter, in-memory sys adapter, callable, test inputs, actual source seen by editors and output comparison remain the same. Require successful grading for every available natural proposal before sending final feedback. The original packages and superseded allocation remain in Git. No final outcomes were available at either correction.
