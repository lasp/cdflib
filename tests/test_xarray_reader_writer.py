import os
import urllib.request

import numpy as np
import pytest
import xarray as xr

from cdflib import CDF, cdfwrite
from cdflib.xarray import cdf_to_xarray, xarray_to_cdf

# To run these tests use `pytest --remote-data`

# These unit tests read in data to xarray, typically in the form of a CDF or netCDF file, and then spit it back out
# again into a CDF file.  The created CDF files are then read back into xarray with the cdf_to_xarray function.

# The files are hosted on the MAVEN SDC website.  If that website becomes defunct in the future, a new location for
# these files will have to be chosen.

# Some of the netCDF files present in this script were created from CDF files using the NASA SPDF converting tools.
# The primary motivation for doing so was to read the data into xarray using different methods (cdf_to_xarray vs load_dataset)


@pytest.mark.parametrize(
    "cdf_fname, nc_fname",
    [
        ("mms1_fpi_brst_l2_des-moms_20151016130334_v3.3.0.cdf", "mms1_fpi_brst_l2_des-moms_20151016130334_v3.3.0.nc"),
        ("mms2_epd-eis_srvy_l2_extof_20160809_v3.0.4.cdf", "mms2_epd-eis_srvy_l2_extof_20160809_v3.0.4.nc"),
        ("mms2_fgm_srvy_l2_20160809_v4.47.0.cdf", "mms2_fgm_srvy_l2_20160809_v4.47.0.nc"),
        ("mvn_lpw_l2_lpiv_20180717_v02_r02.cdf", "mvn_lpw_l2_lpiv_20180717_v02_r02.nc"),
        ("mvn_lpw_l2_lpnt_20180717_v03_r01.cdf", "mvn_lpw_l2_lpnt_20180717_v03_r01.nc"),
        ("mvn_swi_l2_onboardsvyspec_20180720_v01_r01.cdf", "mvn_swi_l2_onboardsvyspec_20180720_v01_r01.nc"),
        ("mvn_lpw_l2_mrgscpot_20180717_v02_r01.cdf", "mvn_lpw_l2_mrgscpot_20180717_v02_r01.nc"),
        ("mvn_swi_l2_finearc3d_20180720_v01_r01.cdf", "mvn_swi_l2_finearc3d_20180720_v01_r01.nc"),
        ("omni_hro2_1min_20151001_v01.cdf", "omni_hro2_1min_20151001_v01.nc"),
        ("thc_l2_sst_20210709_v01.cdf", "thc_l2_sst_20210709_v01.nc"),
        ("thg_l2_mag_amd_20070323_v01.cdf", "thg_l2_mag_amd_20070323_v01.nc"),
        ("wi_elsp_3dp_20210115_v01.cdf", "wi_elsp_3dp_20210115_v01.nc"),
        ("wi_k0_spha_20210121_v01.cdf", "wi_k0_spha_20210121_v01.nc"),
    ],
)
@pytest.mark.remote_data
def test_xarray_read_write(tmp_path, cdf_fname, nc_fname):
    url = f"https://lasp.colorado.edu/maven/sdc/public/data/sdc/web/cdflib_testing/{cdf_fname}"
    if not os.path.exists(cdf_fname):
        urllib.request.urlretrieve(url, cdf_fname)

    a = cdf_to_xarray(cdf_fname, fillval_to_nan=True)

    xarray_to_cdf(a, tmp_path / cdf_fname)
    b = cdf_to_xarray(tmp_path / cdf_fname, fillval_to_nan=True)

    url = f"https://lasp.colorado.edu/maven/sdc/public/data/sdc/web/cdflib_testing/{nc_fname}"
    if not os.path.exists(nc_fname):
        urllib.request.urlretrieve(url, nc_fname)

    c = xr.load_dataset(nc_fname)
    xarray_to_cdf(c, tmp_path / ("nc_" + cdf_fname))
    d = cdf_to_xarray(tmp_path / ("nc_" + cdf_fname), fillval_to_nan=True)


@pytest.mark.remote_data
def test_MGITM_model():
    fname = "MGITM_LS180_F130_150615.nc"
    url = "https://lasp.colorado.edu/maven/sdc/public/data/sdc/web/cdflib_testing/MGITM_LS180_F130_150615.nc"
    if not os.path.exists(fname):
        urllib.request.urlretrieve(url, fname)

    c = xr.load_dataset("MGITM_LS180_F130_150615.nc")
    for var in c:
        c[var].attrs["VAR_TYPE"] = "data"
    c = c.rename({"Latitude": "latitude", "Longitude": "longitude"})
    c["longitude"].attrs["VAR_TYPE"] = "support_data"
    c["latitude"].attrs["VAR_TYPE"] = "support_data"
    c["altitude"].attrs["VAR_TYPE"] = "support_data"

    xarray_to_cdf(c, "MGITM_LS180_F130_150615-created-from-netcdf-input.cdf")
    d = cdf_to_xarray("MGITM_LS180_F130_150615-created-from-netcdf-input.cdf", fillval_to_nan=True)
    os.remove("MGITM_LS180_F130_150615-created-from-netcdf-input.cdf")
    os.remove("MGITM_LS180_F130_150615.nc")


@pytest.mark.remote_data
def test_goes_mag():
    fname = "dn_magn-l2-hires_g17_d20211219_v1-0-1.nc"
    url = "https://lasp.colorado.edu/maven/sdc/public/data/sdc/web/cdflib_testing/dn_magn-l2-hires_g17_d20211219_v1-0-1.nc"
    if not os.path.exists(fname):
        urllib.request.urlretrieve(url, fname)

    c = xr.load_dataset("dn_magn-l2-hires_g17_d20211219_v1-0-1.nc")
    for var in c:
        c[var].attrs["VAR_TYPE"] = "data"
    c["coordinate"].attrs["VAR_TYPE"] = "support_data"
    c["time"].attrs["VAR_TYPE"] = "support_data"
    c["time_orbit"].attrs["VAR_TYPE"] = "support_data"
    xarray_to_cdf(c, "dn_magn-l2-hires_g17_d20211219_v1-0-1-created-from-netcdf-input.cdf")
    d = cdf_to_xarray("dn_magn-l2-hires_g17_d20211219_v1-0-1-created-from-netcdf-input.cdf", fillval_to_nan=True)
    os.remove("dn_magn-l2-hires_g17_d20211219_v1-0-1-created-from-netcdf-input.cdf")
    os.remove("dn_magn-l2-hires_g17_d20211219_v1-0-1.nc")


