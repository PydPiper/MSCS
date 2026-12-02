# Masters in CS - GTech

```{slide-title}
## An introduction and brief overview of the OMSCS program.

Presented by **Viktor Kis**

```

## Presentation Index

```{slide-header}
:name: index

TABLE OF CONTENTS
```

```{slide-index}
1. **Program Origins**

   How a three-way partnership ended up dominating the OMSCS scene.

2. **AI Fundamentals**

   An overview of the basics.

3. **AI Class**

   Search.
   
4. **AI Class**

   Optimization.
   
5. **OMSCS Pro/Con**

   Retrospective.
   
```

## Preface - What led up to OMSCS

```{slide-grid}
:grid: 1x2

- Undergrad in Mechanical Engineering (2011)
- CAS Effectivity lookup (VBA)
- Early mockup of DE digital thread
- Laminate family checker (VBA)
- **UW Python Cert 2017 (started in 2010)**
- FEADMSNF (FEADMS neutral file writer - Jim Walsh philosophy)
- npy - Nastran Pre/Post (2018)
- pylightxl OSS (PyCon US and PythonBytes.FM featured)
- pySDIO - IAS/FEADMS file format
- NMA modular analysis templates (explicit bite size checks parallel run on HPC)
- PISE Member

---

- **OMSCS started in 2021**
- PVM rewrite from VBA to python (Erik Philips)
- flexifast batch post processor (737 pickle fork)
- AIME 2.0 Simulation Processes Data Management (SPDM)
- FEATEC CATIA VBA tools (flexifast input writer, model compare, batch stp export)
- X66/PBL/FEATEC Loaded - Generic FEM post processor (GPFORCE, VMTs, Section Prop)
- Parametric Single Pin Join Abaqus builder (generic, enabled FLE copy)
- Deployed Edges
- FEATHERS 2.0 advisor/reviewer

```

## The Motivation Behind OMSCS

```{slide-main}
- Benefits of Mech/Aero MS at Boeing vs value of CS
- Cross-pollination of concepts/theories
- The challenge
```

## The Rise of OMS Programs

```{slide-header}
:name: index-1

PROGRAM ORIGINS
```

```{slide-main}
Started in 2014 as a joint effort between Georgia Tech, Udacity (Accenture), and AT&T to host the first university-accredited MSCS program at a fraction of the cost of a traditional residential program.

## Since then

- Program launched with \$2M grant which began with 5 classes piloting ~300 students, offering students a means to achieve a Master's in CS for a total of \$7,000!
- 2017 University Professional and Continuing Education Association (UPCEA) outstanding program award
- 2017 OMSCS became self-sustaining (program covered all operation cost internally)
- 2018 OMSCS added AI specialization (to existing: ML, Comp Sys, Robotics, Human-Computer Interaction)
- 2020 OMSCS net income reached ~\$13M
- Over the years President Barack Obama praised OMSCS calling it a "game changer". Harvard Uni research posted evidence showing OMSCS single-handedly raised the number of MSCS graduates in the U.S. by 7%!
- 2022 alone had 2k graduates
- 2024 10th anniversary (same year I graduated!) with over 10,000 graduates in total


![alt text](imgs/image.png)
```

## AI vs ML vs DL vs RL

```{slide-header}
:name: index-2

AI Fundamentals
```

```{slide-main}

![alt text](imgs/image-1.png)

AI - A means to arrive at a “solution” without explicit instructions

ML - (AI definition plus) building artifacts that learn from experience

DL - (AI+ML definition plus) multi-layer which learns feature extraction (throw a lot data at it)

RL - (AI+ML plus) goal-oriented learning (exploration vs exploitation)

```

## Search

```{slide-header}
:name: index-3

CS6515 AI - Search
```

```{slide-grid}
:grid: 1x2

Before talking about AI algorithms we should level set how they are evaluated:

- completeness (does it find a solution)
- optimality (finds the best solution)
- time/space complexity (branch/depth factor, max path)

There are 2 fundamental considerations for search problems:

- Tree Search: memory efficient but can run into inf loop (used on Direct Acyclic Graphs (DAG))
- Graph Search: keeps track of redundant states (avoids loops, can be very mem hungry)

---

Fun Fact: Public GPS signal released in 1983, GPS digital maps released in 1989 NAV 1000 and Mazda Enos Cosmo with the 1st built-in GPS (14% of car's price).

![alt text](imgs/image-6.png)

```

## Search

```{slide-header}

CS6515 AI - Search
```

```{slide-grid}
:grid: 1x2

![alt text](imgs/image-5.png)

![alt text](imgs/image-4.png)

---

![alt text](imgs/image-2.png)

![alt text](imgs/image-3.png)
```

## Search

```{slide-header}

CS6515 AI - Search
```

```{slide-main}

# Types of Search Algorithms

**Informed/Uninformed**: heuristic vs no heuristic (a form of measurement to the goal (ie. distance)) 

| Algorithm | Complete | Optimal | Info |
| --- | --- | --- | --- |
| Breath First Search | yes | yes{sup}`1` | no |
| Uniform Cost Search / Dijkstra | yes | yes{sup}`2` | no-ish |
| Depth First Search | no | no | no |
| Greedy Best First | no | no | yes |
| A* | yes | yes | yes |

1. only if steps all cost the same 2. only if step costs are positive

```

## Optimization

```{slide-header}
:name: index-4

CS6515 AI - Optimization
```

