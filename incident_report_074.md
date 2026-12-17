# Incident Report Guardian 074


## Incident #1 - detected 2026-12-17T12:34:55

| Device | Code | Item | Expected | Actual |
|---|---|---|---|---|
| S3 | GS-01 | hostname | S3-074 | S5-074 |
| S4 | GS-01 | hostname | S4-074 | S2-074 |
| CORE | GS-01 | hostname | CORE-074 | S3-074 |
| S1 | GS-01 | hostname | S1-074 | CORE-074 |
| S5 | GS-01 | hostname | S5-074 | S1-074 |
| S2 | GS-01 | hostname | S2-074 | S4-074 |

## Incident #1 - detected 2026-12-17T12:35:37

| Device | Code | Item | Expected | Actual |
|---|---|---|---|---|
| S5 | GS-01 | hostname | S5-074 | S1-074 |

### Remediation attempt 1

Devices: S5
Command: ansible-playbook --limit S5
Exit code: 0
PLAY RECAP:

```text
*********************************************************************
S5                         : ok=4    changed=2    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0   


[WARNING]: Skipping plugin (/usr/lib/python3/dist-
packages/ansible/plugins/filter/core.py) as it seems to be invalid: cannot
import name 'environmentfilter' from 'jinja2.filters'
(/usr/local/lib/python3.8/dist-packages/jinja2/filters.py)
[WARNING]: Skipping plugin (/usr/lib/python3/dist-
packages/ansible/plugins/filter/mathstuff.py) as it seems to be invalid: cannot
import name 'environmentfilter' from 'jinja2.filters'
(/usr/local/lib/python3.8/dist-packages/jinja2/filters.py)
[WARNING]: To ensure idempotency and correct diff the input configuration lines
should be similar to how they appear if present in the running configuration on
device
[WARNING]: Skipping plugin (/usr/lib/python3/dist-
packages/ansible/plugins/filter/core.py) as it seems to be invalid: cannot
import name 'environmentfilter' from 'jinja2.filters'
(/usr/local/lib/python3.8/dist-packages/jinja2/filters.py)
[WARNING]: Skipping plugin (/usr/lib/python3/dist-
packages/ansible/plugins/filter/mathstuff.py) as it seems to be invalid: cannot
import name 'environmentfilter' from 'jinja2.filters'
(/usr/local/lib/python3.8/dist-packages/jinja2/filters.py)
[WARNING]: Skipping plugin (/usr/lib/python3/dist-
packages/ansible/plugins/filter/core.py) as it seems to be invalid: cannot
import name 'environmentfilter' from 'jinja2.filters'
(/usr/local/lib/python3.8/dist-packages/jinja2/filters.py)
[WARNING]: Skipping plugin (/usr/lib/python3/dist-
packages/ansible/plugins/filter/mathstuff.py) as it seems to be invalid: cannot
import name 'environmentfilter' from 'jinja2.filters'
(/usr/local/lib/python3.8/dist-packages/jinja2/filters.py)
```

### Verified recovered (2026-12-17T12:35:55)

Time to recover: 18 seconds after 1 attempt(s).


## Incident #1 S3
- RECOVERED in 17 seconds

## Incident #1 CORE
- RECOVERED in 17 seconds

## Incident #1 CORE
- RECOVERED in 18 seconds

## Incident #1 CORE
- ESCALATED: CORE
- ESCALATED: CORE

## Incident #1 S3
- RECOVERED in 26 seconds

## Incident #1 CORE
