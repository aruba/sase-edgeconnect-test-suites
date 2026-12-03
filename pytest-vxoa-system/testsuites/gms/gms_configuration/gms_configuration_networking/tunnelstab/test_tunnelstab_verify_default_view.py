import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelstab,
    pytest.mark.test_TunnelstabVerifyDefaultView,
    pytest.mark.sanity_test
]
class TestTunnelstabVerifyDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of tunnels tab.
    author: bdong
    """
    def init(self):
        self.report = TunnelsTab()
        self.exp_btn_status = {self.report.el['button def_export']:True, self.report.el['button def_rs']:True}
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.el_section = self.report.be.icon(attr=self.report.el['icon tunnels_tab']).xpath

    def verifyTable(self):
        self.step.genStep("Verify table header is correct.")
        exp_hdr = self.report.be.dict_filter(self.report.el, ['table '])
        exp_hdr.pop('table overlay_tunnels')
        exp_hdr.pop('table overlay')
        for hdr_key in list(exp_hdr.keys()):
            if 'table pt_' in hdr_key or 'table site_' in hdr_key:
                exp_hdr.pop(hdr_key)
        exp_hdr = list(exp_hdr.values())
        act_hdr = [x for x in self.report.tb.header if x]
        self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
        assert_equal(sorted(exp_hdr),sorted(act_hdr))

    def test_TunnelstabVerifyDefaultView(self):
        self.reportDefaultViewTemp()
