import os

# Run in the tests directory
mypath = os.path.dirname(__file__)
os.chdir(mypath)

def run_sheet(sheet_name, **kwargs):
    import excel2img
    fnout = sheet_name + ".png"
    if os.path.exists(fnout): os.unlink(fnout)
    try:
        excel2img.export_img("test.xlsx", fnout, sheet_name, **kwargs)
    except OSError as e:
        if "Failed to start Excel" in str(e) and os.environ.get("PYTEST_SKIP_EXCEL"):
            # Waive Excel functionality on Travis
            return
        raise
    assert os.path.exists(fnout), fnout + " didn't get generated"
    return fnout

def test_cells():
    run_sheet('Sheet1')

def test_single_chart():
    run_sheet('Sheet2')

def test_autofit_on_inactive_sheet():
    from PIL import Image
    import pytest
    # Sheet2 is active. Sheet1 has short numbers in two default-width columns.
    widths = []
    for mode in (False, 'A1:A7', True):
        image = run_sheet('Sheet1', autofit=mode)
        if image is None:
            pytest.skip("Excel is unavailable")
        with Image.open(image) as result:
            widths.append(result.size[0])
    assert widths[0] > widths[1] > widths[2]

def test_autofit_single_chart():
    run_sheet('Sheet2', autofit=True)

def test_chart_sheet():
    run_sheet('Chart1')

def test_bad_extension():
    import excel2img
    try:
        excel2img.export_img("test.xlsx", "abc.xyz", "Sheet1", None)
    except ValueError as e:
        if 'Unsupported image format' in str(e): return # success
    assert 0, "ValueError('Unsupported image format .XYZ') should have been thrown"
