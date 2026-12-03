import pytest
from api.common.apmgm_dependency import *
import random

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.EcorgCloudPortal,
    pytest.mark.test_admin_cloud_portal_apply_setting
]
class TestcloudportalApplySetting(unittest.TestCase):
    """
    save a new setting and use the rest api to check setting is effective
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.acp = AdminCloudPortal()
        self.original_data = []  
        
    def test_admin_cloud_portal_apply_setting(self):
        btn_apply = self.acp.be.button(ui_name=self.acp.el['button def_apply'])
        btn_cancel = self.acp.be.button(ui_name=self.acp.el['button def_cancel'])
        self.portvalue = random.randint(1,65535)
        
        self.step.genStep("Get the original settings with REST API")
        self.original_data = applianceGet(RestURL.SPPORTAL_CONFIG)
        
        self.step.genStep("enter a new data into host")
        self.acp.be.inputbox(ui_name=self.acp.el['inputbox def_host']).set(genRandomChar('alphabet', 10))
        self.acp.be.inputbox(ui_name=self.acp.el['inputbox def_port'],num=2).set(self.portvalue)
        assert_true(btn_apply.is_enabled())
        assert_true(btn_cancel.is_enabled())
        
        btn_cancel.click(5)
        self.chdata = self.acp.be.inputbox(ui_name=self.acp.el['inputbox def_host']).value
        self.ptdata = self.acp.be.inputbox(ui_name=self.acp.el['inputbox def_port'],num=2).value
        assert_equal(self.chdata,self.original_data['host'])
        assert_equal(self.ptdata,str(self.original_data['port']))
        assert_false(btn_apply.is_enabled())
        assert_false(btn_cancel.is_enabled())
        
        self.step.genStep("configure a new hostname")
        self.acp.be.inputbox(ui_name=self.acp.el['inputbox def_host']).set(genRandomChar('alphabet', 10))
        self.acp.be.inputbox(ui_name=self.acp.el['inputbox def_port'],num=2).set(self.portvalue)
        btn_apply.click(10)
        time.sleep(10)
        assert_true(self.acp.be.icon(attr=self.acp.el['icon port'],ignore_hidden=True,num=1).is_displayed())
        assert_equal('Unreachable',self.acp.be.icon(attr=self.acp.el['icon fail_port'],ignore_hidden=True,num=1,section=self.acp.be.text(ui_name=self.acp.el['text def_portal'])).text)
       
        self.newhost_data = applianceGet(RestURL.SPPORTAL_CONFIG)
        self.step.genStep("get data:%s" % self.newhost_data)
        self.chdata = self.acp.be.inputbox(ui_name=self.acp.el['inputbox def_host']).value
        self.ptdata = self.acp.be.inputbox(ui_name=self.acp.el['inputbox def_port'],num=2).value
        assert_equal(self.chdata,(self.newhost_data['host']))
        assert_equal(self.ptdata,str(self.newhost_data['port']))
        assert_false(btn_apply.is_enabled())
        assert_false(btn_cancel.is_enabled())
        
    def tearDown(self):
        try:
            self.step.genStep("restore back to sliverpeak host name and click apply")
            self.acp.be.inputbox(ui_name=self.acp.el['inputbox def_host']).set(self.drive_data["host"][0])
            self.acp.be.inputbox(ui_name=self.acp.el['inputbox def_port'],num=2).set(self.drive_data["port"][0])
            self.acp.be.button(ui_name=self.acp.el['button def_apply']).click(5)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