@pytest.mark.remote_data
def test_saber():
    fname = "SABER_L2B_2021020_103692_02.07.nc"
    url = "https://lasp.colorado.edu/maven/sdc/public/data/sdc/web/cdflib_testing/SABER_L2B_2021020_103692_02.07.nc"
    if not os.path.exists(fname):
        urllib.request.urlretrieve(url, fname)

    c = xr.load_dataset("SABER_L2B_2021020_103692_02.07.nc")
    for var in c:
        c[var].attrs["VAR_TYPE"] = "data"
    c["event"].attrs["VAR_TYPE"] = "support_data"
    c["sclatitude"].attrs["VAR_TYPE"] = "support_data"
    c["sclongitude"].attrs["VAR_TYPE"] = "support_data"
    c["scaltitude"].attrs["VAR_TYPE"] = "support_data"
    xarray_to_cdf(c, "SABER_L2B_2021020_103692_02.07-created-from-netcdf-input.cdf")
    d = cdf_to_xarray("SABER_L2B_2021020_103692_02.07-created-from-netcdf-input.cdf", fillval_to_nan=True)
    os.remove("SABER_L2B_2021020_103692_02.07-created-from-netcdf-input.cdf")
    os.remove("SABER_L2B_2021020_103692_02.07.nc")


@pytest.mark.remote_data
def test_euv():
    fname = "mvn_euv_l3_minute_20201130_v14_r02.cdf"
    url = "https://lasp.colorado.edu/maven/sdc/public/data/sdc/web/cdflib_testing/mvn_euv_l3_minute_20201130_v14_r02.cdf"
    if not os.path.exists(fname):
        urllib.request.urlretrieve(url, fname)

    a = cdf_to_xarray("mvn_euv_l3_minute_20201130_v14_r02.cdf", fillval_to_nan=True)
    xarray_to_cdf(a, "mvn_euv_l3_minute_20201130_v14_r02-created-from-cdf-input.cdf")
    b = cdf_to_xarray("mvn_euv_l3_minute_20201130_v14_r02-created-from-cdf-input.cdf", fillval_to_nan=True)
    os.remove("mvn_euv_l3_minute_20201130_v14_r02-created-from-cdf-input.cdf")
    os.remove("mvn_euv_l3_minute_20201130_v14_r02.cdf")


@pytest.mark.remote_data
def test_sep_anc():
    fname = "mvn_sep_l2_anc_20210501_v06_r00.cdf"
    url = "https://lasp.colorado.edu/maven/sdc/public/data/sdc/web/cdflib_testing/mvn_sep_l2_anc_20210501_v06_r00.cdf"
    if not os.path.exists(fname):
        urllib.request.urlretrieve(url, fname)

    a = cdf_to_xarray("mvn_sep_l2_anc_20210501_v06_r00.cdf", fillval_to_nan=True)
    xarray_to_cdf(a, "mvn_sep_l2_anc_20210501_v06_r00-created-from-cdf-input.cdf")
    a = cdf_to_xarray("mvn_sep_l2_anc_20210501_v06_r00-created-from-cdf-input.cdf", fillval_to_nan=True)
    os.remove("mvn_sep_l2_anc_20210501_v06_r00-created-from-cdf-input.cdf")
    os.remove("mvn_sep_l2_anc_20210501_v06_r00.cdf")


@pytest.mark.remote_data
def test_sep_svy():
    fname = "mvn_sep_l2_s2-raw-svy-full_20191231_v04_r05.cdf"
    url = "https://lasp.colorado.edu/maven/sdc/public/data/sdc/web/cdflib_testing/mvn_sep_l2_s2-raw-svy-full_20191231_v04_r05.cdf"
    if not os.path.exists(fname):
        urllib.request.urlretrieve(url, fname)

    a = cdf_to_xarray("mvn_sep_l2_s2-raw-svy-full_20191231_v04_r05.cdf", fillval_to_nan=True)
    xarray_to_cdf(a, "mvn_sep_l2_s2-raw-svy-full_20191231_v04_r05-created-from-cdf-input.cdf")
    b = cdf_to_xarray("mvn_sep_l2_s2-raw-svy-full_20191231_v04_r05-created-from-cdf-input.cdf", fillval_to_nan=True)
    os.remove("mvn_sep_l2_s2-raw-svy-full_20191231_v04_r05-created-from-cdf-input.cdf")
    os.remove("mvn_sep_l2_s2-raw-svy-full_20191231_v04_r05.cdf")


"""
# TOO MUCH MEMORY

def test_sta():

    fname = 'mvn_sta_l2_d1-32e4d16a8m_20201130_v02_r04.cdf'
    url = (
        "https://lasp.colorado.edu/maven/sdc/public/data/sdc/web/cdflib_testing/mvn_sta_l2_d1-32e4d16a8m_20201130_v02_r04.cdf")
    if not os.path.exists(fname):
        urllib.request.urlretrieve(url, fname)

    a = cdf_to_xarray("mvn_sta_l2_d1-32e4d16a8m_20201130_v02_r04.cdf",
                             fillval_to_nan=True)
    xarray_to_cdf(a, 'mvn_sta_l2_d1-32e4d16a8m_20201130_v02_r04-created-from-cdf-input.cdf')
    b = cdf_to_xarray('mvn_sta_l2_d1-32e4d16a8m_20201130_v02_r04-created-from-cdf-input.cdf',
                             fillval_to_nan=True)
    os.remove('mvn_sta_l2_d1-32e4d16a8m_20201130_v02_r04-created-from-cdf-input.cdf')
    os.remove('mvn_sta_l2_d1-32e4d16a8m_20201130_v02_r04.cdf')
"""


