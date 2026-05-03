import random
import copy
import matplotlib.pyplot as plt

from data import generate_dataset
from utils import day_slot_to_timeslot, pretty_assignment
from fitness import fitness_func
from results_formatter import write_readable_schedule
from validator import validate_schedule
from operators.selection import tournament_selection
from operators.crossover import one_point_crossover
from operators.mutation import mutate as op_mutate


class GAScheduler:
    def __init__(self, data, pop_size=200, generations=200, seed=1):
        random.seed(seed)
        self.data = data
        self.pop_size = pop_size
        self.generations = generations
        self.tournament_k = 2
        self.mutation_rate = 0.15
        self.log_interval = 10
        self.num_sections = len(data['sections'])
        self.num_timeslots = data['meta']['num_timeslots']
        self.timeslots_per_day = data['meta']['timeslots_per_day']
        self.rooms = data['rooms']
        self.professors = data['professors']
        self.sections = data['sections']

    def random_gene(self, section):
        prof = random.choice(self.professors).id
        days = list(range(0, self.data['meta']['num_days']))
        d1 = random.choice(days)
        d2 = random.choice(days)

        slot1 = random.randrange(self.timeslots_per_day)
        slot2 = random.randrange(self.timeslots_per_day)

        # choose rooms
        room1 = random.choice(self.rooms).id
        room2 = random.choice(self.rooms).id

        return {'prof': prof, 'sessions': [(d1, slot1, room1), (d2, slot2, room2)]}

    def init_population(self):
        pop = []
        for _ in range(self.pop_size):
            individual = [self.random_gene(self.sections[i]) for i in range(self.num_sections)]
            pop.append(individual)
        return pop

    def fitness(self, individual) -> float:
        # Use centralized fitness function (higher is better, in (0,1])
        return fitness_func(individual, self.data)

    def tournament_selection(self, population, fitnesses, k=3):
        return tournament_selection(population, fitnesses, k)

    def crossover(self, parent1, parent2):
        return one_point_crossover(parent1, parent2)

    def mutate(self, individual, mute_prob=None):
        if mute_prob is None:
            mute_prob = self.mutation_rate
        # delegate to operator implementation
        return op_mutate(individual, self.sections, self.rooms, self.timeslots_per_day, mute_prob)

    def repair_prof_limits(self, individual):
        # ensure no professor has more than 3 sections; reassign extras to least-loaded professors
        prof_count = {}
        for i, g in enumerate(individual):
            p = g['prof']
            prof_count.setdefault(p, []).append(i)

        # build a load map
        load = {pr.id: len(prof_count.get(pr.id, [])) for pr in self.professors}
        for p, lst in list(prof_count.items()):
            while len(lst) > 3:
                idx = lst.pop()  # reassign this section
                # find professor with minimal load
                candidates = sorted(load.items(), key=lambda x: x[1])
                for cand_id, cnt in candidates:
                    if cand_id != p and cnt < 3:
                        newp = cand_id
                        break
                else:
                    newp = candidates[0][0]
                individual[idx]['prof'] = newp
                # update counts
                load[newp] += 1
                load[p] -= 1
                prof_count.setdefault(newp, []).append(idx)

    def run(self):
        pop = self.init_population()
        best_hist = []
        best_sol = None
        best_fit = -1e9

        for gen in range(self.generations):
            fitnesses = [self.fitness(ind) for ind in pop]
            # record best
            gen_best = max(fitnesses)
            best_idx = fitnesses.index(gen_best)
            gen_avg = sum(fitnesses) / len(fitnesses)
            # diversity: count unique individuals by serializing genes
            def serialize(ind):
                return tuple(tuple((g['prof'],) + tuple(s) for s in g['sessions']) for g in ind)
            unique_count = len({serialize(ind) for ind in pop})
            if gen_best > best_fit:
                best_fit = gen_best
                best_sol = copy.deepcopy(pop[best_idx])

            best_hist.append(gen_best)
            if 'avg_hist' not in locals():
                avg_hist = []
            avg_hist.append(gen_avg)

            # selection
            selected = self.tournament_selection(pop, fitnesses, k=self.tournament_k)

            # create next gen
            next_pop = []
            for i in range(0, len(selected), 2):
                p1 = selected[i]
                p2 = selected[i + 1] if i + 1 < len(selected) else selected[0]
                c1, c2 = self.crossover(p1, p2)
                c1 = self.mutate(c1)
                c2 = self.mutate(c2)
                self.repair_prof_limits(c1)
                self.repair_prof_limits(c2)
                next_pop.extend([c1, c2])

            pop = next_pop[: self.pop_size]

            if gen % self.log_interval == 0:
                print(f"Gen {gen}: best {gen_best:.4f} avg {gen_avg:.4f} unique {unique_count}")

        return best_sol, best_fit, best_hist, avg_hist


def solution_to_assignment(sol, data):
    assign = {}
    for idx, gene in enumerate(sol):
        sid = data['sections'][idx].id
        assign[sid] = {'prof': gene['prof'], 'sessions': gene['sessions']}
    return assign


def plot_fitness(best_hist, avg_hist=None, out='results/fitness.png', log_interval=10):
    plt.figure()
    # sample points at log interval so plot aligns with printed logs
    n = len(best_hist)
    xs = list(range(0, n, log_interval))
    if (n - 1) not in xs:
        xs.append(n - 1)
    y_best = [best_hist[i] for i in xs]
    plt.plot(xs, y_best, marker='o', label='best')
    if avg_hist is not None:
        y_avg = [avg_hist[i] for i in xs]
        plt.plot(xs, y_avg, marker='x', label='avg')
    plt.xlabel('Generation')
    plt.ylabel('Fitness (higher is better)')
    plt.title('GA Fitness over Generations (sampled at log interval)')
    plt.grid(True)
    plt.legend()
    plt.savefig(out)
    print(f"Saved fitness plot to {out}")


def main():
    data = generate_dataset(seed=42)
    ga = GAScheduler(data, pop_size=200, generations=300, seed=42)
    best_sol, best_fit, hist, avg_hist = ga.run()
    assign = solution_to_assignment(best_sol, data)
    print(f"Best fitness: {best_fit}")
    print(pretty_assignment(assign))
    plot_fitness(hist, avg_hist, out='results/fitness.png', log_interval=ga.log_interval)
    # write readable schedule (single human-readable output)
    try:
        out_readable = 'results/final_schedule_readable.txt'
        write_readable_schedule(assign, data, out=out_readable)
    except Exception as e:
        print('Could not write readable schedule:', e)

    # validate and append a concise validation summary to the readable schedule
    try:
        report = validate_schedule(assign, data)
        summary_lines = []
        summary_lines.append('\n')
        summary_lines.append('Validation Summary')
        summary_lines.append('Valid: ' + str(report.get('valid', False)))
        # include brief counts of violation categories
        for k, v in report.get('violations', {}).items():
            summary_lines.append(f'- {k}: {len(v)}')
        with open(out_readable, 'a', encoding='utf-8') as f:
            f.write('\n'.join(summary_lines))
        print('Appended validation summary to', out_readable)
    except Exception as e:
        print('Validation failed (not appended):', e)


if __name__ == '__main__':
    main()
