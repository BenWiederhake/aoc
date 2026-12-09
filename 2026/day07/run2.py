#!/usr/bin/env python3

from abc import ABC, abstractmethod
import os
import re
from typing import NamedTuple, Optional


RE_INSN_AT = re.compile(r"^(\w+) is at ([-+]?[0-9]+),([-+]?[0-9]+)$")
RE_INSN_FROM = re.compile(r"^(\w+) is ([-+]?[0-9]+),([-+]?[0-9]+) from (\w+)$")
RE_INSN_BETWEEN = re.compile(r"^(\w+) is between (\w+) and (\w+)$")
DEBUG = False


def selftest() -> None:
    match = RE_INSN_AT.match("A is at 10606,13707")
    assert match and match.groups() == ("A", "10606", "13707"), match and match.groups()
    match = RE_INSN_FROM.match("B is +17,-161 from A")
    assert match and match.groups() == ("B", "+17", "-161", "A"), match and match.groups()
    match = RE_INSN_BETWEEN.match("SHOVEL is between F and C")
    assert match and match.groups() == ("SHOVEL", "F", "C"), match and match.groups()
    assert f"{Location(12, 34)}" == "12,34"


class Location(NamedTuple):
    x: int
    y: int

    def __add__(self, other) -> Location:
        assert isinstance(other, Location)
        return Location(self.x + other.x, self.y + other.y)

    def __neg__(self) -> Location:
        return Location(-self.x, -self.y)

    def __sub__(self, other) -> Location:
        assert isinstance(other, Location)
        return self + (-other)

    def halve(self) -> Location:
        assert self.x % 2 == 0
        assert self.y % 2 == 0
        return Location(self.x // 2, self.y // 2)

    def __str__(self) -> str:
        return f"{self.x},{self.y}"


class Reference(NamedTuple):
    name: str
    delta: Location

    def with_old_ref_replaced(self, to_replace_name: str, ref: Reference) -> Reference:
        if to_replace_name != self.name:
            return self
        return Reference(ref.name, ref.delta + self.delta)

    def but_moved(self, plus_delta: Location) -> Reference:
        return Reference(self.name, self.delta + plus_delta)


def parse_location(x_str: str, y_str: str) -> Location:
    return Location(int(x_str, 10), int(y_str, 10))


class Instruction(ABC):
    def __init__(self, name: str) -> None:
        self.name = name

    @abstractmethod
    def inject_knowledge(self, all_locations: dict[str, Location]) -> bool:
        """
        Injects new knowledge into "all_locations" if possible.
        Returns False if this instruction has been milked dry.
        """
        pass

    @abstractmethod
    def emit_dot_line(self, unique_id: int) -> str:
        pass

    @abstractmethod
    def replace_old_ref(self, to_replace_name: str, ref: Reference) -> None:
        pass


class InstructionFrom(Instruction):
    def __init__(self, name: str, delta: Location, other: str) -> None:
        super().__init__(name)
        self.other = Reference(other, delta)

    def inject_knowledge(self, all_locations: dict[str, Location]) -> bool:
        name_known = self.name in all_locations
        other_known = self.other.name in all_locations
        if name_known and not other_known:
            all_locations[self.other.name] = all_locations[self.name] - self.other.delta
            if DEBUG:
                print(f"      {self.other} = {all_locations[self.other.name]} [FROM {self.name}]")
        elif not name_known and other_known:
            all_locations[self.name] = all_locations[self.other.name] + self.other.delta
            if DEBUG:
                print(f"      {self.name} = {all_locations[self.name]} [FROM {self.name}]")
        elif not name_known and not other_known:
            return True
        if DEBUG:
            print(f"      [FROM {self.name}]")
        return False

    def __str__(self) -> str:
        return f"[FROM {self.name} {self.other}]"

    def emit_dot_line(self, unique_id: int) -> str:
        return f'n{self.name} -> n{self.other.name} [label="{unique_id} FROM"];'

    def replace_old_ref(self, to_replace_name: str, ref: Reference) -> None:
        self.other = self.other.with_old_ref_replaced(to_replace_name, ref)
        if self.name == to_replace_name:
            self.name = ref.name
            self.other = self.other.but_moved(-ref.delta)


class InstructionBetween(Instruction):
    def __init__(self, name: str, p1: str, p2: str) -> None:
        super().__init__(name)
        self.p1 = Reference(p1, Location(0, 0))
        self.p2 = Reference(p2, Location(0, 0))

    def inject_knowledge(self, all_locations: dict[str, Location]) -> bool:
        loc0 = all_locations.get(self.name)
        loc1 = all_locations.get(self.p1.name)
        if loc1:
            loc1 += self.p1.delta
        loc2 = all_locations.get(self.p2.name)
        if loc2:
            loc2 += self.p2.delta
        num_known = (loc0 is not None) + (loc1 is not None) + (loc2 is not None)
        if num_known == 3:
            if DEBUG:
                print(f"      [BETWEEN {self.name}, noop]")
            return False
        if num_known < 2:
            return True
        assert num_known == 2
        if DEBUG:
            print(f"      resolving BETWEEN for {self.name} ({self.p1} {self.p2}) with {loc0=} {loc1=} {loc2=}")
        if loc0 is None:
            assert loc1 is not None
            assert loc2 is not None
            # Should have loc1 <-> loc0 <-> loc2
            new_loc = (loc1 + loc2).halve()
            all_locations[self.name] = new_loc
            if DEBUG:
                print(f"      {self.name} = {new_loc} [BETWEEN {self.name}, done]")
        elif loc1 is None:
            assert loc0 is not None
            assert loc2 is not None
            # Should have loc1 <-> loc0 <-> loc2
            new_loc = loc0 + (loc0 - loc2)
            all_locations[self.p1.name] = new_loc - self.p1.delta
            if DEBUG:
                print(f"      {self.p1} = {new_loc} [BETWEEN {self.name}, done]")
        elif loc2 is None:
            assert loc0 is not None
            assert loc1 is not None
            # Should have loc1 <-> loc0 <-> loc2
            new_loc = loc0 + (loc0 - loc1)
            all_locations[self.p2.name] = new_loc - self.p2.delta
            if DEBUG:
                print(f"      {self.p2} = {new_loc} [BETWEEN {self.name}, done]")
        else:
            raise AssertionError
        if DEBUG:
            print(f"      [BETWEEN {self.name}, done]")
        return False

    def __str__(self) -> str:
        return f"[BETWEEN {self.name} {self.p1} {self.p2}]"

    def emit_dot_line(self, unique_id: int) -> str:
        return f'n_between_{unique_id} [shape="rect",label="B{unique_id}",style="dashed,filled",fillcolor="#ffd"]; n{self.p1.name} -> n_between_{unique_id}; n{self.p2.name} -> n_between_{unique_id} -> n{self.name};'

    def replace_old_ref(self, to_replace_name: str, ref: Reference) -> None:
        self.p1 = self.p1.with_old_ref_replaced(to_replace_name, ref)
        self.p2 = self.p2.with_old_ref_replaced(to_replace_name, ref)
        if self.name == to_replace_name:
            self.name = ref.name
            self.p1 = self.p1.but_moved(-ref.delta)
            self.p2 = self.p2.but_moved(-ref.delta)


class Resolver:
    def __init__(self) -> None:
        self.insns: list[Instruction] = []
        self.all_locations: dict[str, Location] = dict()
        self.pure_references: dict[str, Reference] = dict()

    def learn(self, name: str, location: Location) -> None:
        assert name not in self.all_locations
        self.all_locations[name] = location

    def add(self, insn: Instruction) -> None:
        self.insns.append(insn)

    def _apply_replacement(self, name: str, ref: Reference, except_index: Optional[int] = None) -> None:
        """
        Replaces all mentions of the old place "name", and remembers it for the future.
        """
        assert name != ref.name
        # print(f"      Replacing {name} -> {ref}")
        if name in self.pure_references:
            assert except_index is not None
            oldref = self.pure_references[name]
            if ref != oldref:
                print(f"      Hoping that {name} == {ref} == {oldref}")
        for i, insn_to_change in enumerate(self.insns):
            if i != except_index:
                insn_to_change.replace_old_ref(name, ref)
        # Remember for the future:
        self.pure_references[name] = ref

    def resolve_all_FROM(self) -> None:
        checked_up_until = 0
        while checked_up_until < len(self.insns):
            insn = self.insns[checked_up_until]
            if isinstance(insn, InstructionBetween):
                checked_up_until += 1
                continue
            assert isinstance(insn, InstructionFrom)
            assert insn.name != insn.other.name
            # Remove unstably and advance:
            self.insns[checked_up_until] = self.insns[-1]
            self.insns.pop()
            # Update all old references:
            self._apply_replacement(insn.name, insn.other)

    def deduce_additional_rules(self) -> bool:
        # Must only be called when everything has already been converted to "InstructionBetween"!
        droppable_insns = set()
        for i, insn_a in enumerate(self.insns):
            assert isinstance(insn_a, InstructionBetween)
            for j, insn_b in enumerate(self.insns[i + 1:]):
                assert isinstance(insn_b, InstructionBetween)
                in_a = {insn_a.p1.name, insn_a.p2.name}
                in_b = {insn_b.p1.name, insn_b.p2.name}
                match_in = in_a.intersection(in_b)
                match_out = insn_a.name == insn_b.name
                if len(match_in) == 0:
                    continue
                if len(match_in) == 2 and match_out:
                    disagreement = insn_a.p1.delta + insn_a.p2.delta - insn_b.p1.delta - insn_b.p2.delta
                    print(f"    Found identical?!")
                    print(f"      {insn_a=}")
                    print(f"      {insn_b=}")
                    print(f"      {disagreement=}")
                    assert disagreement.x == 0 and disagreement.y == 0
                    assert False
                if len(match_in) == 2:
                    # If A is between P1 and P2, and B is between P1 and P2, then A == B!
                    # A is between P1+delta1 and P2+delta2, and B is between P1+delta3 and P2+delta4.
                    #    A = (P1 + delta1 + P2 + delta2) / 2
                    #      = (P1 + P2) / 2 + (delta1 + delta2) / 2
                    #    B = (P1 + delta3 + P2 + delta4) / 2
                    #      = (P1 + P2) / 2 + (delta3 + delta4) / 2
                    #      = (P1 + P2) / 2 + (delta1 + delta2) / 2 - (delta1 + delta2) / 2 + (delta3 + delta4) / 2
                    #      = A + (delta3 + delta4 - delta1 - delta2) / 2
                    # Therefore:
                    offset = (insn_a.p1.delta + insn_a.p2.delta - insn_b.p1.delta - insn_b.p2.delta).halve()
                    if DEBUG:
                        print(f"    MERGE SAME IN:")
                        print(f"      insn_a={insn_a}")
                        print(f"      insn_b={insn_b}")
                    self._apply_replacement(insn_b.name, Reference(insn_a.name, offset), i + 1 + j)
                    if DEBUG:
                        print(f"      -> {insn_a} {insn_b.name}->{insn_a.name}+{offset}")
                    droppable_insns.add(j)
                elif match_out:
                    continue  # FIXME
                    # A is between X and Y, and A is between Y and Z.
                    # Therefore, X == Z!
                    assert len(match_in) == 1
                    outlier_a = in_a.difference(match_in)
                    outlier_b = in_b.difference(match_in)
                    assert len(outlier_a) == 1
                    assert len(outlier_b) == 1
                    o_a = list(outlier_a)[0]
                    o_b = list(outlier_b)[0]
                    self.insns.append(InstructionFrom(o_a, "0", "0", o_b))
        droppable_insns_list = list(droppable_insns)
        droppable_insns_list.sort()
        while droppable_insns_list:
            to_remove_index = droppable_insns_list.pop()
            # We don't care about the ordering of instructions after the one that
            # we're currently dropping, because this is the highest index of the
            # "droppable" list. Therefore, we can remove it unstably:
            self.insns[to_remove_index] = self.insns[-1]
            self.insns.pop()
        return bool(droppable_insns)

    def resolve_maximally(self) -> None:
        while True:
            if DEBUG:
                print(f"  loop start")
            new_insns: list[Instruction] = []
            for insn in self.insns:
                keep = insn.inject_knowledge(self.all_locations)
                if keep:
                    if DEBUG:
                        print(f"    (keep insn for {insn.name})")
                    new_insns.append(insn)
                else:
                    if DEBUG:
                        print(f"    (discard insn for {insn.name})")
            if DEBUG:
                print(f"  loop end")
            if len(new_insns) == len(self.insns):
                break
            if DEBUG:
                print(f"  resolved {len(self.insns) - len(new_insns)} ({len(new_insns)} remaining)")
            self.insns = new_insns
        if DEBUG:
            print(f"  Resolved: {self.all_locations.keys()}")
            print(f"  Unresolved: {len(self.insns)}")
            for insn in self.insns:
                print(f"  - {insn}")

    def look_up(self, name: str) -> Optional[Location]:
        if name in self.all_locations:
            return self.all_locations[name]
        if name in self.pure_references:
            ref = self.pure_references[name]
            loc = self.look_up(ref.name)
            if loc is not None:
                return loc + ref.delta
        return None


def parse_insns(lines: list[str]) -> Resolver:
    mapping = Resolver()

    for line in lines:
        match = RE_INSN_AT.match(line)
        if match:
            mapping.learn(match.group(1), parse_location(match.group(2), match.group(3)))
            continue
        match = RE_INSN_FROM.match(line)
        if match:
            mapping.add(InstructionFrom(match.group(1), parse_location(match.group(2), match.group(3)), match.group(4)))
            continue
        match = RE_INSN_BETWEEN.match(line)
        if match:
            mapping.add(InstructionBetween(match.group(1), match.group(2), match.group(3)))
            continue

    return mapping


def run_specific(lines: list[str], filename: str) -> None:
    resolver = parse_insns(lines)
    print(f"  {len(resolver.insns)=} {len(resolver.all_locations)=} before deduction")
    resolver.resolve_all_FROM()
    print(f"  {len(resolver.insns)=} {len(resolver.pure_references)=} after FROM deduction")
    #while True:
    for _ in range(0):
        did_something = resolver.deduce_additional_rules()
        print(f"  {len(resolver.insns)=} {len(resolver.pure_references)=} after BETWEEN deduction")
        if not did_something:
            break
    with open(filename + "_visualize.dot", "w") as fp:
        fp.write("digraph G{\n")
        for unique_id, insn in enumerate(resolver.insns):
            fp.write(insn.emit_dot_line(unique_id) + "\n")
        resolver.resolve_maximally()
        for resolved_name in resolver.all_locations.keys():
            fp.write(f'n{resolved_name}[style="filled",fillcolor="#cfc"];\n')
        for name, ref in resolver.pure_references.items():
            fp.write(f'n{ref.name} -> n{name} [style="dotted"]; n{name} [style="dotted"];\n')
        fp.write(f'nSHOVEL[style="filled",fillcolor="#f22"];\n')
        fp.write(f'nX[style="filled",fillcolor="#f22"];\n')
        fp.write("}\n")
    print(f"  {len(resolver.all_locations)=}")
    print(f"  SHOVEL = {resolver.look_up("SHOVEL")}")
    print(f"X = {resolver.look_up("X")}")


def run(filename: str) -> None:
    if not os.path.exists(filename):
        print(f"Skipping {filename}")
        return
    print(f"Running on {filename}:")
    with open(filename, "r") as fp:
        lines = fp.read().split("\n")
    while lines and lines[-1] == "":
        lines.pop()
    run_specific(lines, filename)


if __name__ == "__main__":
    selftest()
    run("sample.txt")
    run("input")