@pytest.mark.remote_data
def test_swe_arc3d():
    fname = "mvn_swe_l2_arc3d_20180717_v04_r02.cdf"
    url = "https://lasp.colorado.edu/maven/sdc/public/data/sdc/web/cdflib_testing/mvn_swe_l2_arc3d_20180717_v04_r02.cdf"
    if not os.path.exists(fname):
        urllib.request.urlretrieve(url, fname)

    a = cdf_to_xarray("mvn_swe_l2_arc3d_20180717_v04_r02.cdf", fillval_to_nan=True)
    xarray_to_cdf(a, "mvn_swe_l2_arc3d_20180717_v04_r02-created-from-cdf-input.cdf")
    b = cdf_to_xarray("mvn_swe_l2_arc3d_20180717_v04_r02-created-from-cdf-input.cdf", fillval_to_nan=True)
    os.remove("mvn_swe_l2_arc3d_20180717_v04_r02-created-from-cdf-input.cdf")
    os.remove("mvn_swe_l2_arc3d_20180717_v04_r02.cdf")

    fname = "mvn_swe_l2_arc3d_20180717_v04_r02.nc"
    url = "https://lasp.colorado.edu/maven/sdc/public/data/sdc/web/cdflib_testing/mvn_swe_l2_arc3d_20180717_v04_r02.nc"
    if not os.path.exists(fname):
        urllib.request.urlretrieve(url, fname)

    c = xr.load_dataset("mvn_swe_l2_arc3d_20180717_v04_r02.nc")
    xarray_to_cdf(c, "mvn_swe_l2_arc3d_20180717_v04_r02-created-from-netcdf-input.cdf")
    d = cdf_to_xarray("mvn_swe_l2_arc3d_20180717_v04_r02-created-from-netcdf-input.cdf", fillval_to_nan=True)
    os.remove("mvn_swe_l2_arc3d_20180717_v04_r02-created-from-netcdf-input.cdf")
    os.remove("mvn_swe_l2_arc3d_20180717_v04_r02.nc")


@pytest.mark.remote_data
def test_swe_svyspec():
    fname = "mvn_swe_l2_svyspec_20180718_v04_r04.cdf"
    url = "https://lasp.colorado.edu/maven/sdc/public/data/sdc/web/cdflib_testing/mvn_swe_l2_svyspec_20180718_v04_r04.cdf"
    if not os.path.exists(fname):
        urllib.request.urlretrieve(url, fname)

    a = cdf_to_xarray("mvn_swe_l2_svyspec_20180718_v04_r04.cdf", fillval_to_nan=True)
    xarray_to_cdf(a, "mvn_swe_l2_svyspec_20180718_v04_r04-created-from-cdf-input.cdf")
    b = cdf_to_xarray("mvn_swe_l2_svyspec_20180718_v04_r04-created-from-cdf-input.cdf", fillval_to_nan=True)
    os.remove("mvn_swe_l2_svyspec_20180718_v04_r04-created-from-cdf-input.cdf")
    os.remove("mvn_swe_l2_svyspec_20180718_v04_r04.cdf")

    fname = "mvn_swe_l2_svyspec_20180718_v04_r04.nc"
    url = "https://lasp.colorado.edu/maven/sdc/public/data/sdc/web/cdflib_testing/mvn_swe_l2_svyspec_20180718_v04_r04.nc"
    if not os.path.exists(fname):
        urllib.request.urlretrieve(url, fname)

    c = xr.load_dataset("mvn_swe_l2_svyspec_20180718_v04_r04.nc")
    xarray_to_cdf(c, "mvn_swe_l2_svyspec_20180718_v04_r04-created-from-netcdf-input.cdf")
    d = cdf_to_xarray("mvn_swe_l2_svyspec_20180718_v04_r04-created-from-netcdf-input.cdf", fillval_to_nan=True)
    os.remove("mvn_swe_l2_svyspec_20180718_v04_r04-created-from-netcdf-input.cdf")
    os.remove("mvn_swe_l2_svyspec_20180718_v04_r04.nc")


@pytest.mark.remote_data
def test_raids():
    fname = "raids_nirs_20100823_v1.1.nc"
    url = "https://lasp.colorado.edu/maven/sdc/public/data/sdc/web/cdflib_testing/raids_nirs_20100823_v1.1.nc"
    if not os.path.exists(fname):
        urllib.request.urlretrieve(url, fname)

    c = xr.load_dataset("raids_nirs_20100823_v1.1.nc")
    xarray_to_cdf(c, "raids_nirs_20100823_v1.1-created-from-netcdf-input.cdf")
    d = cdf_to_xarray("raids_nirs_20100823_v1.1-created-from-netcdf-input.cdf", fillval_to_nan=True)
    os.remove("raids_nirs_20100823_v1.1-created-from-netcdf-input.cdf")
    os.remove("raids_nirs_20100823_v1.1.nc")


"""
# TOO MUCH MEMORY

def test_rbsp():

    fname = 'rbsp-a_magnetometer_1sec-gsm_emfisis-l3_20190122_v1.6.2.cdf'
    url = (
        "https://lasp.colorado.edu/maven/sdc/public/data/sdc/web/cdflib_testing/rbsp-a_magnetometer_1sec-gsm_emfisis-l3_20190122_v1.6.2.cdf")
    if not os.path.exists(fname):
        urllib.request.urlretrieve(url, fname)

    a = cdf_to_xarray("rbsp-a_magnetometer_1sec-gsm_emfisis-l3_20190122_v1.6.2.cdf",
                              fillval_to_nan=True)
    xarray_to_cdf(a, 'rbsp-a_magnetometer_1sec-gsm_emfisis-l3_20190122_v1.6.2-created-from-cdf-input.cdf')
    b = cdf_to_xarray('rbsp-a_magnetometer_1sec-gsm_emfisis-l3_20190122_v1.6.2-created-from-cdf-input.cdf',
                              fillval_to_nan=True)
    os.remove('rbsp-a_magnetometer_1sec-gsm_emfisis-l3_20190122_v1.6.2-created-from-cdf-input.cdf')
    os.remove('rbsp-a_magnetometer_1sec-gsm_emfisis-l3_20190122_v1.6.2.cdf')
"""


