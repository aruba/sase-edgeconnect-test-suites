import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.ospf_function,
    pytest.mark.test_ospf_monitor_user_view
]
class TestOSPFMonitorUserView(VxoaDefaultViewTemp, unittest.TestCase):
    """
    VXOA-4xxxx:Verify all the elements are showed correctly in monitor user.
    author: bdong
    """
    def init(self):
        Logout().logout()
        assert_true(Login().login(self.drive_data['monitor_user'][0], self.drive_data['monitor_user'][1]))
        self.page = ConfOspf()
        self.exp_btn_status = {self.page.el['button apply_ctn']:False, self.page.el['button cancel_ctn']:False}
        self.target_url = {self.page.el['link widget_routes_hdr']:self.drive_data['urls'][0], self.page.el['link widget_bgp_hdr']:self.drive_data['urls'][1],
                            self.page.el['link widget_peer_priority_hdr']:self.drive_data['urls'][2], self.page.el['link widget_admin_distance_hdr']:self.drive_data['urls'][3]}

    def get_table_header(self):
        self.exp_hdrs = [list(self.page.be.dict_filter(self.page.el, ['table ']).values())]
        if [x for x in self.exp_hdrs if x]:
            self.act_hdrs = [[x for x in self.page.tb.header if x] + [x for x in self.page.tb_nb.header if x]]
    
    def el_is_displayed(self):
        self.step.genInfo('Verify elements in title bar are enabled and displayed.')
        title_sec = self.page.be.icon(attr=self.page.el['icon title_sec']).xpath
        for key,val in self.page.be.dict_filter(self.page.el,['_hdr']).items():
            self.step.genInfo("Verify '%s' is displayed." % val)
            tgt_el = self.page.be.auto_detect(element_type=key, ui_name=val, section=title_sec)
            assert_true(tgt_el.is_displayed() and tgt_el.is_enabled())
        
        self.step.genInfo('Verify switch ospf is displayed and enabled.')
        en_ospf = self.page.be.switch(ui_name=self.page.el['switch enable_ospf'])
        assert_true(en_ospf.is_displayed() and en_ospf.is_enabled())
        
        self.step.genInfo('Verify all elements in main page are disabled and displayed.')
        main_sec = self.page.be.icon(attr=self.page.el['icon main_sec']).xpath
        if en_ospf.value == True:
            btn_apply = self.page.be.button(ui_name=self.page.el['button apply_ctn'])
            en_ospf.set(False)
            btn_apply.click(5)
        for key,val in self.page.be.dict_filter(self.page.el,['_ctn']).items():
            self.step.genInfo("Verify '%s' is displayed." % val)
            tgt_el = self.page.be.auto_detect(element_type=key, ui_name=val, section=main_sec)
            if 'text ' in key:
                assert_true(tgt_el.is_displayed())
            else:
                assert_true(tgt_el.is_displayed() and not tgt_el.is_enabled())
        
        self.step.genInfo('Verify icon "{}" is displayed and disabled.'.format(self.page.el['text ospf_state_detail_ctn']))
        state_icon = self.page.be.icon(attr=self.page.el['icon ospf_state_details'])
        assert_true(state_icon.is_displayed())
        
        self.step.genInfo('Verify all elements for redistributing routes are right.')
        for filter_sec in [[' bgp_', self.page.el['checkbox rbrto_ctn']], ['spp_', self.page.el['checkbox rsrto_ctn']], ['lr_', self.page.el['checkbox rlrto_ctn']]]:
            for key,val in self.page.be.dict_filter(self.page.el,[filter_sec[0]]).items():
                self.step.genInfo("Verify '%s' is displayed." % val)
                tgt_el = self.page.be.auto_detect(element_type=key, ui_name=val, section=filter_sec[1])
                assert_true(tgt_el.is_displayed() and not tgt_el.is_enabled())

    def test_ospf_monitor_user_view(self):
        self.vxoaDefaultViewTemp()
