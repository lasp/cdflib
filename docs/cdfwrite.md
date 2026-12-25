# cdfwrite

::: cdflib.cdfwrite

Sample Usage
------------

```python
>>> from dataclasses import asdict
>>> from cdflib import cdfread, cdfwrite
>>>
>>> # Copy a CDF file: its specification, attributes and variables
>>> cdf_master = cdfread.CDF('/path/to/master_file.cdf')
>>> info = cdf_master.cdf_info()
>>> cdf_file = cdfwrite.CDF('/path/to/swea_file.cdf', cdf_spec=asdict(info), delete=True)
>>>
>>> # globalattsget() returns a list of entries for each attribute, while
>>> # write_globalattrs() expects a dictionary of {entry number: value}
>>> global_attrs = {name: dict(enumerate(entries))
...                 for name, entries in cdf_master.globalattsget().items()}
>>> cdf_file.write_globalattrs(global_attrs)
>>>
>>> # Loop through all the zVariables and rVariables
>>> for name in info.zVariables + info.rVariables:
...     # Get the variable's specification, attributes and data
...     var_spec = asdict(cdf_master.varinq(name))
...     var_attrs = cdf_master.varattsget(name)
...     var_data = cdf_master.varget(name) if var_spec['Last_Rec'] >= 0 else None
...     cdf_file.write_var(var_spec, var_attrs=var_attrs, var_data=var_data)
>>>
>>> cdf_file.close()
```

For a variable with sparse records (`var_spec['Sparse']` is not `'No_sparse'`),
pass `var_data` as `[physical_record_numbers, data_values]`. The record numbers
are 0-based. For example, `[[0, 5, 10], data]` for a variable with three
physical records.

`globalattsget()` and `varattsget()` return values without their CDF data types,
so the types of numeric attributes are inferred again when writing and may differ
from the original file. Use `attget()` if the exact type has to be kept.
