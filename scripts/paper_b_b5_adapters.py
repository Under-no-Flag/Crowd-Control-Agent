"""Attach B5 observations and gate operations to the pinned native counterfactual kernels."""
from build_paper_b_blind_cohort import frozen_sdk
from run_paper_b_l3_order_bank import native_source


def replace(source, old, new):
    if source.count(old) != 1:
        raise ValueError("Unrecognized native adapter at " + old.splitlines()[0])
    return source.replace(old, new)


def between(source, first, stop, body):
    if source.count(first) != 1 or source.count(stop) != 1:
        raise ValueError("Unrecognized native block")
    return replace(source, source[source.index(first):source.index(stop)], body)


def hall_source():
    source = frozen_sdk()
    source = replace(source, '    capacity = [0, 0]', '''    sys.path.insert(0, str(out.parent.parent))
    from paper_b_b5_native_gates import Journal
    journal = Journal(out)
    b5 = json.loads((out.parent.parent / "b5_settings.json").read_text(encoding="utf8"))
    capacity = [0, 0]''')
    source = replace(source, '                        arrive_or_walk(side, visitors[index])', '''                        journal.event(t, visitors[index], "internal", side, side, side)
                        arrive_or_walk(side, visitors[index])''')
    source = replace(source, '                arrive_or_walk(side, person)', '''                journal.event(second, person, "external", side, side, side)
                arrive_or_walk(side, person)''')
    source = replace(source, '                for side, slots in enumerate(capacity):', '''                posted = list(capacity)
                supply = [columns*rows]*2
                lo, hi = b5["receiving_probe_offsets_s"]
                if cfg["seed"] == b5["receiving_probe_history"] and lo <= offset < hi:
                    supply = b5["receiving_probe_rates"]
                capacity = [min(x,y) for x,y in zip(posted,supply)]
                for side, slots in enumerate(capacity):
                    admitted_before = admitted[side]''')
    source = replace(source, '                        admitted[side] += 1', '''                        admitted[side] += 1
                        journal.event(t, person, "admit", side, side, side)
                    journal.capacity.writerow([t, side, side, posted[side], supply[side], admitted[side]-admitted_before, len(queues[side])])''')
    source = replace(source, '                    arrived.append(aid)', '''                    journal.event(second, person, "tail", side, side, side)
                    arrived.append(aid)''')
    source = replace(source, '                exited[side] += 1', '''                journal.event(second, person, "exit", side, side, side)
                exited[side] += 1''')
    return replace(source, '    del sim', '    journal.close()\n    del sim')


def bund_source():
    source = native_source()
    source = replace(source, '    deferred_requests = 0', '''    import sys
    sys.path.insert(0, str(exp/"source_snapshot"))
    from paper_b_b5_native_gates import BundEntrances
    observer = BundEntrances(mm, cfg, layout, channels, floors, ports, branch)
    rerouted = observer.rerouted
    deferred_requests = 0''')
    source = between(source, '                for gid in gate_ids.values():', '            warm = cfg.get(',
                     '                observer.apply_native_gates(sim, gated, gate_ids, build, control)\n')
    source = between(source, '                        preferred = ranked[0]', '                        person = agents[index]',
                     '                        trip = (side, ranked, final)\n')
    source = replace(source, '                        waiting_for_dwell[ready_at].append((person,route))', '''                        observer.event(t, person, "request", side, ranked[0], ranked[0])
                        waiting_for_dwell[ready_at].append((person,trip))''')
    source = between(source, '            for person,route in waiting_for_dwell.pop(t,[]):', '            step = sim.step()',
                     '''            for person,trip in waiting_for_dwell.pop(t,[]):
                observer.start(t, person, trip)
            observer.serve(t, control)
''')
    source = replace(source, '            for person in step.get_deleted_agents():', '''            observer.observe(sec)
            for person in step.get_deleted_agents():
                observer.transition(sec, person.get_id(), previous_floor.get(person.get_id()), None)''')
    source = replace(source, '                if floor != old:', '''                if old is not None and floor != old:
                    observer.transition(sec, aid, old, floor)
                if floor != old:''')
    source = replace(source, 'if ch == cfg["study_channel"] and control not in ("two_way", directions[side]+"_only"):',
                     'if observer.mode_limit(ch, side, control) == 0:')
    source = replace(source, '            if sec >= cutoff or (warm', '            observer.stocks(sec, per_floor)\n            if sec >= cutoff or (warm')
    source = replace(source, ' or forbidden or demand !=', ' or demand !=')
    return replace(source, '    del sim', '    observer.close()\n    del sim')
