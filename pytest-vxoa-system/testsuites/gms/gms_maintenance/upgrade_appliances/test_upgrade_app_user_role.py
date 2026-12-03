import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.upgradeappliances,
    pytest.mark.test_upgrade_app_user_role,
    pytest.mark.userrole
]
class TestUpgradeAppUserRole(unittest.TestCase):
    """
    Verify user role works properly -- Upgrade Appliance Software
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.menu = Menu()
        self.ua = UpgradeAppliances()
        self.init_el = self.ua.be.el['initialization']
        self.common_el = self.ua.be.el['common_element']
        self.app = ApMgmGlobals.getAppliance()
        self.test_app = "%s (%s)" % (self.app["mgmt_addr"],self.app["name"].upper())
        self.tree = DynaTree()
        
    def __verify(self, user):
        assert_true(Login().login(user,user))
        time.sleep(3)
        self.tree.select(self.test_app)
        time.sleep(1)
        self.menu.open(self.menu.el['link administration'],self.menu.el['link mtn_upgrade_app'])
        
        if user == self.init_el['text mgmt_user']:
            self.step.genStep("Verify the new image(%s) is in the '%s' table." % (self.latest_image,self.ua.el['section vxoa_image_table']))
            assert_true([self.latest_image] in self.ua.tb.data(columns=self.ua.el['table img_name']))
            self.ua.be.inputbox(ui_name = self.ua.el['inputbox search'],section = self.ua.be.icon(attr=self.ua.el['icon imageoption'])).set(self.latest_image)
            self.ua.tb.delete(row=self.latest_image)
            self.ua.be.button(ui_name=self.ua.el['button del_confirm_yes']).click(1)
            self.step.genStep("Verify that the '%s' user can delete the image." % self.ua.be.el['gms_user_management']['text role_net_mgmt'])
            self.ua.be.button(ui_name=self.ua.el['button close']).click(1)
            self.menu.open(self.menu.el['link administration'],self.menu.el['link mtn_upgrade_app'])
            time.sleep(5)
            self.ua.be.inputbox(ui_name = self.ua.el['inputbox search'],section = self.ua.be.icon(attr=self.ua.el['icon imageoption'])).set('')
            assert_true([self.latest_image] not in self.ua.tb.data(columns=self.ua.el['table img_name']))
            self.ua.be.button(ui_name=self.ua.el['button close']).click(1)
        else:
            self.step.genStep("Verify that the '%s' user can not save settings." % self.ua.be.el['gms_user_management']['text role_net_mon'])
            assert_true(self.ua.be.text(ui_name=self.common_el['text no_permission_dialog']).is_displayed())
            self.ua.be.button(ui_name=self.ua.el['button close']).click(1)
            Logout().logout()
            
    def test_upgradeAppUserRole(self):
        self.step.genStep("copy the lastest appliance image from image-server to GMS.")
        latestimage = self.ua.get_latest_image()
        self.latest_image = 'image-%s.img' % latestimage
        
        self.step.genStep("Login GMS via '%s' user." % self.ua.be.el['gms_user_management']['text role_net_mon'])
        self.__verify(self.init_el['text mon_user'])
        
        self.step.genStep("Login GMS via '%s' user." % self.ua.be.el['gms_user_management']['text role_net_mgmt'])
        self.__verify(self.init_el['text mgmt_user'])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
