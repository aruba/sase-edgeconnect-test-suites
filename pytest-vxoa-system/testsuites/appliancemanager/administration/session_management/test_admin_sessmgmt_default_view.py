import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.sessMgmt,
    pytest.mark.TestSessMgmtDefview
]
class TestSessMgmtDefview(VxoaDefaultViewTemp, unittest.TestCase):
    """
    Verify the Default View of page "Session Management" is correct.
    author: bdong
    """
    def init(self):
        self.page = AdminSessionMgmt()
        self.title_section = self.page.be.icon(attr=self.page.el['icon main_cont']).xpath
        self.exp_btn_status = {self.page.el['button def_apply']:False,
                                self.page.el['button def_cancel']:False}
        
    def verify_title(self):
        assert_true(self.page.be.text(ui_name=self.page.el['text title'],section=self.title_section).is_displayed())
        
    def el_is_displayed(self):
        self.step.genInfo('All the radio buttons for protocol are displayed.')
        for i in range(1, 4):
            assert_true(self.page.be.radiobutton(ui_name=self.page.el['radiobutton web_pro'], num=i).is_displayed())
        
        self.step.genInfo('Verify all protocol names are displayed.') 
        all_text = self.page.be.icon(attr=self.page.el['icon web_pro'], num=3).text
        for pro in [self.page.el['text http'], self.page.el['text https'], self.page.el['text both']]:
            assert_true(pro in all_text)
        
        self.step.genInfo('Verify the optional message is displayed and correct.')
        al_msg = self.page.be.icon(attr=self.page.el['icon optional'], num=1)
        ms_msg = self.page.be.icon(attr=self.page.el['icon optional'], num=2)
        assert_true(al_msg.is_displayed())
        assert_true(ms_msg.is_displayed())
        assert_equal(al_msg.text, self.page.el['text al_msg'])
        assert_equal(ms_msg.text, self.page.el['text ms_msg'])
            
        self.step.genInfo('All other elements are displayed.')
        for key,val in self.page.be.dict_filter(self.page.el,['inputbox']).items():
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.page.be.auto_detect(element_type=key, ui_name=val).is_displayed())
            
    def test_SessMgmtDefview(self):
        self.vxoaDefaultViewTemp()
