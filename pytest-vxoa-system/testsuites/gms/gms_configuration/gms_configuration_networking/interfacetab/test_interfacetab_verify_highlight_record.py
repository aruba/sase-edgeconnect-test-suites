import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.interfacetab,
    pytest.mark.test_InterfacetabVerifyHighlight
]
class TestInterfacetabVerifyHighlight(ReportEditHighlightTemp, unittest.TestCase):
    """
    Verify highlight record can be selected correctly in new window after edit icon is clicked--Interface.
    author: bdong
    """
    def init(self):
        self.report = InterfaceTab()
        self.key_header = [self.report.el['table name']]

    def test_InterfacetabVerifyHighlight(self):
        self.reportEditHighlightTemp()
