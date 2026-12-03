import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.bgptab,
    pytest.mark.test_bgptab_edit_default_view
]
class TestBgpTabEditDefaultView(GmsEditDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of "BGP"  Edit dialog is correct.
    author: yizhang
    """
    def init(self):
        self.report = BgpTab()
        self.report.vel = self.report.be.el['vxoa_conf_bgp']
        self.def_keys = ['checkbox def_enable', 'inputbox def_system', 'inputbox def_route', 'checkbox def_bgp_peer', 'button def_add', 'inputbox def_search']
        self.exp_btn_status = {self.report.vel['button def_add']:True}
    
    def verifyTable(self):
        self.step.genStep("Verify table header is correct.")
        exp_hdr = sorted(self.report.be.dict_filter(self.report.vel, ['table edit', 'table peer', 'table remote', 'table remote', 'table type', 'table enable_import', 'table pass', 'table metic_delta']).values())
        self.report.vtb = self.report.tb(table=self.edit_section)
        act_hdr = [x for x in self.report.vtb.header if x]
        act_hdr = sorted([x.replace('IP', self.report.vel['table peer']) for x in act_hdr])
        self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
        assert_equal(exp_hdr,act_hdr)
    
    def test_BgpTabEditDefaultView(self):
        self.gmsEditDefaultViewTemp()
