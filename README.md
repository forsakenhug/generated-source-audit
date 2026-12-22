# Generated Source Audit

Find generated-looking filenames that a code inventory still counts as first-party source. Review them before using the inventory to rank complexity or churn.

```sh
python generated_source_audit.py files.csv
python -m unittest -v
```

Input: UTF-8 CSV with `path` and `file_category` columns; additional columns are accepted. A finding requires `source_code` and a basename starting with `generated-` or `generated_` and containing an extension. Both slash styles are accepted. JSON lists unique, sorted candidate paths. Exit codes: 0 no candidates, 1 review candidates, 2 invalid/unreadable input.

```csv
path,file_category
app/generated-validators.mjs,source_code
app/generated_config.ts,generated_build
app/handlers.ts,source_code
```

The example flags only `app/generated-validators.mjs`. Naming is a hint, not provenance. This tool does not read source contents, override classifications, edit the report, or recompute grades. It needs only Python 3.
