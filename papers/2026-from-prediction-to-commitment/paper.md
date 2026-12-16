---
title: "From Prediction to Commitment: Accountable Execution in Actor Graphs under Uncertainty"
author:
  - name: Alexander Vityaz
    orcid: 0009-0006-0489-7881
    affiliation: Corezoid Inc., Dnipro, Ukraine
date: 2026-12-15
doi: 10.5281/zenodo.25248315
version: v1
license: CC-BY-4.0
keywords: [Actor Graphs, compensation, escrow, causal dependencies, state abstraction]
---

> **Note.** This markdown version is provided for convenient reading on GitHub. Mathematical notation and figures are authoritative in [paper.pdf](paper.pdf) and in the version of record: [doi:10.5281/zenodo.25248315](https://doi.org/10.5281/zenodo.25248315).

# From Prediction to Commitment

**Accountable Execution in Actor Graphs under Uncertainty**

**Alexander Vityaz** · Corezoid Inc., Dnipro, Ukraine · ORCID: [0009-0006-0489-7881](https://orcid.org/0009-0006-0489-7881)

[corezoid.com](https://corezoid.com) · [simulator.company](https://simulator.company) · [Gemini Notebook](https://notebook.google.com/notebook/7fa8ac84-27aa-4506-9a19-9a3f3035100e)

## Abstract

A forecast can justify preparing an order before the customer confirms it. Who pays if the order is canceled? In an Actor Graph, a mediating actor can authorize provisional work and reserve resources for compensation. Multiple failed assumptions may cancel the same operation. With immediately available funds and jointly attainable caps, the least reserve is the largest total compensation cost across feasible failure scenarios, counting each canceled operation once. We derive an admission rule, a conservative alternative for computationally difficult scenarios and a criterion for pooling reserves across accounts. We characterize the information needed to quote every cancellation cost. For a fixed batch, suppose the contract permits a specified shortfall probability. We assume upper bounds on individual failure probabilities and allow arbitrary dependence. When all failure sets are feasible, we derive a one-pass reserve bound and a rule for grouping operations by their dependencies. If the no-failure scenario is feasible, a fractional cover gives an exact test for any proposed reserve. A counterexample shows why Gaussian embeddings alone cannot supply the required probability bounds. Finite checks include 196,608 resolution traces on 4,096 graphs and 3,960 traces interleaving admission and resolution.

**Keywords:** Actor Graphs, compensation, escrow, causal dependencies, state abstraction

---

## 1. When may an actor start work?

A dispatch service expects two approvals. While waiting, it can prepare a shipment, reserve a loading slot or issue a final instruction to a carrier. The first two actions have bounded cancellation costs. The last may put the shipment beyond recall. One confidence score cannot specify which actions the service has authority and resources to take.

An Actor Graph gives the relationship a persistent mediator with its own state, accounts and contract [15]. The mediator can separate permission to prepare from permission to release. We call the intervening state *Commit Hold* (Figure 1). The operational question is whether a proposed action leaves enough resources to honor every compensation obligation it could create.

**Principle.** An actor can act provisionally within its authority to the extent that it can cover the consequences of being wrong. Effects that cannot be compensated for require a separate release decision.

We derive the funding rule for one account, then ask what the mediator must remember and what changes if its contract explicitly permits a shortfall probability. The predictor may be a person, a learned world model or a deterministic simulator. The strict rule reserves enough to cover the worst feasible scenario (Section 3). It applies even if the predictor changes or every proposal turns out to be wrong.

## 2. The contract at the boundary

An Actor Graph contains actors at vertices and on relationships. The persistent graph describes who may interact. A finite directed acyclic graph (DAG) of occurrences records *which work depends on which assumptions*. The same actor may appear in many occurrences. We distinguish the mediator’s ActorID, the relationship’s LinkID and each occurrence’s TransactionID [15].

![Figure 1: The path of a proposal through the mediator and Commit Hold.](figures/figure-1.png)

**Figure 1.** A proposal carries no release authority. Both confirmation and cancellation produce ledger entries that inform the next admission decision.

### What a Commit Hold records

Let $R$ be the finite set of unresolved assumptions, called roots. An operation $u$ in the set $\mathcal{U}$ of live provisional work carries a nonempty support $D_u \subseteq R$. Every root in $D_u$ must confirm before $u$ may be released. Failure of any one of them cancels $u$. In the DAG, $D_u$ consists of the unresolved roots reaching $u$, including the operation itself when it is also a root. A join inherits the union of its parents’ supports.

The TransactionID identifies an occurrence across retries. A unique compensation key identifies the payment obligation if the operation is canceled. Each operation has a nonnegative execution cost $c_u$ paid immediately and a finite compensation cap $w_u \ge 0$ in units of the same resource. Canceling $u$ costs $a_u \in [0, w_u]$ once, even if several roots fail. A retry with an additional charge needs a funded cap of its own. All costs that can become due on cancellation, including downstream fees, must be represented before exposure arises.

### Scope of the guarantee

The account has a free balance $M$ and a protected reserve $H$. Both are immediately spendable for their assigned purpose. Future income and provisional credit cannot fund a Commit Hold. The mediator serializes admission, resolution and release. Every external effect is either covered by an enforceable compensation contract or withheld until final authorization. A root remains unresolved until the mediator records confirmation or failure. A predeclared protocol specifies how to handle missing, unverified or conflicting evidence and what to do when a deadline expires. A timeout that causes cancellation counts as a failure.

### Release is a separate event

A final instruction requires an empty support, current authority and a valid TransactionID for the occurrence. If final release costs $r \ge 0$, the mediator also checks that $M \ge r$. On release it debits $r$ from the free balance and records the payment as an execution cost. If the guard fails, the instruction stays pending. If failure of the guard can instead trigger a payment, the mediator must represent that liability in advance as a separate live obligation, with the guard outcome as its root. Its protection continues until the guard clears or the claim is settled. A contract that allows a late veto must represent that veto as an unresolved root from the start.

### Key notation

| Notation | Meaning |
|---|---|
| $R, F, \mathcal{F}$ | Unresolved roots, failed roots and the family of feasible failure sets |
| $u, D_u, W(S)$ | Operation, its support and the sum of caps for operations with support $S$ |
| $c_u, w_u, a_u$ | Execution cost, compensation cap and actual compensation for operation $u$ |
| $C(F), B, U_k$ | Capped loss, strict reserve and upper bound for at most $k$ failures |
| $M, H$ | Free balance and protected reserve |
| $E, P$ | Cumulative payments for execution and compensation, respectively |
| $\beta, p_i$ | Shortfall tolerance and upper bound on the failure probability of root $i$ |
| $r, r_u$ | Final release cost (§2) and sum of marginal bounds over the support of $u$ (§7) |
| $h(s), h$ | Predictor (§6) and number of mediators (§10) |
| $d_1, d_2, d(b)$ | Distances to the two cores (§6) and fractional cover cost at balance $b$ (§7) |
| $V$ | Total variation of a path (§6) or variance in the Bernstein bound (§9) |

## 3. The least reserve for a causal graph

For a set $F$ of failed roots, define the loss at the contractual caps:

```math
C(F) = \sum_{u \in \mathcal{U}} w_u \mathbf{1}\{D_u \cap F \ne \varnothing\}. \tag{1}
```

Let $\mathcal{F} \subseteq 2^R$ be a nonempty family of feasible final failure sets. The family must include every physically and contractually possible outcome. In the absence of a hard restriction, take $\mathcal{F} = 2^R$. A low probability does not remove a scenario.

**Theorem 1** (Least protected reserve)**.** With execution already funded and no further admissions, the reserve

```math
B = \max_{F \in \mathcal{F}} C(F) \tag{2}
```

covers all compensation payments in every order of resolution. If the joint cap is attainable for a maximizing scenario, $B$ is necessary for a guarantee without recourse to additional funds. The same minimum applies when the contract requires protection against every cost vector within the stated caps.

*Proof.* Fix a feasible final failure set $F$. At every prefix of the resolution sequence, canceled operations form a subset of $\lbrace u : D_u \cap F \ne \varnothing \rbrace$. Compensation for each operation is paid at most once, so cumulative debits are at most $C(F) \le B$. For necessity, take a maximizing $F$ and charge every affected operation its cap. Any protected balance below $B$ is exhausted before all claims can be paid. If the caps cannot be attained together, this argument proves only sufficiency for the actual cost model. □

### How much reserve may the mediator release?

Suppose a resolution cancels a set $\mathcal{D}$ of operations and charges $a \le \sum_{u \in \mathcal{D}} w_u$. Remove canceled operations, remove confirmed roots from surviving supports and retire operations with empty support. Restrict the scenario family to outcomes consistent with the evidence and project onto the remaining roots. Write $B'$ for the new reserve. For every surviving scenario, the old loss equals the sum of the caps for $\mathcal{D}$ plus the remaining loss. Taking a maximum gives

```math
a + B' \le \sum_{u \in \mathcal{D}} w_u + B' \le B. \tag{3}
```

Thus the mediator may pay $a$, set $H' = B'$ and release $H - a - B'$ if $H \ge B$. The model treats payment and the reserve update as one transition. Until payment, the original reserve covers both the surviving work and any unsettled claims. For a claim of unknown size, the mediator keeps its full cap locked. The inequality holds at each prefix, even when resolution order depends on earlier observations. If evidence contradicts every feasible scenario, the model has failed. A contract must specify escalation and additional funding for that situation.

When all roots can fail together, $B = \sum_{u \in \mathcal{U}} w_u$. No scenario search is needed. Each distinct obligation appears once.

### Computing the reserve under a failure budget

The loss $C$ is monotone and submodular. Adding a failed root $i$ to $F$ increases the loss by the weight of operations that depend on $i$ and have escaped every failure in $F$. This increment can only decrease as $F$ grows. For a list of feasible scenarios, one can evaluate each union directly. A short description of the family can hide a much harder problem.

**Proposition 2** (A limit on simultaneous failures)**.** If at most $k$ roots can fail, computing $B$ is NP-hard when $k$ is part of the input. Let $s_i = C(\lbrace i \rbrace)$ and let $s_{(j)}$ be these values in descending order. The following upper bound remains safe through successive resolutions:

```math
U_k = \min\left\{ \sum_{u \in \mathcal{U}} w_u, \; \sum_{j=1}^{\min(k,|R|)} s_{(j)} \right\}.
```

A confirmation leaves $k$ unchanged. A failure can occur only for $k \ge 1$ and reduces $k$ by one. For either event with debit $a$ and updated budget $k'$, the residual bound satisfies $a + U'_{k'} \le U_k$.

*Proof.* Reduce maximum $k$-coverage [7] by making each set a root and each element in the union an operation of unit weight. Its support lists the sets containing it. Maximizing $C(F)$ with $\vert F \vert \le k$ gives exactly the maximum number of covered elements. Conversely, weighted coverage gives the reserve for general caps.

Both terms bound the cost of every feasible union. On confirmation neither term increases. On failure of $i$, the total cap falls by at least $a$. Each surviving singleton quote can only fall. The updated top $k - 1$ singleton quotes, together with the old quote $s_i \ge a$, sum to at most the former top $k$ sum. Both bounds therefore cover the debit plus their own updated value. Taking their minimum preserves the inequality. □

### Why a good search result can leave an account short

Suppose each operation has a compensation cap of one. The following sets list the operations canceled by each of three roots.

```math
A = \{1, 2, 3, 4\}, \quad B_1 = \{1, 2, 5\}, \quad B_2 = \{3, 4, 6\}.
```

With two failures allowed, greedy selection takes $A$ first and covers five operations after the second choice. The pair $B_1, B_2$ cancels all six. A reserve of five therefore fails. Here $U_2 = 6$. A feasible solution to the maximization problem gives a lower bound on the funding requirement.

For a finite explicit family, a direct scan takes $O(\vert \mathcal{F} \vert \sum_u \vert D_u \vert)$ time, assuming nonempty work and constant-time membership tests. For the failure budget, one pass over the supports followed by sorting the root totals computes $U_k$ in $O(\sum_u \vert D_u \vert + \vert R \vert \log(1 + \vert R \vert))$ time.

A mediator can maintain the conservative invariant $H = U_k$ by using this bound consistently for both admission and release. A tighter bound is useful only if the mediator can also fund the updated reserve after evidence arrives.

## 4. Admission and the cost of shared work

Each old scenario $F \in \mathcal{F}$ must extend to some $F^+ \in \mathcal{F}^+$ with $F^+ \cap R = F$ and all existing obligations intact. Thus $C^+(F^+) \ge C(F)$, so the proposed reserve satisfies $B^+ \ge B$. After checking rights, identity and contract terms, the mediator tests funding before incurring the direct cost $c$.

```math
M + H \ge c + B^+, \qquad (M', H') = (M + H - c - B^+, B^+). \tag{4}
```

When $H = B$, the test is $M \ge c + (B^+ - B)$. Free funds cover the full direct cost and any increase in reserve. Adding work with zero compensation caps leaves $B$ unchanged if the old caps and supports stay fixed and the new scenarios project onto exactly the old family. A family that merely preserves every old scenario can still add new combinations. For example, two unit obligations on distinct roots require one unit if joint failure is excluded and two if joint failure is feasible. The same test applies to repeated predictions. Rejection leaves the account unchanged.

**Proposition 3** (Trace invariant)**.** Starting from $M_0 \ge 0$, $H_0 = 0$ and no work, the rules above preserve $M \ge 0$, $H = B$ and $M + H + E + P = M_0$ after each completed event in any finite trace without deposits or withdrawals. Here $E$ and $P$ are cumulative execution and compensation payments, respectively. Execution payments include final release costs.

*Proof.* Admission reduces $M + H$ by $c$ and increases $E$ by $c$. Resolution sets $M' = M + H - a - B' \ge M$ by (3) and increases $P$ by $a$. Both updates install the new reserve. A final release sets $M' = M - r$ and $E' = E + r$. The guard $M \ge r$ ensures that $M' \ge 0$, and neither $H$ nor $P$ changes. Rejection changes nothing. Induction gives the claim. □

### A shipment with two approvals

The two roots are *Customer* (the customer’s confirmation) and *Carrier* (the carrier’s acceptance). Preparing each side costs one unit. Preparing a joint loading slot costs two. The three cancellation caps are 3, 4 and 5. The shared slot is canceled once if either approval fails.

![Figure 2: The shipment example with a shared loading slot.](figures/figure-2.png)

**Figure 2.** Summing the two individual cancellation quotes gives 17. The joint maximum is 12. Counting the shared slot twice would prevent an actor with 16 units from preparing all three operations at a direct cost of 4.

If the customer cancels first (Table 1), the mediator pays 8 and retains 4. Carrier acceptance frees the remaining 4. In the reverse order the mediator releases 4 first and then pays 8. The same work is canceled in both cases.

**Table 1.** Balances after each event in the shipment example when the customer cancels first.

| Event | Free $M$ | Locked $H$ | Spent $E$ | Paid $P$ |
|---|---:|---:|---:|---:|
| Open account | 16 | 0 | 0 | 0 |
| Prepare customer side | 12 | 3 | 1 | 0 |
| Prepare carrier side | 7 | 7 | 2 | 0 |
| Prepare shared slot | 0 | 12 | 4 | 0 |
| Customer cancels | 0 | 4 | 4 | 8 |
| Carrier accepts | 4 | 0 | 4 | 8 |

## 5. What must the regulator remember?

In the terminology of the Good Regulator theorem, the mediator acts as the regulator when it decides which operations to admit and how much to reserve [5, 16]. The mediator can discard a distinction if doing so leaves every required answer unchanged. Preserving an optimal action, preserving a transition model and preserving a set of loss quotes are different tasks [12]. Here the query is precise. For a fixed labeled root set $R$, what would the cancellation cost at the caps be if any specified subset of roots failed?

For every nonempty $S \subseteq R$, aggregate the caps of operations with exactly that support,

```math
W(S) = \sum_{u : D_u = S} w_u, \qquad W(\varnothing) = 0.
```

The loss in (1) is a weighted coverage function. The following application of the coverage transform [4] gives a useful boundary for disclosure.

**Theorem 4** (Minimal information for cancellation quotes)**.** Two graphs with the same labeled roots give identical $C(F)$ for every $F \subseteq R$ if and only if they have identical $W$. Consequently, every representation that gives exact answers to all such queries determines $W$ on its image.

*Proof.* Given $W$, sum $W(S)$ over the supports meeting $F$. Conversely, for any $T \subseteq R$, subtract the quote for failing all roots outside $T$ from the quote for failing every root. The difference sums the weights of exactly those supports contained in $T$:

```math
G(T) = C(R) - C(R \setminus T) = \sum_{S \subseteq T} W(S).
```

Recover $W(T) = G(T) - \sum_{S \subsetneq T} W(S)$ in increasing order of cardinality. If an exact representation assigns the same value to two graphs, their answers coincide and so do their recovered weights. The resulting assignment of weight tables is well defined and unique on the image of the representation. □

### A single number observed over time

From a common initial state, suppose any subset of roots can confirm first, with every failure set on the remaining roots still feasible. The mediator must report the exact reserve after each such sequence, using only its initial state and the confirmations. No new work enters. For any $F \subseteq R$, confirm exactly the roots in $R \setminus F$. The remaining roots can all fail together, so the new reserve equals the original $C(F)$. Thus any state sufficient to report the reserve after every such continuation determines $W$, even if each answer is just one number.

A fixed order can hide information. Suppose root 1 must resolve before root 2. In one graph, two operations with unit caps depend separately on roots 1 and 2. In the other, the first depends on root 1 and the second on both roots. In both graphs successive confirmations yield reserves of 2, 1 and 0. Failure of root 1 alone costs 1 in the first graph and 2 in the second.

### A boundary for an organizational model

In Figure 2, splitting the shared slot into operations with caps 2 and 3 on the same support preserves every quote. A pair of separate obligations with caps 8 and 9 gives the same single-root quotes but a joint quote of 17 (Figure 3). A regulator that retains only single-root totals loses a distinction worth five units.

Minimality here concerns the partition induced by all quote queries. A single worst-case query may need only one number. Actual settlement still requires transaction identities, contracts and an audit trail.

On confirmation, delete the root from each support and merge equal nonempty supports. On failure, remove supports containing the root. Their total weight bounds the debit. Both updates can be computed from $W$.

![Figure 3: Same individual losses, different joint losses.](figures/figure-3.png)

**Figure 3.** Each arrow links a failed approval to an operation it cancels. The circles show compensation caps. Both failures cancel the shared slot only once, so the joint loss on the left is 12 instead of 17.

## 6. What a forecast can certify

A world model can rank proposals and predict how they resolve. To price risk, the mediator needs a statement about a particular event, such as cancellation before a contractual deadline, conditional on the evidence used to admit the proposal. The distribution of embeddings across observations does not determine this conditional law.

### A perfectly predictable failure

A *core* is a region in a model’s state space assigned to one contract outcome. In the gap between two cores, consider a rule that proposes the outcome associated with the nearer core. The next core reached confirms or cancels that proposal. A controller using hysteresis may remember a previous label while in the gap. Assume initially that no label is stored.

Let $s_0 \sim \mathcal{N}(0, 1)$, $s_{t+1} = -s_t$ and $h(s) = -s$. The marginal law stays standard Gaussian and the prediction residual $\varepsilon = \vert h(s_{t-1}) - s_t \vert$ is zero. Set $I_1 = [-2, -1]$ and $I_2 = [0.5, 2]$.

![Figure 4: The state crosses from the gap near core 1 into core 2.](figures/figure-4.png)

**Figure 4.** The closer core loses with certainty. The predictor correctly anticipates the crossing. The error enters when a decision rule substitutes proximity for dynamics.

At $s_t = -0.9$ the distances to the two cores are $d_1 = 0.1$ and $d_2 = 1.4$. Half the difference is the distance to the midpoint of this gap. As a heuristic, estimate the probability of crossing that midpoint using a centered Gaussian displacement with scale $\sqrt{\sigma_0^2 + \varepsilon^2}$. With $\sigma_0 = 0.1$, the one-sided tail probability is

```math
\rho = 1 - \Phi\left( \frac{d_2 - d_1}{2\sqrt{\sigma_0^2 + \varepsilon^2}} \right) = 1 - \Phi(6.5) \simeq 4.016 \times 10^{-11},
```

where $\Phi$ is the standard normal distribution function. Yet $s_{t+1} = 0.9 \in I_2$. The conditional probability of cancellation is one throughout the positive-probability interval $[-0.95, -0.85]$, where $d_2 - d_1 = -0.5 - 2s_t$. Hence the maximum heuristic score over this interval is $1 - \Phi(6) \simeq 9.866 \times 10^{-10}$ at $-0.85$.

LeJEPA uses Gaussian regularization for representations [2]. Work on latent recovery specifies additional conditions on dynamics [11]. Das and Chaudhari [6] question both the empirical fit and the desirability of isotropy. The example grants exact isotropy. Even then the mediator needs a separately justified model of the resolution event, including timeouts, vetoes and faults.

### A limited role for hysteresis

If distinct cores are separated by $2\delta > 0$, summing the distances between visits shows that a path with total variation $V$ changes cores at most $\lfloor V/(2\delta) \rfloor$ times. Repeated messages within one core do not count as changes. Remembering a label gives no authority to spend or release.

## 7. When a contract permits a shortfall risk

Pay the direct costs of a fixed batch and segregate its reserve until closure. These funds may be used only to pay the batch’s claims. Let $\mathcal{I}$ contain all admission information, including the policy, model version, dependencies and deadlines. Let $F$ be the final failure set. Given its conditional law and a tolerance $0 \lt \beta \lt 1$, the least balance covering capped losses with probability at least $1 - \beta$ is

```math
b_\beta = \min\{b \ge 0 : \Pr(C(F) > b \mid \mathcal{I}) \le \beta\}. \tag{5}
```

This balance is the value-at-risk (VaR) of the loss at level $1 - \beta$ under the conditional law. Equation (2) defines a worst-case scenario risk measure [1]. It takes the maximum capped loss over all feasible failure sets. Cumulative compensation payments are nonnegative and never exceed the final capped loss. Conditional on admission information, the guarantee therefore covers all prefixes simultaneously while the reserve stays dedicated to the batch. The conditional risk can rise as evidence arrives. For example, a single unit claim triggered with probability equal to the tolerance permits a zero reserve at admission. Once failure is observed, the shortfall is certain.

### Unknown dependence

Suppose we have valid conditional upper bounds $\Pr(i \in F \mid \mathcal{I}) \le p_i$ and a known family $\mathcal{F}$ of feasible failure sets. The classical probability bounds construction [9] gives the exact worst-case tail probability at balance $b$ as a finite linear program over scenario probabilities $q_F$:

```math
\begin{aligned}
\tau(b) = \max_{q} \quad & \sum_{F \in \mathcal{F} : C(F) > b} q_F \\
\text{subject to} \quad & \sum_{F \in \mathcal{F}} q_F = 1, \quad q_F \ge 0, \quad \sum_{F \ni i} q_F \le p_i \quad (i \in R).
\end{aligned} \tag{6}
```

Each feasible vector defines an admissible law and conversely. If at least one admissible law exists, define the robust reserve $b_{\mathrm{rob}}$ as the smallest $b \in \lbrace 0 \rbrace \cup \lbrace C(F) : F \in \mathcal{F} \rbrace$ with $\tau(b) \le \beta$. It is the worst-case VaR over admissible laws. The program may have exponentially many variables.

### The price of dependence

Return to Figure 2. Each failure has conditional probability 0.10. At $\beta = 0.02$ the independent law and the common-failure law lead to different budgets (Table 2).

**Table 2.** Losses and reserves for the shipment under the independent and common-failure laws.

| Conditional law | Neither | Customer only | Carrier only | Both | Reserve |
|---|---:|---:|---:|---:|---:|
| Loss at caps | 0 | 8 | 9 | 12 | |
| Independent | 0.81 | 0.09 | 0.09 | 0.01 | 9 |
| Common failure | 0.90 | 0 | 0 | 0.10 | 12 |

With only the marginal bounds, the common-failure law forces the strict reserve of 12. Under independence, 9 suffices, and every smaller balance fails to cover at least the carrier-only outcome. Both amounts exclude the four units already spent on execution.

### How large is the loss in the tail?

Under independence, the 98th percentile is 9. Expected shortfall (CVaR) averages losses over the worst two percent of probability mass [14]. One percentage point comes from loss 12 and one from the nine percent at loss 9. Thus CVaR is $(0.01 \cdot 12 + 0.01 \cdot 9)/0.02 = 10.5$. The strict reserve is 12.

### Exactly when do marginal bounds allow a smaller reserve?

To decide whether any reduction is possible, it suffices to bound the probability of the largest loss. The size of a safe reduction is a separate question.

**Theorem 5** (Criterion for a reduction)**.** Consider a fixed batch with $B > 0$, $\mathcal{F} = 2^R$ and $0 \lt \beta \lt 1$. Conditional on $\mathcal{I}$, a law is admissible if and only if it satisfies $\Pr(i \in F \mid \mathcal{I}) \le p_i$ for all $i$. Let $\mathcal{H}$ be the family of inclusion-minimal failure sets $J$ with $C(J) = B$. Define

```math
\lambda^{\ast} = \max\left\{ \sum_{J \in \mathcal{H}} x_J : x_J \ge 0, \; \sum_{J \ni i} x_J \le p_i \text{ for all } i \in R \right\}.
```

The worst-case probability of full loss is $\min(1, \lambda^{\ast})$. The robust reserve is strictly smaller than $B$ if and only if $\lambda^{\ast} \le \beta$.

*Proof.* Every full-loss scenario contains a minimal one. Move its probability to one such subset, and move all remaining probability to the empty set. This preserves full-loss probability and cannot increase any marginal. The resulting masses satisfy the displayed constraints and sum to at most one on $\mathcal{H}$. Conversely, scale an optimal solution down proportionally if its mass exceeds one. Assign unused mass to the empty set. This law attains the bound. The largest attainable loss strictly below $B$ exists since $C(\varnothing) = 0$. The strict upper tail above this value consists exactly of the full-loss scenarios. Any smaller reserve has at least that tail probability. □

Putting probability $\min_i p_i$ on all roots failing together and the rest on none shows that $\beta \lt \min_i p_i$ forces the strict reserve. This sufficient condition can be loose. If failure of either of two roots cancels the only operation, disjoint failure events with marginal bounds 0.1 each can cause full loss with probability 0.2.

### A case with overlapping routes to full loss

Take three unit obligations supported by $\lbrace 1, 2 \rbrace$, $\lbrace 2, 3 \rbrace$ and $\lbrace 1, 3 \rbrace$. Each pair of failures cancels all work. If each marginal is bounded by 0.10, summing the three constraints gives $2 \sum_J x_J \le 0.30$. Assigning 0.05 to each pair attains the bound. The threshold for a reduction is therefore 0.15. At exactly this tolerance, the robust reserve falls from 3 to 2. A single failure costs 2, and disjoint single-failure events can have total probability 0.30.

### What makes the difference in the shipment?

Keep $\beta = 0.02$ and the customer bound at 0.10. Reduce the carrier bound to 0.01. Loss above 8 requires carrier failure, so its probability is at most 0.01. A customer-only failure with probability 0.10 makes every smaller reserve insufficient. The robust reserve falls from 12 to 8 without an independence assumption.

Joint information can reduce the reserve, as in the independent shipment example. A sufficiently small upper bound on the failure probability of a root required for every full-loss scenario can also reduce it.

### A one-pass test that returns a funding amount

In the full scenario family every operation with a positive cap must be canceled to incur loss $B$. A mediator can use any one of these operations to test whether a smaller reserve meets the batch’s risk limit. Under the assumptions of Theorem 5, only live operations enter the scan. Each has $D_u \ne \varnothing$. Set

```math
\mathcal{U}_+ = \{u \in \mathcal{U} : w_u > 0\}, \quad r_u = \sum_{i \in D_u} p_i, \quad r_{\min} = \min_{u \in \mathcal{U}_+} r_u.
```

**Corollary to Theorem 5.** The packing value satisfies $\lambda^{\ast} \le r_{\min}$. The following reserve suffices under every admissible joint law.

```math
b_{\mathrm{scan}} = B - \max(\{w_u : u \in \mathcal{U}_+, r_u \le \beta\} \cup \{0\}). \tag{7}
```

*Proof.* Every $J \in \mathcal{H}$ meets $D_u$ for every $u \in \mathcal{U}_+$. For any feasible packing,

```math
\sum_{J} x_J \le \sum_{i \in D_u} \sum_{J \ni i} x_J \le r_u.
```

If $u$ survives, capped losses are at most $B - w_u$ since $B = \sum_v w_v$. Hence $\Pr(C(F) > B - w_u \mid \mathcal{I})$ is at most the probability that a root in $D_u$ fails. By the union bound, this probability is at most $r_u$. Taking the maximum in (7) gives the stated bound. □

The mediator can compute the total, the smallest sum and the largest qualifying cap in $O(\sum_u \vert D_u \vert)$ arithmetic operations with constant extra space given indexed marginal bounds. The shipment with a carrier bound of 0.01 qualifies for a reduction of 4 at $\beta = 0.02$. The shared slot has a larger cap of 5, but the sum of the marginal bounds over its support is 0.11. The rule returns 8, which is exact here.

### When the bound is exact

If the positive-cap supports are pairwise disjoint, $\lambda^{\ast} = r_{\min}$. For $r_{\min} = 0$ the upper bound suffices. Otherwise select one root from each support independently, choosing $i \in D_u$ with probability $p_i/r_u$. Each selection is a minimal full-loss set. Assign total packing mass $r_{\min}$ to the resulting distribution. Root $i$ receives load $r_{\min} p_i/r_u \le p_i$, proving feasibility. Independence is used here to construct packing weights and imposes no assumption on the actual failures.

With $\ell$ disjoint pairs there are $2^\ell$ minimal full-loss sets, yet the scan gives the exact threshold in linear time. For three pairs with all bounds 0.10, each of the eight sets can carry mass 1/40. The total is 0.20. Exactness of this threshold does not imply that (7) gives the smallest reserve for every tolerance.

### Where the shortcut stops

In the triangle example above, $r_{\min} = 0.20$ and $\lambda^{\ast} = 0.15$. At $\beta = 0.15$ the scan keeps 3 while the exact robust reserve is 2. A zero-cap operation ($w_u = 0$) must be excluded from the minimum because it may survive full loss. An operation with $c_u = 0$ and $w_u > 0$ must still be included.

The scan selects a single operation. If several operations depend only on the same root, they all survive whenever that root confirms. To apply the same argument to a group with additional dependencies, bound the probability that any root in the union of its supports fails.

### One risk budget for several operations

Suppose two operations with compensation caps 2 and 3 depend only on customer approval. A third operation with cap 4 depends only on carrier approval. The bounds on failure probability are 0.01 for the customer and 0.10 for the carrier. At $\beta = 0.02$ the strict reserve is 9 and the single-operation scan returns 6. When the customer confirms, both customer operations survive. Reserving 4 therefore suffices. A carrier-only failure with probability 0.10 makes every smaller amount inadequate.

Only the two rows of Table 3 involving customer failure have total losses above 4. Their combined probability is bounded by the customer marginal, even if carrier failure is dependent on customer failure.

**Table 3.** Losses at the caps for each failure set when two operations depend only on customer approval.

| Failure set | Customer loss | Carrier loss | Total |
|---|---:|---:|---:|
| Neither | 0 | 0 | 0 |
| Customer only | 2 + 3 | 0 | 5 |
| Carrier only | 0 | 4 | 4 |
| Both | 2 + 3 | 4 | 9 |

**Root-set rule.** Under the assumptions of Theorem 5, select $X \subseteq R$ at admission. If $\sum_{i \in X} p_i \le \beta$, a sufficient balance is

```math
b(X) = C(R \setminus X) = B - \sum_{u : D_u \subseteq X} w_u. \tag{8}
```

*Proof.* The probability that any root in $X$ fails is at most $\sum_{i \in X} p_i$ by the union bound. If no such root fails, $F \subseteq R \setminus X$, so $C(F) \le C(R \setminus X)$ by monotonicity. The operations that escape cancellation when every root outside $X$ fails are exactly those with support contained in $X$. This proves both equalities and the probability bound. □

### Three ways to compute a sufficient amount

1. **Group identical supports.** Apply (7) to the positive entries $W(S)$ of Theorem 4. Denote the resulting reserve by $b_{\mathrm{grouped}}$. The weight table stores one entry per distinct support.
2. **Choose a feasible set.** Starting with $X = \varnothing$, add supports while the union stays within budget. Count each root’s marginal bound once. Evaluate (8) on the union, including every support it contains. Any feasible choice is safe.
3. **Optimize over sets.** Let $b_{\mathrm{set}} = \min_{X : \sum_{i \in X} p_i \le \beta} b(X)$. The empty set and each qualifying support are feasible. Grouping cannot decrease the largest qualifying deduction. Thus

```math
b_{\mathrm{rob}} \le b_{\mathrm{set}} \le b_{\mathrm{grouped}} \le b_{\mathrm{scan}} \le B.
```

Even with one operation per root and singleton supports, maximizing the deduction is a 0–1 knapsack problem with values $w_i$, weights $p_i$ and capacity $\beta$. With caps $(5, 3, 3)$, bounds $(0.02, 0.01, 0.01)$ and $\beta = 0.02$, choosing the largest cap first reserves 6. Selecting the last two roots reserves 5.

In Section 3 the search maximizes losses. Missing the worst scenario can leave an account short. Here the search minimizes sufficient reserves. Ending it early with a feasible set can leave excess funds locked.

### Why the best root set can still reserve too much

For the fixed batch in (6), allow any family $\mathcal{F}$ containing $\varnothing$. Keep the conditional marginal bounds and the condition $0 \lt \beta \lt 1$. For $b \ge 0$ let $\mathcal{A}_b = \lbrace F \in \mathcal{F} : C(F) > b \rbrace$.

If $\sum_{i \in X} p_i \le \beta$, the union bound gives a sufficient reserve $\max_{F \in \mathcal{F} : F \cap X = \varnothing} C(F)$. It is at most $b$ exactly when $X$ meets every member of $\mathcal{A}_b$. In the full family the maximum is attained at $R \setminus X$, giving (8).

**Fractional cover criterion.** Allow nonnegative root weights and define

```math
d(b) = \min_{y \ge 0} \left\{ \sum_{i \in R} p_i y_i : \sum_{i \in F} y_i \ge 1 \text{ for every } F \in \mathcal{A}_b \right\}. \tag{9}
```

Then $\tau(b) = \min\lbrace 1, d(b) \rbrace$; hence $b \ge b_{\mathrm{rob}}$ if and only if $d(b) \le \beta$. Restricting each weight to zero or one gives the root-set test.

*Proof.* For feasible $y$, $\mathbf{1}\lbrace C(F) > b \rbrace \le \sum_{i \in F} y_i$. Taking conditional expectations gives $\tau(b) \le d(b)$. The dual of (9) maximizes $`\sum_{F \in \mathcal{A}_b} x_F`$ over $x_F \ge 0$ with $`\sum_{F \ni i} x_F \le p_i`$ for each $i$. Every violating set is nonempty, so the cover is feasible and the packing is bounded. By strong duality the optimal packing has mass $d(b)$. Scale it down to one if necessary. Otherwise put unused mass on $\varnothing$. The resulting law attains $\min\lbrace 1, d(b) \rbrace$, even if $\mathcal{A}_b$ is empty. □

**Connection to Theorem 5.** In the full family with $B > 0$, let $b_-$ be the largest loss below $B$. Only full losses exceed $b_-$. Moving each packing mass to a minimal full-loss subset cannot increase any root load, so $d(b_-) = \lambda^{\ast}$.

**Why the empty scenario matters.** With two roots, take one operation with a unit cap per root, set both bounds to 3/5 and require at least one failure. At $b = 1$, the cover costs 3/5. Yet the probability of both failures is at most $3/5 + 3/5 - 1 = 1/5$, attained by assigning 2/5 to each singleton and 1/5 to the pair.

### The gap in the triangle

With all failure sets feasible at $b = 2$, a binary cover must select at least two roots, and the minimum cost is 0.20. Weights 1/2 on all three roots cover every pair at cost 0.15. Summing the pair constraints proves optimality. At $\beta = 0.15$ the best root set reserves 3 and fractional weights certify 2. If at most one root can fail, $B = 2$ and $\tau(1) = 0.30$ by assigning 0.10 to each singleton and 0.70 to $\varnothing$.

**Comparison with (6).** In 3,799 tests (Section 9), the best root set improves on the scan 1,560 times (Table 4). Fractional weights close all 32 remaining gaps.

**Table 4.** Three sufficient reserves compared with the exact robust reserve in 3,799 tests.

| Rule | Exact matches | Above exact | Below exact |
|---|---:|---:|---:|
| One operation, (7) | 2,207 | 1,592 | 0 |
| Best root set, (8) | 3,767 | 32 | 0 |
| Fractional cover, (9) | 3,799 | 0 | 0 |

Each support represented in a test instance occurs only once, so grouping leaves the scan unchanged. The cover uses one variable per root. Only inclusion-minimal violating sets need constraints, but there may still be exponentially many.

## 8. Execution and compensation

Under the strict rule, the execution DAG may grow while prior assumptions are open. Each extension records its dependencies and passes the funding test in (4) before it takes effect. A positive balance that can still disappear is excluded from free funds. An implementation that allows spending such credits must first record those dependencies and price their cancellation. Hidden balance dependencies break the model.

### Sub-Cone Pruning

Time Warp propagates rollback through causal messages in optimistic simulation [10]. Here the trigger is a failed contractual dependency. Each affected operation has an explicit compensation key and a funded limit. A compensating action can leave the original event visible in the journal. Each accepted occurrence retains its TransactionID, contract version and causal record across retries. The mediator records the resolution against a consistent snapshot. An identical retry returns the recorded outcome or its pending status. The mediator rejects stale updates and routes conflicting evidence to the predeclared evidence protocol. On failure, the mediator traverses the snapshot taken just before resolution, while the newly failed roots are still active. It visits only the failed roots and their active descendants. We call this procedure *Sub-Cone Pruning*. Edges point from prerequisites to dependent work. For traversal, assign each vertex a local integer ID so that IDs increase along every edge. These local IDs serve only to order the traversal.

1. Initialize an empty min-heap, an empty set of scheduled IDs and an empty list $L$. Offer each failed root. An offer schedules a vertex only if it is active and its ID has not yet been scheduled in this wave.
2. While the heap is nonempty, extract its smallest ID, append the corresponding vertex to $L$ and offer every direct child. Mark each vertex as scheduled when it is inserted into the heap.
3. Freeze the affected operations to prevent their release. Execute the corresponding compensation plan in reverse order of $L$ when children must be undone before parents. Skip evidence-only vertices and use each compensation key once.
4. Record each payment once against its compensation key. Removing an operation from the live graph leaves its unpaid claim in the settlement ledger. Funds covering an unpaid claim remain locked until settlement. Once all payments in the wave have settled, commit the updated supports and release the surplus under (3). Confirmation removes a dependency and permits release only after the last prerequisite is satisfied and the final guard passes.

**Proposition 6** (Sub-Cone Pruning)**.** Assume the input lists each newly failed active root once, the active DAG retains every live dependency path and previously canceled vertices have no live descendants. For $n$ visited vertices and $m$ scanned outgoing edges, the list contains the active descendants of the failed roots, including those roots, exactly once in increasing ID order. With a preallocated, initially clear mark array, the traversal uses a binary heap and indexed marks, taking $O(m + n \log(1 + n))$ time and $O(n)$ additional space per wave.

*Proof.* Every insertion follows a causal path. Induction along each live path ensures eventual insertion. Each vertex enters the heap once. Newly offered vertices have larger IDs than the extracted parent, and the heap always removes the smallest pending ID. There are $n$ insertions, $n$ removals and $m$ edge scans. Every marked vertex appears in $L$. Clearing just those marks takes $O(n)$ time. □

This bound excludes reserve optimization, persistent storage, support updates and external calls. An append-only journal can store the result. A crash between an external call and its receipt requires an idempotent counterparty or reconciliation. During recovery the mediator must keep pending liabilities funded and block conflicting releases. The accounting invariant applies at completed event boundaries. It gives no deadline for settlement.

## 9. Reproducible checks

The [V5.2 reproduction archive](https://github.com/corezoid/research/releases/tag/papers/from-prediction-to-commitment/verification-v5.2) contains `verify.py` and its reference output, `results.txt`. Run `python3 verify.py` with Python 3.10 or later and compare the output with `results.txt`. The program uses only the standard library. It computes failure costs by two routes. One propagates support sets forward and evaluates (1). The other traverses the DAG from each newly failed root, checking that a shared operation appears only once. The checks exercise finite instances of the mathematical model.

### Exhaustive graph family

Label six vertices $0, \ldots, 5$. Vertices $0, 1, 2$ are roots. Each vertex $j \in \lbrace 3, 4, 5 \rbrace$ may have any subset of earlier vertices as parents. This yields $2^{3+4+5}$ = 4,096 DAGs. Assign caps $(2, 3, 4, 5, 7, 11)$ in vertex order. Vertices unreachable from any root have empty support. They lie outside $\mathcal{U}$ and contribute neither liability nor a deduction in (7). For each graph, evaluate all eight failure sets, recover all seven support weights and process all six orders of the three decisions for each failure set (Table 5). Charge the cap on each cancellation.

**Table 5.** Deterministic enumeration results. Counts describe this family of labeled graphs. They provide no estimate of the frequency of overlap in deployed systems.

| Check or observation | Count |
|---|---:|
| Graphs enumerated | 4,096 |
| Graphs where summing single-root quotes overstates joint loss | 3,818 |
| Failure sets checked against independent DAG traversal | 32,768 |
| Ordered resolution traces checked for payment and conservation | 196,608 |
| Feasible single-root transitions in the restricted-family test | 9,120 |
| Failed checks | 0 |

### Restricted failures and boundary cases

A second fixture has supports $\lbrace 1 \rbrace$, $\lbrace 2 \rbrace$, $\lbrace 3 \rbrace$, $\lbrace 1, 2 \rbrace$, $\lbrace 2, 3 \rbrace$, $\lbrace 1, 2, 3 \rbrace$ with the same caps. Enumerate every nonempty family of the eight final outcomes, giving 255 families. For each compatible partial assignment, branch on each unresolved root and check (3). When costs reach their caps, at least one feasible branch attains equality for each chosen next root.

For each of the 255 families on three roots, project onto the first two roots and then restore the third. Keep the three old operations on $\lbrace 1 \rbrace$, $\lbrace 2 \rbrace$, $\lbrace 1, 2 \rbrace$ with caps 2, 3, 4. Add a cap of 5 on each nonempty support in turn. All 255 · 7 = 1,785 extensions satisfy $B^+ \ge B$, and the funding test in (4) agrees with the free-balance test.

With marginal bounds of 0.10, rational enumeration of (6) gives shipment tail probabilities 1/5, 1/10, 1/10, 0 at balances 0, 8, 9, 12. Table 6 uses $\beta = 0.02$ and, in the independent case, sets each marginal to its bound.

**Table 6.** Reserves at tolerance 0.02 for the two fixtures under three assumptions.

| Fixture | Independent | Unknown dependence | Strict |
|---|---:|---:|---:|
| Shipment | 9 | 12 | 12 |
| Three roots | 28 | 32 | 32 |

For the triangle with bounds 0.10 and for three separate unit-cap operations with bounds 0.60, test every family containing $\varnothing$ at $b = 0, 1, 2, 3$. All 2 · 128 · 4 = 1,024 tail probabilities from (6) agree with the values from (9) after those values are capped at one.

### Admissions between resolutions

For three roots, schedule one proposal per root and one resolution per root, with each proposal preceding its own resolution. The $6!/2^3 = 90$ schedules include proposals made after earlier evidence has arrived. Each proposed operation depends on its own root and, if the next root in the cycle is still open, on that root. Direct costs are $(1, 1, 2)$ and caps are $(3, 4, 5)$. Initial balances range over $\lbrace 4, 8, 12, 20 \rbrace$. When the initial balance is 8, the program sums the caps of all operations canceled in a wave, divides the sum by two and rounds the result down to an integer. All other runs pay the full caps.

Allow at most one failure or at most two failures, giving four and seven outcomes, respectively. The 90 · 4 · (4 + 7) = 3,960 traces contain 7,414 accepted proposals, 4,466 rejections and 11,880 resolutions. Of the admissions, 1,738 occur after a resolution. After each event, the V5.2 program recomputes the reserve from compatible original scenarios. It also checks nonnegativity and conservation on the recorded balances. These checks alone cannot establish that each payment was made or charged to the right category. The schedules contain no separate final release event.

### Conservative funding and account boundaries

Give each of the seven nonempty supports on three roots an integer cap in $\lbrace 0, 1, 2 \rbrace$. For all $3^7$ assignments and $k = 0, 1, 2, 3$, compare $U_k$ with the exact reserve. The bound exceeds the exact amount in 628 of 8,748 cases. All 45,927 feasible single-root transitions satisfy Proposition 2. In the greedy example, the heuristic covers five operations, while the optimum is six.

For the second fixture, assign the first three supports to one of two accounts and the last three to the other. Vary the six caps over $\lbrace 0, 1, 2 \rbrace$ and $k$ over $\lbrace 1, 2, 3 \rbrace$. Of 2,187 comparisons, 216 have a strict pooling gain. Replaying all 3,960 mixed schedules with $H = U_k$ also preserves solvency and conservation at every event. In these schedules the two reserve rules agree at every proposal and after every event. To see how they can differ, allow at most two failures among roots 1, 2 and 3. With three units of capital and zero direct costs, admit three unit obligations, one per root. Both rules reserve two units. Propose a fourth unit obligation canceled by the failure of root 1 or root 2. At most three obligations can be canceled together, but the two largest individual quotes sum to four. The exact rule admits the fourth operation and the conservative rule rejects it.

### Checking the reduction criterion

For each of the 127 nonempty selections of the seven supports, assign unit weights to selected supports. For marginal bounds $(0.1, 0.1, 0.1)$, $(0.1, 0.2, 0.5)$ and $(0.6, 0.6, 0.6)$, solve both the full probability program and the packing problem in Theorem 5 by rational vertex enumeration. In all 381 cases, the full-loss probability agrees with the packing value capped at one. The scan gives $r_{\min} = \lambda^{\ast}$ in 377 cases. For each instance, test $\beta = 0.1, 0.2, \ldots, 0.9$ plus $\lambda^{\ast}$ and $\lambda^{\ast} - 0.001$ when $0 \lt \lambda^{\ast} \lt 1$, removing duplicates. All 3,799 comparisons satisfy the exact criterion and the upper bound in (7). The scan certifies 2,583 reductions. The program also tests every integer balance from zero through $B$. In all 1,725 comparisons, the worst-case tail probability from (6) equals $\min\lbrace 1, d(b) \rbrace$, where $d(b)$ is the fractional cover cost from (9). The program enumerates all root sets for (8). The resulting counts describe these fixtures alone.

### A stress test for the distance heuristic

For this separate test, take $\beta = 0.01$, $N = 10$ and unit loss per cancellation. If independent Bernoulli cancellations really had probability $\rho$, a sufficient one-sided Bernstein buffer above $N\rho$ would be [3]

```math
t_\beta = \sqrt{2N\rho(1 - \rho)\log(1/\beta)} + \frac{2}{3}\log(1/\beta).
```

Indeed, putting $V = N\rho(1 - \rho)$ gives $t_\beta^2 \ge 2(V + t_\beta/3)\log(1/\beta)$ in the Bernstein bound. Substituting the heuristic score at $s = -0.9$ gives $t_\beta \simeq 3.07017$. Even with the largest score over the interval described after Figure 4, the nominal total is below 3.1. All ten proposals actually fail, costing 10. The assumed event probability is false.

These finite checks cover specified graph families and serialized account updates. They do not certify a production runtime, a learned model or a distributed recovery protocol.

## 10. Several mediators and one obligation

Let $j = 1, \ldots, h$ index mediators using the same unit of account and the same feasible global scenarios. Assign every compensation key to exactly one payer, or split its cap into disjoint shares $w_{uj} \ge 0$ with $\sum_j w_{uj} = w_u$. Each share inherits the operation’s complete support, including dependencies that cross actor boundaries. Write $C_j(F)$ for the loss in (1) computed using these shares.

**Proposition 7** (Cost of separate accounts)**.** Assume the contract requires protection against every vector of charges within the assigned caps in each feasible scenario. With fixed shares and no transfers, the minimum total funding for separate accounts satisfies

```math
B_{\mathrm{sep}} = \sum_{j} \max_{F \in \mathcal{F}} C_j(F) \ge B_{\mathrm{pool}} = \max_{F \in \mathcal{F}} \sum_{j} C_j(F) = B.
```

Equality holds exactly when some feasible scenario simultaneously maximizes every local loss. When the two amounts coincide, separate accounts already attain the pooled minimum.

*Proof.* For each account, choose a scenario that maximizes its local loss and charge every affected share in that account at its cap. The contract requires the account to cover that amount. The maximizing scenarios may differ across accounts. Theorem 1 gives sufficiency for each account. The local losses sum to the original loss in each scenario. At a pooled maximizer the gap equals the sum of the nonnegative differences between each local maximum and the realized local loss. It vanishes exactly when each difference vanishes. For a contract covering only realizable charges, the separate minimum still holds if each account can attain its local caps jointly in some local maximizing scenario. The pooled minimum needs a corresponding argument for all affected caps in a global maximizing scenario. Absent such evidence, the caps alone give sufficient funding levels. □

In Figure 2, assign the customer’s cap of 3 and the shared slot’s cap of 5 to one payer and the carrier’s cap of 4 to another. If both roots may fail, separate and pooled funding each require 12. If a hard contract excludes joint failure, separate funding still requires 12, while pooled funding requires 9. The three-unit difference comes from the incompatible local maxima.

### Delegation and settlement

In a pooled account the actor that controls the reserve must see each claim before the funds are released elsewhere. In a separate account it must see all remote events capable of canceling its own operations. The cost comparison assumes the same failure scenarios under both arrangements. A change in who may authorize a cancellation can change that family.

A mediator that assumes responsibility for a downstream payment must include that payment in the corresponding compensation cap. A share already assigned and funded elsewhere must be counted once. For a split obligation, identify each share by its compensation key and payer, and deduplicate settlement at that level. Each admission needs a consistent decision on all shares. The result leaves the distributed commit protocol open.

Separate protection costs more if and only if the accounts cannot reach all their individual peak losses together. With fixed shares, realizing a strict saving requires authorized access to shared funds at settlement.

### Pooling at a fixed probability of shortfall

Proposition 7 concerns strict reserves. Under the quantile rule, applying the same tolerance to each account and to the pool gives different risk guarantees. The distinction matters even for independent failures [1].

Consider two independent batches. Each loses 10 with probability $\pi = 3/200$ and zero otherwise. At $\beta = 0.02$, each batch can have a separate reserve of zero. The chance of a positive aggregate loss is

```math
1 - (1 - \pi)^2 = \frac{1191}{40000} = 0.029775 > 0.02.
```

The chance of a loss above 10 is $\pi^2 = 0.000225$, so the pooled quantile is 10. With two zero reserves, the probability of at least one shortfall is nearly three percent. A pooled limit of two percent requires stricter protection (Table 7).

**Table 7.** Total reserve and probability of any shortfall for two independent batches under three rules.

| Rule | Total reserve | Probability of any shortfall |
|---|---:|---:|
| Separate, 0.02 allowed per batch | 0 | 0.029775 |
| Pooled, 0.02 allowed in total | 10 | 0.000225 |
| Separate, 0.01 allowed per batch | 20 | 0 |

Evaluate all probabilities under the same joint law and, for conditional guarantees, given the same information. For a common target, assign local tolerances with $\sum_j \beta_j \le \beta$. If each loss $L_j$ is covered by $b_j$ except with probability at most $\beta_j$, then

```math
\Pr\left( \sum_{j} L_j > \sum_{j} b_j \right) \le \Pr\left( \bigcup_{j} \{L_j > b_j\} \right) \le \sum_{j} \beta_j \le \beta.
```

The pooled quantile is therefore at most the sum of these locally budgeted amounts. This argument needs no independence.

## 11. Discussion

The regulator’s task determines which facts it must retain [5, 16]. Answering every cancellation-cost query exactly requires retaining the pattern of shared exposure. Settlement also needs transaction identities and authority.

Escrow transactions reserve capacity for concurrent work [13]. Sagas organize compensation for long-lived transactions [8]. Our model prices shared exposure when failure of any one of several predictions can invalidate the same occurrence. Theorem 4 specifies how much of that structure an exact quote service must retain.

Funding cannot grant missing rights or undo an irreversible disclosure. Maintaining valid conditional bounds when policies change remains an empirical problem.

**Conclusion.** The forecast proposes what to prepare. The contract determines what may be done. The causal graph determines which operations each failure cancels. The reserve sets the limit on how much provisional work the actor can afford.

## References

- [1] P. Artzner, F. Delbaen, J.-M. Eber and D. Heath. Coherent measures of risk. *Mathematical Finance* 9(3), 203–228, 1999. [doi:10.1111/1467-9965.00068](https://doi.org/10.1111/1467-9965.00068).
- [2] R. Balestriero and Y. LeCun. LeJEPA: Provable and scalable self-supervised learning without the heuristics. Preprint, 2025. [arXiv:2511.08544](https://arxiv.org/abs/2511.08544).
- [3] S. Boucheron, G. Lugosi and P. Massart. *Concentration Inequalities: A Nonasymptotic Theory of Independence*. Oxford University Press, 2013. [doi:10.1093/acprof:oso/9780199535255.001.0001](https://doi.org/10.1093/acprof:oso/9780199535255.001.0001).
- [4] D. Chakrabarty and Z. Huang. Recognizing coverage functions. *SIAM Journal on Discrete Mathematics* 29(3), 1585–1599, 2015. [doi:10.1137/140964072](https://doi.org/10.1137/140964072).
- [5] R. C. Conant and W. R. Ashby. Every good regulator of a system must be a model of that system. *International Journal of Systems Science* 1(2), 89–97, 1970. [doi:10.1080/00207727008920220](https://doi.org/10.1080/00207727008920220).
- [6] R. Das and P. Chaudhari. LeJEPA features are not isotropic, and should not be. Preprint, 2026. [arXiv:2611.31216](https://arxiv.org/abs/2611.31216).
- [7] U. Feige. A threshold of ln *n* for approximating set cover. *Journal of the ACM* 45(4), 634–652, 1998. [doi:10.1145/285055.285059](https://doi.org/10.1145/285055.285059).
- [8] H. Garcia-Molina and K. Salem. Sagas. In *Proceedings of the 1987 ACM SIGMOD International Conference on Management of Data*, 249–259, 1987. [doi:10.1145/38713.38742](https://doi.org/10.1145/38713.38742).
- [9] T. Hailperin. Best possible inequalities for the probability of a logical function of events. *American Mathematical Monthly* 72(4), 343–359, 1965. [doi:10.1080/00029890.1965.11970533](https://doi.org/10.1080/00029890.1965.11970533).
- [10] D. R. Jefferson. Virtual time. *ACM Transactions on Programming Languages and Systems* 7(3), 404–425, 1985. [doi:10.1145/3916.3988](https://doi.org/10.1145/3916.3988).
- [11] D. Klindt, Y. LeCun and R. Balestriero. When does LeJEPA learn a world model? Preprint, 2026. [arXiv:2605.26379](https://arxiv.org/abs/2605.26379).
- [12] L. Li, T. J. Walsh and M. L. Littman. Towards a unified theory of state abstraction for MDPs. In *Proceedings of the International Symposium on Artificial Intelligence and Mathematics (ISAIM)*, 2006. <https://ai.dmi.unibas.ch/research/reading_group/li-et-al-isaim2006.pdf>.
- [13] P. E. O’Neil. The escrow transactional method. *ACM Transactions on Database Systems* 11(4), 405–430, 1986. [doi:10.1145/7239.7265](https://doi.org/10.1145/7239.7265).
- [14] R. T. Rockafellar and S. Uryasev. Conditional value-at-risk for general loss distributions. *Journal of Banking & Finance* 26(7), 1443–1471, 2002. [doi:10.1016/S0378-4266(02)00271-6](https://doi.org/10.1016/S0378-4266%2802%2900271-6).
- [15] A. Vityaz. Actor Graphs: Triple-identity accountable mediation and coinductive disclosure. Preprint, Zenodo, v1, 2026. [doi:10.5281/zenodo.21995981](https://doi.org/10.5281/zenodo.21995981).
- [16] A. Vityaz. On the necessity of noise suppression for minimal Good Regulators: Factorization theorems and a closure conjecture. Preprint, Corezoid Research, v1, 2026. <https://github.com/corezoid/research/blob/main/papers/2026-noise-suppression-minimal-good-regulators/paper.md> (accessed 12 December 2026).
