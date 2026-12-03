import pytest
from api.common.gms_dependency import *
from api.common.globals import ApMgmGlobals
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_cloud_portal_registration,
    pytest.mark.test_template_groups_cloud_portal_registration_apply_setting,
    pytest.mark.sanity_test
]
class TestTemplateGroupsCloudPortalRegistrationApplySetting(unittest.TestCase):
    """
    Verify the applying function of cloud portal registration in Template Group.
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tg = TemplateGroups()
        self.tree = DynaTree()
        menu = Menu()
        menu.open(self.tg.menu_nav[0], self.tg.menu_nav[1])
    
    def __setValues(self, value_list):
        self.tg.be.inputbox(ui_name=self.els["inputbox host"], section=self.els['text title'], ignore_hidden=True, axes='following-sibling').set(value_list[0])
        self.tg.be.inputbox(ui_name=self.els["inputbox port"], section=self.els['text title'], ignore_hidden=True, axes='following-sibling').set(value_list[1])
        
    def test_TemplateGroupsCloudPortalRegistrationApplySetting(self):
        self.els = self.tg.be.el['gms_templates_cloud_portal_registration']
        self.tgels = self.tg.be.el['gms_templates']
        
        self.groupname = genRandomChar("alphabet", 8)
        self.step.genStep("Create a new template group(%s)." % self.groupname)
        self.tg.addTempGroup(self.groupname)
        
        self.step.genStep("Switch to '%s' template" % self.tgels["link tn_cloud_portal_registration"])
        self.tg.switchTemplate(self.tgels["link tn_cloud_portal_registration"])
        
        self.step.genStep("Change Settings")
        ui_data = {}
        value_list = [self.drive_data["host"][0],self.drive_data["port"][0]]
        self.__setValues(value_list)
        
        for key,val in list(self.tg.be.dict_filter(self.els, ['inputbox']).items()):
            ui_data[val] = self.tg.be.auto_detect(element_type=key, ui_name=val, section=self.els['text title'], ignore_hidden=True, axes='following-sibling').value
        self.step.genInfo("ui_data === %s." % (ui_data))
        
        self.step.genStep("Select two appliance")
        self.tree.select(self.tree.el['link tree_root'])
        sp1 = ApMgmGlobals.getAppliance()
        self.sp1_name = sp1['name'].upper()
        sp2 = ApMgmGlobals.getOtherAppliance()
        self.sp2_name = sp2['name'].upper()
        
        self.step.genStep("Apply the template %s" % self.tgels["link tn_cloud_portal_registration"])
        success_msg = self.tg.applyTemp(self.tgels["link tn_cloud_portal_registration"])
        success_msg_1 = success_msg[self.sp1_name][self.tgels["link tn_cloud_portal_registration"]]
        success_msg_2 = success_msg[self.sp2_name][self.tgels["link tn_cloud_portal_registration"]]
        assert_equal(self.els["text success_status"], success_msg_1)
        assert_equal(self.els["text success_status"], success_msg_2)
        
        self.step.genStep("Get the appliance data that user defined by REST URL")
        rest_dict = applianceGet(RestURL.SPPORTAL_CONFIG, 'yes')
        actual_data1 = self.tg.parseSpPortalRest(rest_dict)
        self.step.genInfo("rest_dict === %s." % (rest_dict))
        self.step.genInfo("actual_data1 === %s." % (actual_data1))
        assert_equal(ui_data,actual_data1)
        
        rest_dict = applianceGet(RestURL.SPPORTAL_CONFIG, 'no')
        actual_data2 = self.tg.parseSpPortalRest(rest_dict)
        self.step.genInfo("rest_dict === %s." % (rest_dict))
        self.step.genInfo("actual_data2 === %s." % (actual_data2))
        assert_equal(ui_data,actual_data2)
        
    def tearDown(self):
        try:
            self.step.genStep("Reset the default values to the appliance")
            value_list = [self.drive_data["default_host"][0],self.drive_data["default_port"][0],self.drive_data["acctname"][0], self.drive_data["acctkey"][0],'','']
            self.__setValues(value_list)
            self.tg.applyTemp(self.tgels["link tn_cloud_portal_registration"])
            self.step.genStep("Delete the new template group(%s)." % self.groupname)
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