@pytest.mark.remote_data
def test_see_l3():
    fname = "see__L3_2021009_012_01.ncdf"
    url = "https://lasp.colorado.edu/maven/sdc/public/data/sdc/web/cdflib_testing/see__L3_2021009_012_01.ncdf"
    if not os.path.exists(fname):
        urllib.request.urlretrieve(url, fname)

    c = xr.load_dataset("see__L3_2021009_012_01.ncdf")
    xarray_to_cdf(c, "see__L3_2021009_012_01.ncdfhello2.cdf")
    d = cdf_to_xarray("see__L3_2021009_012_01.ncdfhello2.cdf", fillval_to_nan=True)
    os.remove("see__L3_2021009_012_01.ncdfhello2.cdf")
    os.remove("see__L3_2021009_012_01.ncdf")


@pytest.mark.remote_data
def test_see_l2a():
    fname = "see__xps_L2A_2021006_012_02.ncdf"
    url = "https://lasp.colorado.edu/maven/sdc/public/data/sdc/web/cdflib_testing/see__xps_L2A_2021006_012_02.ncdf"
    if not os.path.exists(fname):
        urllib.request.urlretrieve(url, fname)

    c = xr.load_dataset("see__xps_L2A_2021006_012_02.ncdf")
    xarray_to_cdf(c, "see__xps_L2A_2021006_012_02.ncdfhello2.cdf")
    d = cdf_to_xarray("see__xps_L2A_2021006_012_02.ncdfhello2.cdf", fillval_to_nan=True)
    os.remove("see__xps_L2A_2021006_012_02.ncdfhello2.cdf")
    os.remove("see__xps_L2A_2021006_012_02.ncdf")


@pytest.mark.remote_data
def test_something():
    fname = "sgpsondewnpnC1.nc"
    url = "https://lasp.colorado.edu/maven/sdc/public/data/sdc/web/cdflib_testing/sgpsondewnpnC1.nc"
    if not os.path.exists(fname):
        urllib.request.urlretrieve(url, fname)

    c = xr.load_dataset("sgpsondewnpnC1.nc")
    xarray_to_cdf(c, "sgpsondewnpnC1-created-from-netcdf-input.cdf")
    d = cdf_to_xarray("sgpsondewnpnC1-created-from-netcdf-input.cdf", fillval_to_nan=True)
    os.remove("sgpsondewnpnC1-created-from-netcdf-input.cdf")
    os.remove("sgpsondewnpnC1.nc")


