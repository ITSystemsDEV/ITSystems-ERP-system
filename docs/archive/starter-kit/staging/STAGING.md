# Staged code — not yet tested

Written before the bench existed. Copy into the app once `bench new-app its_service` has run:

| Staged file | Copy to |
| --- | --- |
| `staging/its_service/setup/` | `apps/its_service/its_service/setup/` |
| `staging/its_service/tests/test_install.py` | `apps/its_service/its_service/tests/test_install.py` (add an empty `__init__.py` in `tests/` if missing) |

Then add to `apps/its_service/its_service/hooks.py`:

```python
required_apps = ["erpnext"]
after_install = "its_service.setup.install.after_install"
```

And run:

```bash
bench --site development.localhost execute its_service.setup.install.setup
bench --site development.localhost run-tests --app its_service
```
