import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.interfacetab,
    pytest.mark.test_interfacetab_edit_default_view
]
class TestInterfaceTabEditDefaultView(GmsEditDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of "Interface"  Edit dialog is correct.
    author: yizhang
    """
    def init(self):
        self.report = InterfaceTab()
        self.report.vel = self.report.be.el['vxoa_conf_interfaces']
    
    def verifyTable(self):
        self.step.genStep("Verify table header of 'Hardware' is correct.")
        hardware_sec = self.report.be.icon(attr=self.report.vel['icon hardware']).xpath
        exp_hdr = sorted(self.report.be.dict_filter(self.report.vel, self.def_header_keys).values())
        self.report.vtb = self.report.tb(table=hardware_sec)
        act_hdr = sorted([x for x in self.report.vtb.header if x])
        self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
        assert_equal(exp_hdr,act_hdr)
        self.step.genInfo("Verify inputbox search is displayed.")
        assert_true(self.report.be.inputbox(ui_name=self.report.vel['inputbox def_search'],section=hardware_sec).is_displayed())
        
        self.step.genStep("Verify table header of 'Hardware' is correct.")
        dynamic_sec = self.report.be.icon(attr=self.report.vel['icon dynamic']).xpath
        exp_hdr = sorted(self.report.be.dict_filter(self.report.vel, ['table name', 'table status', 'table ip', 'table mtu']).values())
        self.report.vtb = self.report.tb(table=dynamic_sec)
        act_hdr = sorted([x for x in self.report.vtb.header if x])
        self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
        assert_equal(exp_hdr,act_hdr)
        assert_true(self.report.be.inputbox(ui_name=self.report.vel['inputbox def_search'],section=dynamic_sec).is_displayed())
    
    def test_InterfaceTabEditDefaultView(self):
        self.gmsEditDefaultViewTemp()
