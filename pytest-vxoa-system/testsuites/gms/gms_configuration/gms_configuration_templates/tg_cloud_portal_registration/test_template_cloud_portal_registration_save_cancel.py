import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_cloud_portal_registration,
    pytest.mark.test_template_groups_cloud_portal_registration_save_cancel
]
class TestTemplateGroupsCloudPortalRegistrationSaveCancel(TGSaveCancelTemp,unittest.TestCase):
    """
    Verify 'Save','Save As','Cancel' buttons in GMS cloud portal registration Template
    author: llei
    """
    def init(self):
        self.temp = self.tg.el['link tn_cloud_portal_registration']
        self.tgel = self.tg.be.el['gms_templates_cloud_portal_registration']
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        
    def configDef(self):
        self.orig_data1 = self.tg.be.inputbox(ui_name=self.tgel['inputbox port'], section=self.tgel['text title'], ignore_hidden=True, axes='following-sibling').value
        self.orig_data2 = self.tg.be.inputbox(ui_name=self.tgel['inputbox host'], section=self.tgel['text title'], ignore_hidden=True, axes='following-sibling').value
        self.config_def_data1 = str(random.randint(100,500))
        self.config_def_data2 = self.drive_data["host"][0]
        self.tg.be.inputbox(ui_name=self.tgel['inputbox port'], section=self.tgel['text title'], ignore_hidden=True, axes='following-sibling').set(self.config_def_data1)
        self.tg.be.inputbox(ui_name=self.tgel['inputbox host'], section=self.tgel['text title'], ignore_hidden=True, axes='following-sibling').set(self.config_def_data2)
    
    def configUsr(self):
        self.config_usr_data1 = str(random.randint(1,100))
        self.config_usr_data2 = self.drive_data["host"][0]
        self.tg.be.inputbox(ui_name=self.tgel['inputbox port'], section=self.tgel['text title'], ignore_hidden=True, axes='following-sibling').set(self.config_usr_data1)
        self.tg.be.inputbox(ui_name=self.tgel['inputbox host'], section=self.tgel['text title'], ignore_hidden=True, axes='following-sibling').set(self.config_def_data2)
        
    def verifyCancel(self):
        curr_data1 = self.tg.be.inputbox(ui_name=self.tgel['inputbox port'], section=self.tgel['text title'], ignore_hidden=True, axes='following-sibling').value
        curr_data2 = self.tg.be.inputbox(ui_name=self.tgel['inputbox host'], section=self.tgel['text title'], ignore_hidden=True, axes='following-sibling').value
        assert_equal(curr_data1, self.orig_data1)
        assert_equal(curr_data2, self.orig_data2)
        
    def verifySaveAs(self):
        curr_data1 = self.tg.be.inputbox(ui_name=self.tgel['inputbox port'], section=self.tgel['text title'], ignore_hidden=True, axes='following-sibling').value
        curr_data2 = self.tg.be.inputbox(ui_name=self.tgel['inputbox host'], section=self.tgel['text title'], ignore_hidden=True, axes='following-sibling').value
        assert_equal(curr_data1, self.config_def_data1)
        assert_equal(curr_data2, self.config_def_data2)
    
    def verifySave(self):
        curr_data1 = self.tg.be.inputbox(ui_name=self.tgel['inputbox port'], section=self.tgel['text title'], ignore_hidden=True, axes='following-sibling').value
        curr_data2 = self.tg.be.inputbox(ui_name=self.tgel['inputbox host'], section=self.tgel['text title'], ignore_hidden=True, axes='following-sibling').value
        assert_equal(curr_data1, self.config_usr_data1)
        assert_equal(curr_data2, self.config_usr_data2)
        
    def test_TemplateGroupsSystemSaveCancel(self):
        self.tgSaveCancelTemp()
