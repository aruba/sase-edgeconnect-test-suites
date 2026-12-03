import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgbanners,
    pytest.mark.test_template_banners_save_cancel
]
class TestTemplateBannersSaveCancel(TGSaveCancelTemp,unittest.TestCase):
    """
    Verify 'Save','Save As','Cancel' buttons in GMS Banners Template
    author: rwei
    """
    def init(self):
        self.temp = self.tg.el['link tn_banners']
        self.tgel = self.tg.be.el['gms_templates_banners']
        
    def configDef(self):
        self.orig_data1 = self.tg.be.textarea(ui_name=self.tgel["textarea login_msg"], section=self.tg.be.icon(attr=self.tgel["icon input_section"]).xpath).value
        self.orig_data2 = self.tg.be.textarea(ui_name=self.tgel["textarea day_msg"], section=self.tg.be.icon(attr=self.tgel["icon input_section"]).xpath).value
        self.msg1 = genRandomChar("alphabet", 8)
        self.tg.be.textarea(ui_name=self.tgel["textarea login_msg"], section=self.tg.be.icon(attr=self.tgel["icon input_section"]).xpath).set(self.msg1)
        self.tg.be.textarea(ui_name=self.tgel["textarea day_msg"], section=self.tg.be.icon(attr=self.tgel["icon input_section"]).xpath).set(self.msg1)
    
    def configUsr(self):
        self.msg2 = genRandomChar("alphabet", 8)
        self.tg.be.textarea(ui_name=self.tgel["textarea login_msg"], section=self.tg.be.icon(attr=self.tgel["icon input_section"]).xpath).set(self.msg2)
        self.tg.be.textarea(ui_name=self.tgel["textarea day_msg"], section=self.tg.be.icon(attr=self.tgel["icon input_section"]).xpath).set(self.msg2)
        
    def verifyCancel(self):
        curr_data1 = self.tg.be.textarea(ui_name=self.tgel["textarea login_msg"], section=self.tg.be.icon(attr=self.tgel["icon input_section"]).xpath).value
        curr_data2 = self.tg.be.textarea(ui_name=self.tgel["textarea day_msg"], section=self.tg.be.icon(attr=self.tgel["icon input_section"]).xpath).value
        assert_equal(curr_data1, self.orig_data1)
        assert_equal(curr_data2, self.orig_data2)
        
    def verifySaveAs(self):
        curr_data1 = self.tg.be.textarea(ui_name=self.tgel["textarea login_msg"], section=self.tg.be.icon(attr=self.tgel["icon input_section"]).xpath).value
        curr_data2 = self.tg.be.textarea(ui_name=self.tgel["textarea day_msg"], section=self.tg.be.icon(attr=self.tgel["icon input_section"]).xpath).value
        assert_equal(curr_data1, self.msg1)
        assert_equal(curr_data2, self.msg1)
    
    def verifySave(self):
        curr_data1 = self.tg.be.textarea(ui_name=self.tgel["textarea login_msg"], section=self.tg.be.icon(attr=self.tgel["icon input_section"]).xpath).value
        curr_data2 = self.tg.be.textarea(ui_name=self.tgel["textarea day_msg"], section=self.tg.be.icon(attr=self.tgel["icon input_section"]).xpath).value
        assert_equal(curr_data1, self.msg2)
        assert_equal(curr_data2, self.msg2)
        
    def test_TemplateBannersSaveCancel(self):
        self.tgSaveCancelTemp()
