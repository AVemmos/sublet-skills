#!/usr/bin/env python3
# check_sellers.py - checks a final-project component list against the
# other-sellers rule of the AgentVerse Winterhack (SUBLET marketplace).
#
# Usage: python3 check_sellers.py components.json
#
# Standard library only. Reads one local file and prints a report.
# It makes no network calls and writes nothing.
# Exit codes: 0 rule met, 1 rule not met, 2 the input could not be used.
# Author: AVemmos

import json
import sys


def clean(value):
    if value is None:
        return ''
    return ' '.join(str(value).split())


def same(first, second):
    return clean(first).casefold() == clean(second).casefold()


def stop(message):
    print('Cannot check: ' + message)
    sys.exit(2)


def box(ok):
    return '[x]' if ok else '[ ]'


def main():
    if len(sys.argv) != 2:
        stop('usage is python3 check_sellers.py components.json')
    try:
        with open(sys.argv[1], encoding='utf-8') as handle:
            data = json.load(handle)
    except OSError as err:
        stop(f'could not read the file ({err})')
    except ValueError as err:
        stop(f'the file is not valid JSON ({err})')
    if not isinstance(data, dict):
        stop('the top level must be a JSON object')

    builder = clean(data.get('builder'))
    if not builder:
        stop('builder is missing; set it to your own seller label as shown on the marketplace')
    required = data.get('required_other_sellers', 2)
    if isinstance(required, bool) or not isinstance(required, int) or required < 1:
        stop('required_other_sellers must be a whole number, 1 or more')
    components = data.get('components')
    if not isinstance(components, list) or not components:
        stop('components must be a non-empty list')

    own = []
    unused = []
    unverified = []
    problems = []
    others = {}
    for index, item in enumerate(components, 1):
        if not isinstance(item, dict):
            problems.append(f'component {index} is not a JSON object')
            continue
        name = clean(item.get('name')) or f'component {index}'
        seller = clean(item.get('seller'))
        if not seller:
            problems.append(f'{name} has no seller, so it was not counted')
            continue
        if item.get('used_in_flow') is not True:
            unused.append(name)
            continue
        if same(seller, builder):
            own.append(name)
            continue
        others.setdefault(seller.casefold(), [seller, []])[1].append(name)
        if item.get('verified') is not True:
            unverified.append(name)

    count = len(others)
    met = count >= required and bool(own)
    project = clean(data.get('project'))
    own_text = ', '.join(own) if own else 'nothing listed'

    print('Final-project seller check')
    if project:
        print(f'Project: {project}')
    print(f'Builder: {builder}')
    print()
    print(f'{box(bool(own))} Your own work is in the flow: {own_text}')
    print(f'{box(count >= required)} Distinct other sellers in the flow: {count} (need {required})')
    for label, names in sorted(others.values(), key=lambda entry: entry[0].casefold()):
        joined = ', '.join(names)
        note = '  <- several listings, one seller, counts once' if len(names) > 1 else ''
        print(f'      {label}: {joined}{note}')
    print(f'{box(not unverified)} Every counted listing has been tested inside this project')
    for name in unverified:
        print(f'      not yet tested: {name}')

    if unused:
        print()
        print('Listed but not in the flow, so not counted:')
        for name in unused:
            print(f'      {name}')
    if problems:
        print()
        print('Entries that could not be used:')
        for problem in problems:
            print(f'      {problem}')

    print()
    if met:
        print(f'RESULT: rule met. Your own work plus {count} other seller(s).')
        if unverified:
            print('Untested listings are a warning, not a failure. Test them before you submit.')
    else:
        print('RESULT: rule NOT met.')
        if count < required:
            print(f'  Add a component from {required - count} more seller(s) and put it in the flow.')
        if not own:
            print('  List your own work as a component, using your own seller label.')
    sys.exit(0 if met else 1)


if __name__ == '__main__':
    main()
