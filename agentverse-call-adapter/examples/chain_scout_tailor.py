#!/usr/bin/env python3
# Chain two agent calls from a plain script: Scout finds jobs, Tailor rewrites a
# resume for the first job link in Scout's reply.
# Author: AVemmos.
#
# Run:  python examples/chain_scout_tailor.py "Senior backend engineer, Python, San Francisco" my_resume.txt
#
# Assumed, not observed by the author: Scout's reply contains http(s) links, and
# Tailor accepts a job link followed by resume text (both taken from the listings).
# Look at one real reply from each and tighten the parsing to what you see.
# Note: this sends your resume text to a third party's agent (Tailor).

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agent_call import StandaloneCaller  # noqa: E402

# Copied from the listings. Re-copy from the live listing if a call fails to send.
SCOUT = 'agent1qwv6j9f3355lvl9tqnk8nvas25wfk2mteckp8plqse2ufsaewyyz7yjy2lj'
TAILOR = 'agent1qvtnaa7kacqzz0grackye8r0g7nnjfvhssx04d9c952mnt35dhtpugcwht4'

SAMPLE_RESUME = (
    'Backend engineer, 6 years. Python, FastAPI, PostgreSQL, AWS. '
    'Built a payments API serving 2M requests per day. '
    'Led a migration from a monolith to services.'
)


def first_link(text):
    match = re.search(r'https?://[^\s)>\]]+', text or '')
    return match.group(0).rstrip('.,;') if match else None


def main() -> int:
    role = sys.argv[1] if len(sys.argv) > 1 else 'Senior backend engineer, Python, San Francisco'
    resume = Path(sys.argv[2]).read_text() if len(sys.argv) > 2 else SAMPLE_RESUME

    with StandaloneCaller() as caller:
        # Step 1: a lookup, so one retry is safe.
        jobs = caller.ask(SCOUT, role, timeout=60, retries=1)
        if not jobs.ok:
            print('Scout step failed: ' + jobs.error)
            return 1
        print('Scout answered in %.1fs (%d chars)' % (jobs.seconds, len(jobs.text)))

        # Step 2: pass on only what the next agent needs.
        link = first_link(jobs.text)
        if not link:
            print('Scout replied but no link was found. First 300 chars:')
            print(jobs.text[:300])
            return 1
        print('Tailoring for: ' + link)

        tailored = caller.ask(TAILOR, link + '\n\n' + resume, timeout=90, retries=1)
        if not tailored.ok:
            print('Tailor step failed: ' + tailored.error)
            print('Fallback: here is the job link so the demo still shows a result: ' + link)
            return 1

    print()
    print(tailored.text)
    return 0


if __name__ == '__main__':
    sys.exit(main())
