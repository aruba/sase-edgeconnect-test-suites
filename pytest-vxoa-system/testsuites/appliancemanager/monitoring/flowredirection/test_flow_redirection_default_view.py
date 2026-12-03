import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.flowredirect,
    pytest.mark.test_FlowRedirectDefaultView
]
class TestFlowRedirectDefaultView(VxoaDefaultViewTemp, unittest.TestCase):
    """
    Verify the default view of Monitoring - Flow Redirection
    author:jlin
    """
    def init(self):
        self.page = FlowRedirect()
        self.exp_btn_status = {self.page.el['button def_table']:True, self.page.el['button def_chart']:True}
        self.target_url = {self.page.el['link def_widget_config']:self.drive_data['config_title'][0]}
        self.link_section = self.page.be.icon(attr=self.page.el['section link_section']).xpath
                  
    def test_FlowRedirectDefaultView(self):
        self.vxoaDefaultViewTemp()
    
    def get_table_header(self):
        self.act_hdrs = [self.page.ftb.header, self.page.mtb.header]
        self.exp_hdrs = [list(self.page.be.dict_filter(self.page.el, ['table flow_']).values()), list(self.page.be.dict_filter(self.page.el, ['table msg_']).values())]
    
    def before(self):
        self.conf = FlowRedirection()
        self.conf.be.checkbox(ui_name=self.conf.el['checkbox def_enable']).set(True)
        self.conf.tb.delete()
        self.conf.be.button(ui_name=self.conf.el['button def_add_entry']).click()
        self.conf.tb.set(value={self.conf.el['table peer_ip']:(lab_credentials.get('ip_1574'))})
        self.conf.be.button(ui_name=self.conf.el['button def_apply']).click(5)
        self.page.menu.select()
        
    def after(self):
        assert_equal(self.page.be.radiobutton(ui_name=self.page.el['radiobutton def_byte']).value, True)
        assert_equal(self.page.be.radiobutton(ui_name=self.page.el['radiobutton def_mbyte'], axes='preceding-sibling').value, False)
        self.step.genStep("Verify the table header is correct after select Radio '%s'." % self.page.el['radiobutton def_mbyte'])
        self.page.be.radiobutton(ui_name=self.page.el['radiobutton def_mbyte'], axes='preceding-sibling').set(True)
        
        for i,hdr in enumerate(self.exp_hdrs):
            for j,val in enumerate(hdr):
                if 'Bytes' in val or 'bytes' in val:
                    self.exp_hdrs[i][j] = val[:-5] + 'M' + val[-5:]
                if 'Msgs' in val:
                    self.exp_hdrs[i][j] = val[:-4] + 'K' + val[-4:]
                if 'Packets' in val:
                    self.exp_hdrs[i][j] = val[:-7] + 'K' + val[-7:]
                    
        self.act_hdrs = [self.page.ftb.header, self.page.mtb.header]
        if [x for x in self.exp_hdrs if x]:
            for exp_hdr, act_hdr in zip(self.exp_hdrs,self.act_hdrs):
                self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
                assert_equal(sorted(exp_hdr),sorted(act_hdr))
        
        self.step.genStep("Verify that Link '%s' can be click to link to configuration" % self.page.el['link def_widget_config'])
        self.page.be.link(ui_name=self.page.el['link def_widget_config'], section=self.link_section).click(3)
        self.conf.be.checkbox(ui_name=self.conf.el['checkbox def_enable']).set(False)
        self.conf.tb.delete()
        self.conf.be.button(ui_name=self.conf.el['button def_apply']).click(5)
        
        
        
             
        
        
        
        
    
