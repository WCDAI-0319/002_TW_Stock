import io
import unittest
import zipfile

from CODE.tw_g.sources import parse_mof_exports_ods


def make_ods(rows):
    body = "".join(
        "<table:table-row>"
        + "".join(f"<table:table-cell><text:p>{value}</text:p></table:table-cell>" for value in row)
        + "</table:table-row>"
        for row in rows
    )
    xml = (
        '<office:document-content xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
        'xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0" '
        'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0">'
        f"<office:body><office:spreadsheet><table:table>{body}</table:table></office:spreadsheet></office:body>"
        "</office:document-content>"
    ).encode()
    result = io.BytesIO()
    with zipfile.ZipFile(result, "w") as archive:
        archive.writestr("content.xml", xml)
    return result.getvalue()


class MofExportsColumnSelectionTest(unittest.TestCase):
    def test_uses_total_exports_column_not_the_first_positive_number(self):
        payload = make_ods([("Month", "Total Imports", "Total Exports"), ("JAN", "999", "123")])
        frame = parse_mof_exports_ods(payload, "2017-01-01", "2017-02-07", ["2017-02-08"])

        self.assertEqual(len(frame), 1)
        self.assertEqual(float(frame.iloc[0]["raw_value"]), 123.0)


if __name__ == "__main__":
    unittest.main()
