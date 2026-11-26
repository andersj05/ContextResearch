# How much can naming a broken input change?

Let a patch and its verification panel be sampled from the intended deployment population. Set E to one when a formerly passing input now fails and the controller can show it. Compare a message giving the numbers of gains and losses with a message that also gives a concrete loss. When E is zero the two prompts in this experiment have identical bytes. Assume the same conditional distribution of model responses given a prompt, including comparable service and sampling conditions. Let Y be a final-patch score between zero and one.

Conditioning on E gives

    mean(Y_example) - mean(Y_change_counts)
      = Pr(E) * mean(Y_example - Y_change_counts | E = 1).

When E is zero the two conditional expected scores agree. The absolute overall expected effect is therefore at most Pr(E). If the binary baseline already passes on some exposed cases, the largest possible gain is smaller still. Independent draws on identical prompts may yield different patches and grades in a realized sample. Inspecting that variation prevents crediting those differences to an example the agent never saw. The ordinary totals-only arm has a different prompt even when E is zero, so the same decomposition does not automatically hold for that contrast.

A controller designer can measure exposure before buying any extra editor turns, then test the conditional effect on genuinely eligible proposals. The same calculation applies to tools that activate only on a specified event. This is an application of total expectation. It provides a bound for a chosen population, not an estimate of the prevalence of regressions in other repositories.

For a panel of N inputs with a old failures and b new failures, the number of newly broken inputs lies between max(0, b-a) and min(b, N-a). Choose the intersection of the two failure sets to attain either endpoint. Their two totals alone identify the net change even when every original failure was exchanged for a different one.

If a unit of recovered behavior is worth one and losing a previously working input costs w, a proposal with G recoveries and L losses has net value G - wL. For L greater than zero the break-even cost is G/L. A hard veto on every loss implicitly places arbitrarily high cost on it. Reporting both sets lets the system owner choose the relevant severity weights. Equal input counts in this study imply no judgment about the real importance of these behaviors.
