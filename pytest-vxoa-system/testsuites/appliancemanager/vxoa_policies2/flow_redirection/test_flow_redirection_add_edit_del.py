import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import random
pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.flowredirection,
    pytest.mark.test_flow_redirection_add_edit_del
]
class TestFlowRedirectionAddEditDel(VxoaTableAddEditDelTemp,unittest.TestCase):
    """
    Verify the settings of Flow Redirection page can be changed. And the table can add/edit/delete entry.
    author: rwei
    """
    def init(self):
        self.page = FlowRedirection()
        self.entry_val_orig = [{self.page.el['table peer_ip']:(lab_credentials.get('ip_0013'))},{self.page.el['table peer_ip']:(lab_credentials.get('ip_0573'))}]
        self.entry_val_edit = [{self.page.el['table peer_ip']:(lab_credentials.get('ip_0120'))},{self.page.el['table peer_ip']:(lab_credentials.get('ip_2417'))}]
    
    def getRest(self):
        self.tb_rst = self.page.parseRest(applianceGet(self.page.rest, other_app='no'))['table']
    
    def restore(self):
        for i,item in enumerate(self.page.be.dict_filter(self.page.el,['checkbox def_enable','inputbox def_wait_time','select def_interface']).items()):
            self.page.be.auto_detect(element_type=item[0], ui_name=item[1],axes='following-sibling',ignore_hidden=True).set(self.orig_val[i])
            
    def before(self):
        self.step.genStep('Edit the entry in the table and save settings.')
        self.orig_val = []
        for key,val in list(self.page.be.dict_filter(self.page.el,['checkbox def_enable','inputbox def_wait_time','select def_interface']).items()):
            self.orig_val.append(self.page.be.auto_detect(element_type=key, ui_name=val,axes='following-sibling',ignore_hidden=True).value)
            
        edit_val = [not self.orig_val[0],str(random.randint(0,500)),'mgmt1']
        self.page.be.checkbox(ui_name=self.page.el['checkbox def_enable'],axes='following-sibling',ignore_hidden=True).set(edit_val[0])
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_wait_time'],axes='following-sibling',ignore_hidden=True).set(edit_val[1])
        self.page.be.select(ui_name=self.page.el['select def_interface'],axes='following-sibling',ignore_hidden=True).set(edit_val[2])
        self.saveSettings()
        
        for i,item in enumerate(self.page.be.dict_filter(self.page.el,['checkbox def_enable','inputbox def_wait_time','select def_interface']).items()):
            act_val = self.page.be.auto_detect(element_type=item[0], ui_name=item[1],axes='following-sibling',ignore_hidden=True).value
            self.step.genInfo("'%s' value, exp: %s, act: %s." % (item[1],edit_val[i],act_val))
            assert_equal(edit_val[i],act_val)
        
        self.step.genStep('Verify the UI data is consistent with Rest API.')
        rest = self.page.parseRest(applianceGet(self.page.rest, other_app='no'))
        act_val = [rest[self.page.el['checkbox def_enable']],str(rest[self.page.el['inputbox def_wait_time']]),rest[self.page.el['select def_interface']]]
        self.step.genInfo('GMS UI data: %s, Rest data: %s.' % (edit_val, act_val))
        assert_equal(edit_val,act_val)
    
    def test_flow_redirection_add_edit_del(self):
        self.vxoaTableAddEditDelTemp()

    
