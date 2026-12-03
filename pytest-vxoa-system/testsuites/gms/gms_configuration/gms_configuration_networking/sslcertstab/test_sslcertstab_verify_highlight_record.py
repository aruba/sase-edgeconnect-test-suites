import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.sslcertstab,
    pytest.mark.test_sslcertstabVerifyHighlight
]
class TestSslcertstabVerifyHighlight(ReportEditHighlightTemp, unittest.TestCase):
    """
    Verify highlight record can be selected correctly in new window after edit icon is clicked--SSL Certificates.
    author: bdong
    """
    def init(self):
        self.report = SslCertsTab()
        self.key_header = [self.report.el['table issued_to']]

    def addRecord(self):
        self.step.genStep('Add some test records.')
        rest_dt = {
                    "config": {
                        "host": {
                            "": {
                                "cert": "",
                                "key": ""},
                            "": {
                                "cert": "",
                                 "key": ""}
                        }
                    }
        }
        appliancePost(RestURL.SSLCERTS, rest_dt)

    def deleteRecord(self):
        self.step.genStep('Delete the test record.')
        rest_dt = {"config": {"host":{}}}
        appliancePost(RestURL.SSLCERTS, rest_dt)

    def test_SslcertstabVerifyHighlight(self):
        self.reportEditHighlightTemp()
