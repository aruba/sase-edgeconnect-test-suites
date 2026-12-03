import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.builtinapplicationstab,
    pytest.mark.test_built_in_applications_search
]
class TestbuiltinapplicationstabSearch(ReportSearchTemp,unittest.TestCase):
    """
    sel-1355:Verify the button 'Search' can work well on Built-in Applications
    author: llei
    """
    def init(self):
        self.report = BuiltinApplicationstab()
        self.app2 = ApMgmGlobals.getOtherAppliance()
        self.search_column = self.report.el['table name']

    def before(self):
        self.el_section = self.report.be.icon(attr=self.report.el['icon whole'],ignore_hidden=True).xpath
        tree = DynaTree()
        tree.disselect("%s (%s)" % (self.app2['mgmt_addr'], self.app2['name'].upper()))
    
    def test_builtinapplicationstabSearch(self):
        self.reportSearchTemp()
