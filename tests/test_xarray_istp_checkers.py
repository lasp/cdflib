import os

import numpy as np
import pytest
import xarray as xr

from cdflib import CDF
from cdflib.xarray import xarray_to_cdf
from cdflib.xarray.xarray_to_cdf import ISTPError

sample_global_attributes = {
    "Project": "Hail Mary",
    "Source_name": "Thin Air",
    "Discipline": "None",
    "Data_type": "counts",
    "Descriptor": "Midichlorians in unicorn blood",
    "Data_version": "3.14",
    "Logical_file_id": "SEVENTEEN",
    "PI_name": "Darth Vader",
    "PI_affiliation": "Dark Side",
    "TEXT": "AHHHHH",
    "Instrument_type": "Banjo",
    "Mission_group": "Impossible",
    "Logical_source": ":)",
    "Logical_source_description": ":(",
}
sample_variable_attributes = {
    "CATDESC": "data",
    "DISPLAY_TYPE": "spectrogram",
    "FIELDNAM": "test",
    "FORMAT": "test",
    "UNITS": "test",
    "VALIDMIN": 0,
    "VALIDMAX": 10,
    "FILLVAL": np.int64(-9223372036854775808),
}
sample_data_variable_attributes = sample_variable_attributes | {"VAR_TYPE": "data", "LABLAXIS": "test"}
sample_support_variable_attributes = sample_variable_attributes | {"VAR_TYPE": "support_data"}


def test_istp_dimension_attribute_checker():
    # Create a bare-minimum ISTP compliant file
    pytest.importorskip("xarray")

    var_data = [[1, 2, 3], [1, 2, 3], [1, 2, 3]]
    var_dims = ["epoch", "direction"]
    data = xr.Variable(var_dims, var_data, sample_data_variable_attributes | {"DEPEND_0": "epoch", "DEPEND_1": "direction"})
    epoch_data = [1, 2, 3]
    epoch_dims = ["epoch"]
    epoch = xr.Variable(epoch_dims, epoch_data, sample_support_variable_attributes)
    dir_data = [1, 2, 3]
    dir_dims = ["direction"]
    direction = xr.Variable(dir_dims, dir_data, sample_support_variable_attributes)

    ds = xr.Dataset(data_vars={"data": data, "epoch": epoch, "direction": direction}, attrs=sample_global_attributes)

    xarray_to_cdf(ds, "hello.cdf", auto_fix_depends=False, terminate_on_warning=True)
    os.remove("hello.cdf")


def test_istp_dimension_attribute_checker_with_typo():
    # Put an extra "n" on the end of "DEPEND_1":"directionn" from the last test,
    # and make sure it fails
    pytest.importorskip("xarray")

    var_data = [[1, 2, 3], [1, 2, 3], [1, 2, 3]]
    var_dims = ["epoch", "direction"]
    data = xr.Variable(var_dims, var_data, sample_data_variable_attributes | {"DEPEND_0": "epoch", "DEPEND_1": "directionn"})
    epoch_data = [1, 2, 3]
    epoch_dims = ["epoch"]
    epoch = xr.Variable(epoch_dims, epoch_data, sample_support_variable_attributes)
    dir_data = [1, 2, 3]
    dir_dims = ["direction"]
    direction = xr.Variable(dir_dims, dir_data, sample_support_variable_attributes)

    ds = xr.Dataset(data_vars={"data": data, "epoch": epoch, "direction": direction}, attrs=sample_global_attributes)
    with pytest.raises(ISTPError):
        xarray_to_cdf(ds, "hello.cdf", auto_fix_depends=False, terminate_on_warning=True)

    if os.path.exists("hello.cdf"):
        os.remove("hello.cdf")


def test_istp_support_data_has_depends():
    # We're going to test that a support_data variable is allowed to have its own DEPEND_{i}
    pytest.importorskip("xarray")

    var_data = [[1, 2, 3], [1, 2, 3], [1, 2, 3]]
    var_dims = ["epoch", "direction"]
    data = xr.Variable(var_dims, var_data, sample_data_variable_attributes | {"DEPEND_0": "epoch", "DEPEND_1": "direction"})
    support_data = [1, 2, 3]
    support_dims = ["direction"]
    support = xr.Variable(support_dims, support_data, sample_support_variable_attributes | {"DEPEND_1": "direction"})
    epoch_data = [1, 2, 3]
    epoch_dims = ["epoch"]
    epoch = xr.Variable(epoch_dims, epoch_data, sample_support_variable_attributes)
    dir_data = [1, 2, 3]
    dir_dims = ["direction"]
    direction = xr.Variable(dir_dims, dir_data, sample_support_variable_attributes)

    ds = xr.Dataset(
        data_vars={"data": data, "epoch": epoch, "direction": direction, "support": support}, attrs=sample_global_attributes
    )

    xarray_to_cdf(ds, "hello.cdf", auto_fix_depends=False, terminate_on_warning=True)
    os.remove("hello.cdf")


def test_istp_support_data_has_depends_expected_failure():
    # We're going to mimic the previous test, but give support a DEPEND_0 of "epoch".
    # This should make it fail, because it does not have enough dimensions
    pytest.importorskip("xarray")

    var_data = [[1, 2, 3], [1, 2, 3], [1, 2, 3]]
    var_dims = ["epoch", "direction"]
    data = xr.Variable(var_dims, var_data, sample_data_variable_attributes | {"DEPEND_0": "epoch", "DEPEND_1": "direction"})
    support_data = [1, 2, 3]
    support_dims = ["direction"]
    support = xr.Variable(
        support_dims, support_data, sample_support_variable_attributes | {"DEPEND_0": "epoch", "DEPEND_1": "direction"}
    )
    epoch_data = [1, 2, 3]
    epoch_dims = ["epoch"]
    epoch = xr.Variable(epoch_dims, epoch_data, sample_support_variable_attributes)
    dir_data = [1, 2, 3]
    dir_dims = ["direction"]
    direction = xr.Variable(dir_dims, dir_data, sample_support_variable_attributes)

    ds = xr.Dataset(
        data_vars={"data": data, "epoch": epoch, "direction": direction, "support": support}, attrs=sample_global_attributes
    )

    with pytest.raises(ISTPError):
        xarray_to_cdf(ds, "hello.cdf", auto_fix_depends=False, terminate_on_warning=True)

    if os.path.exists("hello.cdf"):
        os.remove("hello.cdf")