def test_build_from_scratch():
    pytest.importorskip("xarray")
    var_data = [[1, 2, 3], [1, 2, 3], [1, 2, 3]]
    var_dims = ["epoch", "direction"]
    data = xr.Variable(var_dims, var_data)
    epoch_data = [1, 2, 3]
    epoch_dims = ["epoch"]
    epoch = xr.Variable(epoch_dims, epoch_data)
    ds = xr.Dataset(data_vars={"data": data, "epoch": epoch})
    xarray_to_cdf(ds, "hello.cdf")
    os.remove("hello.cdf")
    global_attributes = {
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
    data = xr.Variable(var_dims, var_data)
    epoch = xr.Variable(epoch_dims, epoch_data)
    ds = xr.Dataset(data_vars={"data": data, "epoch": epoch}, attrs=global_attributes)
    xarray_to_cdf(ds, "hello.cdf")
    os.remove("hello.cdf")
    dir_data = [1, 2, 3]
    dir_dims = ["direction"]
    direction = xr.Variable(dir_dims, dir_data)
    ds = xr.Dataset(data_vars={"data": data, "epoch": epoch, "direction": direction}, attrs=global_attributes)
    xarray_to_cdf(ds, "hello.cdf")
    os.remove("hello.cdf")


def test_depend_0_round_trip_stays_string(tmp_path):
    pytest.importorskip("xarray")

    epoch_data = np.array(["2001-01-01T00:00:00", "2001-01-01T00:00:01"], dtype="datetime64[ns]")
    epoch = xr.Variable(["Epoch"], epoch_data)
    data = xr.Variable(["Epoch"], [1.0, 2.0], {"DEPEND_0": "Epoch", "VAR_TYPE": "data"})
    ds = xr.Dataset(data_vars={"data": data, "Epoch": epoch})

    file_path = tmp_path / "hello_depend.cdf"

    xarray_to_cdf(ds, file_path, istp=False)
    out = cdf_to_xarray(file_path, to_datetime=True)

    assert out["data"].attrs["DEPEND_0"] == "Epoch"
    assert not isinstance(out["data"].attrs["DEPEND_0"], np.datetime64)


def test_xarray_to_cdf_skips_epoch_compression_by_default(tmp_path):
    pytest.importorskip("xarray")

    epoch_data = np.array(["2001-01-01T00:00:00", "2001-01-01T00:00:01"], dtype="datetime64[ns]")
    epoch = xr.Variable(["epoch"], epoch_data)
    epoch_1 = xr.Variable(["epoch"], epoch_data)
    data = xr.Variable(["epoch"], [1.0, 2.0], {"DEPEND_0": "epoch", "VAR_TYPE": "data"})
    ds = xr.Dataset(data_vars={"data": data, "epoch": epoch, "epoch_1": epoch_1})

    file_path = tmp_path / "epoch_compression.cdf"

    xarray_to_cdf(ds, file_path, istp=False, compression=6)

    with CDF(file_path) as cdf:
        assert cdf.varinq("epoch").Compress == 0
        assert cdf.varinq("epoch_1").Compress == 0
        assert cdf.varinq("data").Compress == 6


def test_xarray_to_cdf_skips_spdf_epoch_like_time_variable_compression(tmp_path):
    pytest.importorskip("xarray")

    time_data = np.array(["2001-01-01T00:00:00", "2001-01-01T00:00:01"], dtype="datetime64[ns]")
    on_off_times = xr.Variable(["on_off_times"], time_data, {"CDF_DATA_TYPE": "CDF_TIME_TT2000"})
    on_off_events = xr.Variable(
        ["on_off_times"],
        [0, 1],
        {"DEPEND_0": "on_off_times", "VAR_TYPE": "support_data"},
    )
    ds = xr.Dataset(data_vars={"on_off_events": on_off_events, "on_off_times": on_off_times})

    file_path = tmp_path / "epoch_like_compression.cdf"

    xarray_to_cdf(ds, file_path, istp=False, compression=6)

    with CDF(file_path) as cdf:
        assert cdf.varinq("on_off_times").Compress == 0
        assert cdf.varinq("on_off_events").Compress == 6


def test_xarray_to_cdf_keeps_range_epoch_compression_enabled(tmp_path):
    pytest.importorskip("xarray")

    time_data = np.array(["2001-01-01T00:00:00", "2001-01-01T00:00:01"], dtype="datetime64[ns]")
    range_epoch = xr.Variable(["range_epoch"], time_data, {"CDF_DATA_TYPE": "CDF_EPOCH"})
    data = xr.Variable(["range_epoch"], [1.0, 2.0], {"DEPEND_0": "range_epoch", "VAR_TYPE": "data"})
    ds = xr.Dataset(data_vars={"data": data, "range_epoch": range_epoch})

    file_path = tmp_path / "range_epoch_compression.cdf"

    xarray_to_cdf(ds, file_path, istp=False, compression=6)

    with CDF(file_path) as cdf:
        assert cdf.varinq("range_epoch").Compress == 6
        assert cdf.varinq("data").Compress == 6


def test_xarray_to_cdf_compression_skip_vars(tmp_path):
    pytest.importorskip("xarray")

    epoch_data = np.array(["2001-01-01T00:00:00", "2001-01-01T00:00:01"], dtype="datetime64[ns]")
    epoch = xr.Variable(["epoch"], epoch_data)
    data = xr.Variable(["epoch"], [1.0, 2.0], {"DEPEND_0": "epoch", "VAR_TYPE": "data"})
    ds = xr.Dataset(data_vars={"data": data, "epoch": epoch})

    file_path = tmp_path / "compression_skip_vars.cdf"

    xarray_to_cdf(ds, file_path, istp=False, compression=6, compression_skip_vars=["data"])

    with CDF(file_path) as cdf:
        assert cdf.varinq("epoch").Compress == 0
        assert cdf.varinq("data").Compress == 0


def test_xarray_to_cdf_writes_istp_bin_location_as_real4(tmp_path):
    pytest.importorskip("xarray")

    epoch_data = np.array(["2001-01-01T00:00:00", "2001-01-01T00:00:01"], dtype="datetime64[ns]")
    epoch = xr.Variable(["epoch"], epoch_data, {"BIN_LOCATION": 0})
    data = xr.Variable(
        ["epoch"],
        [1.0, 2.0],
        {
            "DEPEND_0": "epoch",
            "VAR_TYPE": "data",
            "BIN_LOCATION": 0.5,
            "VALIDMIN": 0.0,
            "VALIDMAX": 10.0,
            "FILLVAL": -1e31,
        },
    )
    ds = xr.Dataset(data_vars={"data": data, "epoch": epoch})

    file_path = tmp_path / "bin_location_real4.cdf"

    xarray_to_cdf(ds, file_path, istp=True)

    with CDF(file_path) as cdf:
        epoch_bin_location = cdf.attget("BIN_LOCATION", "epoch")
        data_bin_location = cdf.attget("BIN_LOCATION", "data")

        assert epoch_bin_location.Data_Type == "CDF_REAL4"
        assert epoch_bin_location.Data == np.float32(0)
        assert data_bin_location.Data_Type == "CDF_REAL4"
        assert data_bin_location.Data == np.float32(0.5)


def test_xarray_to_cdf_preserves_non_istp_bin_location_type_inference(tmp_path):
    pytest.importorskip("xarray")

    epoch_data = np.array(["2001-01-01T00:00:00", "2001-01-01T00:00:01"], dtype="datetime64[ns]")
    epoch = xr.Variable(["epoch"], epoch_data)
    data = xr.Variable(["epoch"], [1.0, 2.0], {"BIN_LOCATION": 0})
    ds = xr.Dataset(data_vars={"data": data, "epoch": epoch})

    file_path = tmp_path / "bin_location_non_istp.cdf"

    xarray_to_cdf(ds, file_path, istp=False)

    with CDF(file_path) as cdf:
        bin_location = cdf.attget("BIN_LOCATION", "data")

        assert bin_location.Data_Type == "CDF_INT8"
        assert bin_location.Data == np.int64(0)


def test_xarray_to_cdf_casts_istp_integer_epoch_attributes_to_tt2000(tmp_path):
    pytest.importorskip("xarray")

    epoch_attrs = {
        "FILLVAL": -9223372036854775808,
        "VALIDMIN": 315576066184000000,
        "VALIDMAX": 3155716869184000000,
    }
    delta_attrs = {"FILLVAL": -9223372036854775808, "VALIDMIN": 0, "VALIDMAX": 86000000000000}
    epoch = xr.Variable(["epoch"], np.array([800000000000000000, 810000000000000000], dtype=np.int64), epoch_attrs)
    epoch_delta = xr.Variable(["epoch"], np.array([1, 2], dtype=np.int64), {"DEPEND_0": "epoch", **delta_attrs})
    ds = xr.Dataset(data_vars={"epoch_delta": epoch_delta, "epoch": epoch})

    file_path = tmp_path / "integer_epoch_attributes.cdf"

    xarray_to_cdf(ds, file_path, istp=True)

    with CDF(file_path) as cdf:
        assert cdf.varinq("epoch").Data_Type_Description == "CDF_TIME_TT2000"
        for att, value in epoch_attrs.items():
            epoch_att = cdf.attget(att, "epoch")
            assert epoch_att.Data_Type == "CDF_TIME_TT2000"
            assert epoch_att.Data == value
        # Integer attributes on non-time variables keep the variable's integer type
        for att, value in delta_attrs.items():
            delta_att = cdf.attget(att, "epoch_delta")
            assert delta_att.Data_Type == "CDF_INT8"
            assert delta_att.Data == value


def test_xarray_to_cdf_preserves_istp_float_epoch_attributes(tmp_path):
    pytest.importorskip("xarray")

    # Float attributes that are not representable as TT2000 must not be cast to it,
    # otherwise reading them back as datetimes overflows
    epoch_attrs = {
        "FILLVAL": np.float32(np.nan),
        "VALIDMIN": np.float32(-1e38),
        "VALIDMAX": np.float32(1e38),
    }
    epoch = xr.Variable(["epoch"], np.array([800000000000000000, 810000000000000000], dtype=np.int64), epoch_attrs)
    ds = xr.Dataset(data_vars={"epoch": epoch})

    file_path = tmp_path / "float_epoch_attributes.cdf"

    xarray_to_cdf(ds, file_path, istp=True)

    # We skip the conversion in this case, so the data type for the
    # attributes remain unchanged.
    with CDF(file_path) as cdf:
        assert cdf.varinq("epoch").Data_Type_Description == "CDF_TIME_TT2000"
        for att in epoch_attrs:
            assert cdf.attget(att, "epoch").Data_Type != "CDF_TIME_TT2000"

    round_trip = cdf_to_xarray(file_path, to_datetime=True)
    assert round_trip["epoch"].attrs["VALIDMIN"] == np.float32(-1e38)
    assert round_trip["epoch"].attrs["VALIDMAX"] == np.float32(1e38)


def test_cdf_to_xarray_out_of_range_time_attributes(tmp_path, caplog):
    pytest.importorskip("xarray")

    # Time attributes that do not fit in datetime64[ns] should not prevent the file from being read (issue 353)
    file_path = tmp_path / "out_of_range_time_attributes.cdf"
    var_spec = {"Variable": "epoch", "Data_Type": 31, "Num_Elements": 1, "Rec_Vary": True, "Dim_Sizes": []}
    var_attrs = {
        "FILLVAL": [315569347199999.0, "CDF_EPOCH"],  # 9999-12-29T23:59:59.999
        "VALIDMIN": [63429523200000.0, "CDF_EPOCH"],  # 2010-01-01
        "VALIDMAX": [94670899200000.0, "CDF_EPOCH"],  # 3000-01-01
    }
    with cdfwrite.CDF(file_path) as cdf:
        cdf.write_var(var_spec, var_attrs=var_attrs, var_data=np.array([63745056000000.0, 63745056004000.0]))

    epoch = cdf_to_xarray(file_path, to_datetime=True)["epoch"]

    expected = np.array(["2020-01-01T00:00:00", "2020-01-01T00:00:04"], dtype="datetime64[ns]")
    np.testing.assert_array_equal(epoch.values, expected)
    assert np.isnat(epoch.attrs["FILLVAL"])
    assert epoch.attrs["VALIDMIN"] == np.datetime64("2010-01-01", "ns")
    assert np.isnat(epoch.attrs["VALIDMAX"])
    # Only VALIDMAX is worth a warning, the year 9999 is a fill value
    assert "94670899200000.0" in caplog.text
    assert "315569347199999.0" not in caplog.text


def test_smoke(cdf_path, tmp_path):
    a = cdf_to_xarray(cdf_path, fillval_to_nan=True)
    xarray_to_cdf(a, tmp_path / cdf_path.name)


def test_open_cdf_matches_path(cdf_path):
    xr.testing.assert_identical(
        cdf_to_xarray(CDF(cdf_path, string_encoding="latin-1")),
        cdf_to_xarray(cdf_path),
    )


def test_datetime64_conversion():
    # verifying that everything writes correctly
    pytest.importorskip("xarray")
    var_data = [[1, 2, 3], [1, 2, 3], [1, 2, 3]]
    var_dims = ["epoch", "direction"]
    data = xr.Variable(var_dims, var_data)
    epoch_data = [np.datetime64(1, "s"), np.datetime64(2, "s"), np.datetime64(3, "s")]
    epoch_dims = ["epoch"]
    epoch = xr.Variable(epoch_dims, epoch_data)
    ds = xr.Dataset(data_vars={"data": data, "epoch": epoch})
    xarray_to_cdf(ds, "hello.cdf")
    x = cdf_to_xarray("hello.cdf", to_datetime=True)
    assert x["epoch"][0] == np.datetime64("1970-01-01T00:00:01")
    os.remove("hello.cdf")


def test_datetime64_conversion_odd_units():
    # verifying that everything writes correctly.
    # This time, it uses days as the base unit, and verifies that it comes back out again as days.
    pytest.importorskip("xarray")
    var_data = [[1, 2, 3], [1, 2, 3], [1, 2, 3]]
    var_dims = ["epoch", "direction"]
    data = xr.Variable(var_dims, var_data)
    epoch_data = [np.datetime64("2000-01-01"), np.datetime64("2000-01-02"), np.datetime64("2000-01-03")]
    epoch_dims = ["epoch"]
    epoch = xr.Variable(epoch_dims, epoch_data)
    ds = xr.Dataset(data_vars={"data": data, "epoch": epoch})
    xarray_to_cdf(ds, "hello.cdf")
    x = cdf_to_xarray("hello.cdf", to_datetime=True)
    assert x["epoch"][1] == np.datetime64("2000-01-02")
    os.remove("hello.cdf")


@pytest.mark.parametrize(
    "times",
    [
        ["NaT"],
        ["NaT", "NaT"],
        ["2020-01-01T01:02:03.123456789", "NaT", "2021-01-01"],
    ],
)
@pytest.mark.parametrize(
    "cdf_type, fillval, precision",
    [
        ("CDF_EPOCH", -1.0e31, "ms"),
        ("CDF_EPOCH16", complex(-1.0e31, -1.0e31), "ns"),
        ("CDF_TIME_TT2000", -9223372036854775808, "ns"),
    ],
)
def test_xarray_to_cdf_writes_nat_as_fillval(tmp_path, cdf_type, fillval, precision, times):
    times = np.array(times, dtype="datetime64[ns]")
    file_path = tmp_path / "nat.cdf"
    ds = xr.Dataset(coords={"epoch": ("epoch", times, {"CDF_DATA_TYPE": cdf_type})})
    xarray_to_cdf(ds, file_path)

    raw = np.atleast_1d(CDF(file_path).varget("epoch"))
    np.testing.assert_array_equal(raw == fillval, np.isnat(times))

    round_trip = cdf_to_xarray(file_path, to_datetime=True)
    expected = times.astype(f"datetime64[{precision}]").astype("datetime64[ns]")
    np.testing.assert_array_equal(round_trip["epoch"].values, expected)


@pytest.mark.parametrize(
    "cdf_type, fillval",
    [
        ("CDF_EPOCH", -1.0e31),
        ("CDF_EPOCH16", complex(-1.0e31, -1.0e31)),
        ("CDF_TIME_TT2000", -9223372036854775808),
    ],
)
def test_xarray_to_cdf_writes_nat_attributes_as_fillval(tmp_path, cdf_type, fillval):
    file_path = tmp_path / "nat_attributes.cdf"
    attrs = {"CDF_DATA_TYPE": cdf_type, "FILLVAL": np.datetime64("NaT", "ns")}
    ds = xr.Dataset(coords={"epoch": ("epoch", np.array(["2020-01-01"], dtype="datetime64[ns]"), attrs)})
    xarray_to_cdf(ds, file_path)

    assert CDF(file_path).varattsget("epoch")["FILLVAL"] == fillval
    assert np.isnat(cdf_to_xarray(file_path, to_datetime=True)["epoch"].attrs["FILLVAL"])


def test_xarray_to_cdf_sets_tt2000_fillval_attribute(tmp_path):
    # When FILLVAL is missing it is added automatically, as NaT for CDF_TIME_TT2000
    file_path = tmp_path / "automatic_fillval.cdf"
    attrs = {"VAR_TYPE": "support_data"}
    ds = xr.Dataset(coords={"epoch": ("epoch", np.array(["2020-01-01"], dtype="datetime64[ns]"), attrs)})
    xarray_to_cdf(ds, file_path)

    assert CDF(file_path).varattsget("epoch")["FILLVAL"] == -9223372036854775808


def test_numpy_string_array():
    # There was odd bahavior with the xarray_to_cdf function with regards to arrays of strings.
    # We want to verify that arrays of strings can be written and read back out correctly.
    pytest.importorskip("xarray")
    var_data = ["a", "b", "c"]
    var_dims = ["epoch"]
    data = xr.Variable(var_dims, var_data)
    epoch_data = [np.datetime64("2000-01-01"), np.datetime64("2000-01-02"), np.datetime64("2000-01-03")]
    epoch_dims = ["epoch"]
    epoch = xr.Variable(epoch_dims, epoch_data)
    ds = xr.Dataset(data_vars={"data": data, "epoch": epoch})
    xarray_to_cdf(ds, "hello.cdf")
    x = cdf_to_xarray("hello.cdf", to_datetime=True)
    assert x["data"][2] == "c"
    os.remove("hello.cdf")


@pytest.mark.parametrize(
    "cdf_type, dtype",
    [
        ("CDF_INT1", np.int8),
        ("CDF_BYTE", np.int8),
        ("CDF_INT2", np.int16),
        ("CDF_INT4", np.int32),
        ("CDF_UINT1", np.uint8),
        ("CDF_UINT2", np.uint16),
        ("CDF_UINT4", np.uint32),
    ],
)
@pytest.mark.parametrize("custom_fill", [False, True])
@pytest.mark.parametrize("istp", [False, True])
def test_integer_fillval_read_write(tmp_path, cdf_type, dtype, custom_fill, istp):
    bounds = np.iinfo(dtype)
    fill = 42 if custom_fill else bounds.min if bounds.min < 0 else bounds.max
    raw = np.array([bounds.min + (fill == bounds.min), fill, bounds.max - (fill == bounds.max)], dtype=dtype)
    file_path = tmp_path / "integer_fillval.cdf"
    with cdfwrite.CDF(file_path) as writer:
        writer.write_var(
            {"Variable": "counts", "Data_Type": getattr(writer, cdf_type), "Num_Elements": 1, "Rec_Vary": True, "Dim_Sizes": []},
            var_attrs={"FILLVAL": [int(fill), cdf_type]},
            var_data=raw,
        )

    data = cdf_to_xarray(file_path, fillval_to_nan=True)
    expected = raw.astype(np.float64)
    expected[1] = np.nan
    np.testing.assert_array_equal(data["counts"].values, expected)
    assert data["counts"].dtype == np.float64
    assert data["counts"].attrs["FILLVAL"] == fill

    raw_data = cdf_to_xarray(file_path, fillval_to_nan=False)
    assert raw_data["counts"].dtype == raw.dtype
    np.testing.assert_array_equal(raw_data["counts"].values, raw)

    # The writer infers the CDF type from the current Xarray dtype.
    # Preserve the declared fill value even though masking promoted the dtype.
    output = tmp_path / "integer_fillval_roundtrip.cdf"
    xarray_to_cdf(data, output, istp=istp)
    with CDF(output) as reader:
        assert reader.varinq("counts").Data_Type_Description == "CDF_DOUBLE"
        assert reader.attget("FILLVAL", "counts").Data == fill
        if istp:
            assert reader.attget("FILLVAL", "counts").Data_Type == "CDF_DOUBLE"
        np.testing.assert_array_equal(reader.varget("counts"), raw.astype(np.float64))
    roundtrip = cdf_to_xarray(output, fillval_to_nan=True)
    np.testing.assert_array_equal(roundtrip["counts"].values, expected)

    # A second export must keep the missing sample masked after the marker becomes a float.
    second = tmp_path / "integer_fillval_second.cdf"
    xarray_to_cdf(roundtrip, second, istp=istp)
    with CDF(second) as reader:
        assert reader.attget("FILLVAL", "counts").Data == fill
        np.testing.assert_array_equal(reader.varget("counts"), raw.astype(np.float64))
    np.testing.assert_array_equal(cdf_to_xarray(second, fillval_to_nan=True)["counts"].values, expected)

    # A caller can still explicitly request the original integer CDF type.
    explicit = data.copy(deep=True)
    explicit["counts"].attrs["CDF_DATA_TYPE"] = cdf_type
    integer_output = tmp_path / "integer_fillval_explicit.cdf"
    xarray_to_cdf(explicit, integer_output, istp=istp)
    with CDF(integer_output) as reader:
        assert reader.varinq("counts").Data_Type_Description in (
            ("CDF_INT1", "CDF_BYTE") if cdf_type in ("CDF_INT1", "CDF_BYTE") else (cdf_type,)
        )
        assert reader.attget("FILLVAL", "counts").Data == fill
        np.testing.assert_array_equal(reader.varget("counts"), raw)
    np.testing.assert_array_equal(cdf_to_xarray(integer_output, fillval_to_nan=True)["counts"].values, expected)


@pytest.mark.parametrize(
    "values, fill, expected_dtype",
    [
        ([0, 1], 42, np.int32),
        ([42], 42, np.float64),
        ([42, 42], 42, np.float64),
    ],
)
def test_integer_fillval_promotion_only_on_match(tmp_path, values, fill, expected_dtype):
    file_path = tmp_path / "integer_fillval_match.cdf"
    raw = np.array(values, dtype=np.int32)
    with cdfwrite.CDF(file_path) as writer:
        writer.write_var(
            {"Variable": "counts", "Data_Type": writer.CDF_INT4, "Num_Elements": 1, "Rec_Vary": True, "Dim_Sizes": []},
            var_attrs={"FILLVAL": [fill, "CDF_INT4"]},
            var_data=raw,
        )
    data = cdf_to_xarray(file_path, fillval_to_nan=True)["counts"]
    assert data.dtype == expected_dtype
    np.testing.assert_array_equal(data.isnull().values, raw == fill)
    np.testing.assert_array_equal(data.values[raw != fill], raw[raw != fill])


def test_integer_fillval_int8_not_promoted(tmp_path):
    file_path = tmp_path / "int8_fillval.cdf"
    raw = np.array([2**53 + 1, np.iinfo(np.int64).min, -(2**53 + 1)], dtype=np.int64)
    with cdfwrite.CDF(file_path) as writer:
        writer.write_var(
            {"Variable": "counts", "Data_Type": writer.CDF_INT8, "Num_Elements": 1, "Rec_Vary": True, "Dim_Sizes": []},
            var_attrs={"FILLVAL": [int(raw[1]), "CDF_INT8"]},
            var_data=raw,
        )
    data = cdf_to_xarray(file_path, fillval_to_nan=True)["counts"]
    assert data.dtype == np.int64
    np.testing.assert_array_equal(data.values, raw)


@pytest.mark.parametrize("nan_to_fillval", [False, True])
def test_integer_fillval_export_after_calculation(tmp_path, nan_to_fillval):
    file_path = tmp_path / "integer_fillval_calculation.cdf"
    with cdfwrite.CDF(file_path) as writer:
        writer.write_var(
            {"Variable": "counts", "Data_Type": writer.CDF_INT4, "Num_Elements": 1, "Rec_Vary": True, "Dim_Sizes": []},
            var_attrs={"FILLVAL": [42, "CDF_INT4"]},
            var_data=np.array([1, 42, 2], dtype=np.int32),
        )
    data = cdf_to_xarray(file_path, fillval_to_nan=True)
    data["counts"].values[0] = 1.5
    output = tmp_path / "integer_fillval_calculation_output.cdf"
    xarray_to_cdf(data, output, istp=True, nan_to_fillval=nan_to_fillval)
    with CDF(output) as reader:
        assert reader.varinq("counts").Data_Type_Description == "CDF_DOUBLE"
        np.testing.assert_array_equal(reader.varget("counts"), [1.5, 42 if nan_to_fillval else np.nan, 2])
    np.testing.assert_array_equal(cdf_to_xarray(output, fillval_to_nan=True)["counts"].values, [1.5, np.nan, 2])


@pytest.mark.parametrize("as_coordinate", [False, True])
@pytest.mark.parametrize("explicit_integer", [False, True])
def test_integer_fillval_writer_preserves_declared_data_marker(tmp_path, as_coordinate, explicit_integer):
    attrs = {"FILLVAL": np.int32(42)}
    if explicit_integer:
        attrs["CDF_DATA_TYPE"] = "CDF_INT4"
    counts = xr.Variable(["record0"], np.array([1.0, np.nan, 2.0]), attrs)
    dataset = xr.Dataset(coords={"counts": counts}) if as_coordinate else xr.Dataset({"counts": counts})
    path = tmp_path / "declared_marker.cdf"
    xarray_to_cdf(dataset, path, istp=False)
    with CDF(path) as reader:
        assert reader.varinq("counts").Data_Type_Description == ("CDF_INT4" if explicit_integer else "CDF_DOUBLE")
        assert reader.attget("FILLVAL", "counts").Data == 42
        np.testing.assert_array_equal(reader.varget("counts"), [1, 42, 2])


def test_integer_fillval_writer_leaves_unrelated_attribute_conversion_unchanged(tmp_path):
    counts = xr.Variable(["record0"], np.array([1.0, np.nan, 2.0]), {"FILLVAL": np.int32(42), "other": np.float64(np.nan)})
    dataset = xr.Dataset({"counts": counts})
    path = tmp_path / "declared_marker_metadata.cdf"
    xarray_to_cdf(dataset, path, istp=False)
    with CDF(path) as reader:
        np.testing.assert_array_equal(reader.varget("counts"), [1, 42, 2])
        assert reader.attget("other", "counts").Data == np.float64(-1e31)


def test_integer_fillval_absent_does_not_promote(tmp_path):
    path = tmp_path / "no_fillval.cdf"
    raw = np.array([1, np.iinfo(np.int32).min, 2], dtype=np.int32)
    with cdfwrite.CDF(path) as writer:
        writer.write_var(
            {"Variable": "counts", "Data_Type": writer.CDF_INT4, "Num_Elements": 1, "Rec_Vary": True, "Dim_Sizes": []},
            var_data=raw,
        )
    data = cdf_to_xarray(path, fillval_to_nan=True)["counts"]
    assert data.dtype == raw.dtype
    np.testing.assert_array_equal(data.values, raw)
