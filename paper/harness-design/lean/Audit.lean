import Harness
import Lean.Util.CollectAxioms

/-! Run after building with `lake env lean Audit.lean`. Walk the elaborated
environment, not the text of proof scripts. Share the dependency traversal so
large imported theorem bodies are inspected only once. -/
open Lean Elab Command

run_cmd do
  let env ← getEnv
  for file in ← System.FilePath.readDir "Harness" do
    if file.path.extension == some "lean" then
      let owner := Name.str `Harness (file.path.fileStem.getD "")
      unless env.header.moduleNames.contains owner do
        throwError "Proof module missing from the build: {owner}"
  let mut declarations : Array Name := #[]
  let mut theorems := 0
  for (name, info) in env.constants.toList do
    let some idx := env.getModuleIdxFor? name | continue
    let owner := env.header.moduleNames[idx.toNat]!
    unless `Harness == owner.getRoot do continue
    declarations := declarations.push name
    if info matches .thmInfo _ then theorems := theorems + 1
  if theorems == 0 then throwError "The proof library contains no theorems."
  let (_, dependencies) := ((declarations.forM CollectAxioms.collect).run env).run {}
  let permitted := [``propext, ``Classical.choice, ``Quot.sound]
  for name in dependencies.axioms do
    unless permitted.contains name do throwError "Unexpected proof dependency: {name}"
  logInfo m!"Audited {theorems} theorem declarations in the Harness modules. Axioms: {dependencies.axioms}."