def _stack_plot_dataset(data_variable_attributes):
    var_data = [[1, 2, 3], [1, 2, 3], [1, 2, 3]]
    var_dims = ["epoch", "direction"]
    data = xr.Variable(var_dims, var_data, data_variable_attributes)
    epoch_data = [1, 2, 3]
    epoch_dims = ["epoch"]
    epoch = xr.Variable(epoch_dims, epoch_data, sample_support_variable_attributes)
    dir_data = [1, 2, 3]
    dir_dims = ["direction"]
    direction = xr.Variable(dir_dims, dir_data, sample_support_variable_attributes)

    return xr.Dataset(data_vars={"data": data, "epoch": epoch, "direction": direction}, attrs=sample_global_attributes)


def test_istp_stack_plot_with_lablaxis_only():
    # LABLAXIS and LABL_PTR_1 are alternatives in the ISTP guidelines, so a
    # stack_plot variable with a DEPEND_1 but only a LABLAXIS (and no
    # LABL_PTR_1) is compliant
    pytest.importorskip("xarray")

    ds = _stack_plot_dataset(
        sample_variable_attributes
        | {
            "VAR_TYPE": "data",
            "DISPLAY_TYPE": "stack_plot",
            "LABLAXIS": "test",
            "DEPEND_0": "epoch",
            "DEPEND_1": "direction",
        }
    )

    xarray_to_cdf(ds, "hello.cdf", auto_fix_depends=False, terminate_on_warning=True)
    os.remove("hello.cdf")


def test_istp_stack_plot_without_lablaxis_or_labl_ptr_1_expected_failure():
    # A stack_plot variable with a DEPEND_1 still needs at least one of
    # LABLAXIS or LABL_PTR_1
    pytest.importorskip("xarray")

    ds = _stack_plot_dataset(
        sample_variable_attributes
        | {
            "VAR_TYPE": "data",
            "DISPLAY_TYPE": "stack_plot",
            "DEPEND_0": "epoch",
            "DEPEND_1": "direction",
        }
    )

    with pytest.raises(ISTPError):
        xarray_to_cdf(ds, "hello.cdf", auto_fix_depends=False, terminate_on_warning=True)

    if os.path.exists("hello.cdf"):
        os.remove("hello.cdf")


def test_istp_stack_plot_still_requires_labl_ptr_2():
    # LABLAXIS can only stand in for LABL_PTR_1; higher dimensions of a
    # stack_plot variable still require their own LABL_PTR_i
    pytest.importorskip("xarray")

    var_data = np.ones((3, 3, 3))
    var_dims = ["epoch", "direction", "direction_2"]
    data = xr.Variable(
        var_dims,
        var_data,
        sample_variable_attributes
        | {
            "VAR_TYPE": "data",
            "DISPLAY_TYPE": "stack_plot",
            "LABLAXIS": "test",
            "DEPEND_0": "epoch",
            "DEPEND_1": "direction",
            "DEPEND_2": "direction_2",
        },
    )
    epoch = xr.Variable(["epoch"], [1, 2, 3], sample_support_variable_attributes)
    direction = xr.Variable(["direction"], [1, 2, 3], sample_support_variable_attributes)
    direction_2 = xr.Variable(["direction_2"], [1, 2, 3], sample_support_variable_attributes)
    direction_label = xr.Variable(["direction"], np.array(["a", "b", "c"]), {"VAR_TYPE": "metadata"})

    ds = xr.Dataset(
        data_vars={
            "data": data,
            "epoch": epoch,
            "direction": direction,
            "direction_2": direction_2,
            "direction_label": direction_label,
        },
        attrs=sample_global_attributes,
    )

    with pytest.raises(ISTPError, match=r"LABL_PTR_2 attribute is required for variable data"):
        xarray_to_cdf(ds, "hello.cdf", auto_fix_depends=False, terminate_on_warning=True)

    if os.path.exists("hello.cdf"):
        os.remove("hello.cdf")


def test_non_istp_converts_null_variable_attributes(caplog, tmp_path):
    pytest.importorskip("xarray")

    data = xr.Variable(
        ["epoch"],
        [1, 2, 3],
        {
            "DEPEND_0": "epoch",
            "NULL_NONE": None,
            "NULL_EMPTY": "",
            "NULL_LIST": [],
            "NULL_DICT": {},
            "KEPT": "ok",
        },
    )
    epoch = xr.Variable(["epoch"], [1, 2, 3], {})
    ds = xr.Dataset(data_vars={"data": data, "epoch": epoch})

    file_path = tmp_path / "non_istp_drop_null_attrs.cdf"

    with caplog.at_level("WARNING"):
        xarray_to_cdf(ds, file_path, istp=False)

    cdf_file = CDF(file_path)
    atts = cdf_file.varattsget("data")

    assert atts["NULL_NONE"] == ""
    assert atts["NULL_EMPTY"] == ""
    assert atts["NULL_LIST"] == ""
    assert atts["NULL_DICT"] == ""
    assert atts["KEPT"] == "ok"
    assert atts["DEPEND_0"] == "epoch"
