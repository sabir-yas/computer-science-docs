**Slide 1: Title (about 30 seconds)**

“Good morning, everyone. I’m Yaseer and today our team is presenting our solution to Homework 4.”



“The theme of this homework is work distribution in shared-memory MIMD programs. When several processes run in parallel, how do we decide which process does which work, and what does that cost us in performance and synchronization?”



“We’ll look at that through three problems: how to preschedule a loop, how to choose the right loop to parallelize, and how to handle contention over shared data.”



**Slide 2: Agenda (about 30 seconds)**

“Here’s who is covering what. I’ll introduce Problem 1, and then Linette walks through the code and an example. Enrrique and Kiet take Problem 2. Gilberto, Desten and Taruni take Problem 3. I’ll finish with a short recap.”



“We want this to be interactive, so we’ll ask a few questions along the way. Please jump in.”



**Slide 3: Problem 1 question (about 1 minute 15 seconds)**

“Let’s start with Problem 1. This is the question exactly as it’s written in the homework. I’ll say ‘workers’ to mean processes.”



(Point to the blue terms as you say them.)



“In lecture SMIMD-7 we saw the cyclic mapping for a prescheduled loop. Cyclic is basically round-robin: indices are dealt out one at a time to each worker in turn, like dealing cards. The homework asks for the block mapping instead, where each worker gets a consecutive chunk.”



“We’re given a forall loop, a parallel loop whose iterations are independent. It runs from a lower bound lwr to an upper bound upr, in steps of stp. Those three describe the whole loop, and every worker sees the same values.”



“For each worker we have to compute two values: lb and ub. These are different from lwr and upr. lwr and upr are the bounds of the entire loop. lb and ub are the bounds of one worker’s share, so they sit inside that range and are different for each worker. For example, if the loop runs from 1 to 10, one worker might get lb = 7 and ub = 8.”



“To compute them, each worker has two pieces of information. np is the total number of workers. It’s a shared variable, so there’s one copy and everyone sees the same value. me is a worker’s own ID number, from 0 to np minus 1. It’s a private variable, so every worker has its own copy with a different value. All the workers run the same program with different private data. That’s SPMD, single program, multiple data, from SMIMD-6. Private data like me is what lets the same code do different work in each worker.”



“The question adds one constraint: balance the load, so no worker handles more than one extra index compared with any other. So our job is to compute lb and ub for block prescheduling. The next slide shows how.”



**Slide 4: The approach (about 2 minutes 15 seconds)**

“This slide is about block mapping. The claim is in the title: block mapping gives each process one contiguous, balanced chunk.”



(Point to the left code box.)



“First, a comparison with what we already know. Take 10 indices and 4 processes, so np is 4 and me is 0, 1, 2 or 3. On the left is cyclic, the round-robin from lecture. Each process starts at lwr plus me times stp, and then jumps ahead by np times stp. So process 0 starts at 1, process 1 starts at 2, process 2 at 3, process 3 at 4, and each jumps ahead by 4. Process 0 gets 1, 5, 9. Process 1 gets 2, 6, 10. The start and the jump come straight from me and np, so there’s no setup.”



(Point to the right code box.)



“On the right is block, which is what this problem asks for. Same 10 indices, same 4 processes, but now each process gets a consecutive chunk. Process 0 gets 1, 2, 3. Process 1 gets 4, 5, 6, and so on. The loop is an ordinary loop from lb to ub, but each process first has to work out its own lb and ub from me and np. That calculation is the whole problem.”



“The tradeoff: block usually helps locality, since each process works on neighbouring data. Cyclic can balance better if iteration costs vary.”



(Point to the bullets.)



“So how do we compute the bounds? First, count the indices. n is upper minus lower, divided by the step, plus one so both ends are included. For indices 1 to 10 with a step of 1, n is 10.”



“Next, divide n by the number of processes. q is the integer quotient, the base share every process gets, and r is the remainder, the number of indices left over. With 10 indices and 4 processes, q is 2 and r is 2.”



“Every process gets at least q. The r leftover indices have to go somewhere, and the only way to keep the difference between any two processes at one is to give each leftover to a different process. By convention we give them to the first r processes. So the first r processes get q plus one indices, and the rest get q. In our example, processes 0 and 1 get three each, and processes 2 and 3 get two each.”



(Open the animation and click through to the filled chunks.)



“Here’s that example in the animation. Ten indices, four processes. Processes 0 and 1 pick up the extra index, and each chunk is consecutive.”



(Ask the class.)



“Quick check: if we had 11 indices instead of 10, still with four processes, how many would each process get?”



(Wait a few seconds, then answer if needed.) “Three, three, three, and two. Here r is 3, so the first three processes get the extra.”



(Handoff.)



“So now we know how many indices each process gets. Linette will show how each process turns that into its exact lb and ub.”



**Slide 18: Wrap-up (about 1 minute 30 seconds)**

“Let’s bring the three problems together.”



“Problem 1 was about distributing work. Block prescheduling assigns consecutive chunks, balanced to within one index, and every process computes its bounds directly, with no coordination at run time.”



“Problem 2 was about identifying what can actually run in parallel. With nested loops, you can’t assume both are parallel. In our loop, each a\[j] forms a dependence chain over i, so parallelizing i doesn’t work. The j iterations are independent, so j is the one to parallelize, with no synchronization.”



“Problem 3 was about shared data. Even when the work is parallelizable, many processes updating the same histogram bin creates contention. We reduced how often processes have to wait, using private histograms and per-bin locks.”



“So the main takeaway is that parallel programming isn’t just about dividing work among processes. It’s about dividing the right work, balancing it, and keeping synchronization to a minimum.”



(Ask the class.)



“One last question. We talked about block prescheduling, where every assignment is fixed before the loop runs. Can anyone think of a case where self-scheduling would do better?”



(Wait a few seconds, then answer.) “When iteration costs are uneven or unpredictable. With a fixed split, one process can end up with all the heavy iterations while the others sit idle. Self-scheduling hands out the next index as processes finish, so everyone stays busy. The cost is synchronization on every grab, which is why static scheduling wins when every iteration costs about the same.”



(Close.)



“That highlights the tradeoff between load balance and synchronization overhead. No scheduling strategy is best everywhere. It depends on the workload, its dependencies, and how the processes share memory. Thank you, everyone. We’re happy to take questions.”