```{slide-main}

Similar to Search but the path to the goal does not matter. We care about finding the best state according to some objective function.

There are 3 major categories for optimizations:

1. Discrete State Search: finite steps (ex: how many bars do i need to hit these positions)

   - Hill-Climb: explore neighbors for better value 
   - Simulated Annealing: similar to Hill but can escape local maxima by accepting progressively less descents (temperature)
   - Local Beam: keeps track of k-states and selects best overall
   - Genetic: spawn many children and mutate for best result

2. Continuous State Space: continuous real-value variables (ex: tune my kinematics to maximize mech adv)

   - Gradient Ascent/Decent: as the name implies it computes the gradient of a function (1st order partial derivative)
   - Newton-Raphson: dynamically adjusting step sizes via Hessian (2nd order partial derivative)

3. Constrained and Adversarial

   - Constraint Satisfaction: example multi-color problem
   - Minimax: any multi-agent game (ex: chess)

```

## Hill Climb

```{slide-header}
CS6515 AI - Optimization
```

```{slide-main}

Issues:
- gets stuck in local maxima
- ridge / plateaus


Fixes:
- Stochastic Climb: useful to preventing greedy local maxima
- First Choice Climb: useful for when there are a lot of neighbors
- Random Restart Climb: expensive but fixes all 3 issues


![alt text](imgs/image-7.png)


```

## Simulated Annealing

```{slide-header}
CS6515 AI - Optimization
```

```{slide-main}

Inspired by metallurgy—where heating metal lets its atoms move freely and slowly cooling it lets them settle into a strong, low-energy crystalline state. For minimization:

- Always accept a move that reduces energy:  
$\Delta E < 0$.
- For a move that increases energy ($\Delta E > 0$), accept it with probability $P = e^{-\Delta E/T}$.

![alt text](imgs/image-10.png)

```

## Local Beam

```{slide-header}
CS6515 AI - Optimization
```

```{slide-main}

Very similar to Hill Climb with First Choice Climb but for all steps that gets progressively less and less.

![alt text](imgs/image-8.png)

```

## Genetic

```{slide-header}
CS6515 AI - Optimization
```

```{slide-main}

Genetic Algorithms work by spawning a bunch of random children, then performing a cross-over followed by some genetic mutation to yield new children to evolve from. There is a fitness function which measures how likely the child should survive until a solution is reached.

Pick a block on Parent A, cyclicly fill in the rest from Parent B yield cross over, then mutate.

![alt text](imgs/image-9.png)

```

## Gradient Descent

```{slide-header}
CS6515 AI - Optimization
```

````{slide-grid}
:grid: 1x2

Gradient Descent boils down to a simple linear approximation of the real function we are trying to represent: 

$x' = x - \eta \nabla f(x)$ 

where the input $x$ is updated by the gradient (1st order partial derivative of the function f with respect to x) multiplied by some learning rate $\eta$.

```python
import math

def gradient_descent_on_sin(start, learning_rate=0.1, steps=100):
    """Minimize sin(x) using gradient descent; return each (x, sin(x))."""
    x = start
    history = []

    for _ in range(steps):
        history.append((x, math.sin(x)))
        gradient = math.cos(x)  # Derivative of sin(x)
        x -= learning_rate * gradient

    history.append((x, math.sin(x)))
    return history


history = gradient_descent_on_sin(start=0.0, learning_rate=0.1)

for step, (x, value) in enumerate(history[::20]):
    print(f"step {step * 20:3}: x={x:.4f}, sin(x)={value:.6f}")
```

```
step   0: x=0.0000, sin(x)=0.000000
step  20: x=-1.3197, sin(x)=-0.968637
step  40: x=-1.5401, sin(x)=-0.999528
step  60: x=-1.5671, sin(x)=-0.999993
step  80: x=-1.5703, sin(x)=-1.000000
step 100: x=-1.5707, sin(x)=-1.000000
```

---

![alt text](imgs/image-12.png)
````

## Newton-Raphson

```{slide-header}
CS6515 AI - Optimization
```

```{slide-main}

Classic Newton Raphson is a root finding method at a given point:

$x_{n+1}=x_n-\frac{f(x_n)}{f'(x_n)}$

We don't really care about finding a random root, we want to find the global min root (optimization):

$x_{n+1}=x_n-\frac{f'(x_n)}{f''(x_n)}$

What's interesting is that this is the same concept used in nonlinear FEA, where we are minimizing total potential energy (finding the root where the residual energy is zero)


![alt text](imgs/image-11.png)

```

## Constraint Satisfaction

```{slide-header}
CS6515 AI - Optimization
```

```{slide-grid}
:grid: 1x1


![alt text](imgs/image-15.png)

```

## Minimax

```{slide-header}
CS6515 AI - Optimization
```

```{slide-grid}
:grid: 1x1


![alt text](imgs/image-14.png)

```

## OMSCS Pro/Con

```{slide-header}
:name: index-5

OMSCS Pro/Con
```

```{slide-grid}
:grid: 1x2

- Value / Cost = inf
- Highly specialized (all classes were focused)
- Great cross-pollination
- Foundational understanding of AI
- virtual: ability to take while working, flexible on watching lectures

---

- 3 years of no life
- taking tests after 10 years out of school was tough
- relearning how to study / memorize
- virtual: there were meet-ups and zoom but just not the same as in-class experience

```
