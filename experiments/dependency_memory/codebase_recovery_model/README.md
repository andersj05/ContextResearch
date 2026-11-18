# Exact evidence probing with complete recovery

Offline implementation of Proposition 9 in
[codebase model draft 0.4](../../../research/CODEBASE_MODEL_DRAFT_0_4_2026-11-14.md).
The [protocol](PROTOCOL.md) declares a known all-required parity task,
independent exact-or-erased probes, positive synthetic costs and reliable
complete recovery at a fixed incremental price. No source extraction, actor,
provider call or agent-tool interface is added.

The classical optimal order sorts c/(1-p). The exact task cost is the smaller
of immediate recovery F and b + G + (1-P)F, where G is expected probe cost
until the first miss and P is complete-certificate availability. Scope and
prior-work attribution belong to the linked draft and source notes.

```powershell
python -m unittest experiments.dependency_memory.codebase_recovery_model.test_model -v
python -m experiments.dependency_memory.codebase_recovery_model.checks --check
```

The second command verifies the saved report without modifying it. To create
the declared report deliberately, omit `--check`. The
[saved output](../results/codebase_recovery_model_2026-11-14/README.md) records
the finite scope and source bindings. The checker compares a closed form,
subset Bellman optimization, mask/permutation execution and a full-world
decision-tree formulation. These are independent formulations within this
project, not external proof certification.

For the authored three-item example, p=(9/10,1/2,4/5), c=(1,2,1), b=1/2 and
F=12 give order B,C,A and exact expected cost 277/25=11.08. At F=6, recovery
without probing is optimal. Individual recovery and correlated failures have
separate controls because they change the theorem's access/distribution contract.
