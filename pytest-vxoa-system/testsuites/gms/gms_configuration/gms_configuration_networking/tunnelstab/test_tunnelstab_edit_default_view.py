import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelstab,
    pytest.mark.test_tunnelstab_edit_default_view
]
class TestTunnelsTabEditDefaultView(GmsEditDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of "Tunnels"  Edit dialog is correct.
    author: yizhang
    """
    def init(self):
        self.report = TunnelsTab()
        self.report.vel = self.report.be.el['vxoa_conf_app_tunnel']
        self.def_keys = ['checkbox def_use_subnet', 'button overlay', 'button def_underlay', 'button def_pt', 'button def_add_tunnel']
        self.exp_btn_status = {self.report.vel['button overlay']:True, self.report.vel['button def_underlay']:True, self.report.vel['button def_pt']:True, 
                               self.report.vel['button def_add_tunnel']:True}
        self.max_bw = str(applianceGet(RestURL.SCALARS)['maxWanBandwidth'])
    
    def __vTable(self, btn, header):
        self.step.genStep("Click on button '%s'." % btn)
        self.report.be.button(ui_name=btn, section=self.edit_section).click(1)
        self.step.genStep("Verify table header is correct.")
        tb_sec = self.report.be.icon(attr=self.report.vel['icon grid_ctn'],ignore_hidden=True).xpath
        exp_hdr = sorted(self.report.be.dict_filter(self.report.vel, header).values())
        exp_hdr = [x.replace(self.report.vel['table pt_max_bw'], self.report.vel['table pt_max_bw'] % self.max_bw) for x in exp_hdr]
        self.report.vtb = self.report.tb(table=tb_sec)
        act_hdr = sorted([x for x in self.report.vtb.header if x])
        self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
        assert_equal(exp_hdr,act_hdr)
        self.step.genStep("Verify inputbox Search is displayed.")
        assert_true(self.report.be.inputbox(ui_name=self.report.vel['inputbox def_search'], section=tb_sec).is_displayed())
    
    def verifyTable(self):
        self.step.genStep("Verify button '%s' is selected." % self.selected_btn)
        assert_true(self.report.be.el['common_element']['icon active_status'] in self.report.be.button(ui_name=self.selected_btn, section=self.edit_section).attr_class)
        self.__vTable(self.report.vel['button overlay'], ['table ol'])
        self.__vTable(self.report.vel['button def_underlay'], ['table name', 'table status', 'table admin_state', 'table auto_discover_mtu', 'table mtu', 'table local_ip', 'table remote_ip', 'table auto_max_bw', 'table max_bw', 'table mode', 'table advanced_tunnel'])
        self.__vTable(self.report.vel['button def_pt'], ['table pt_'])
        
    def test_TunnelsTabEditDefaultView(self):
        self.selected_btn = self.report.vel['button def_underlay']
        self.gmsEditDefaultViewTemp()
        self.step.genStep("Switch to Passthrough tab.")
        self.selected_btn = self.report.vel['button def_pt']
        self.report.be.button(ui_name=self.selected_btn).click(1)
        self.gmsEditDefaultViewTemp()
