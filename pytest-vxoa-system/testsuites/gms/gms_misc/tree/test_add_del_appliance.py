import pytest
from api.common.gms_dependency import *
import random

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_misc,
    pytest.mark.tree,
    pytest.mark.test_add_del_appliance,
    pytest.mark.skip()
]
class TestTreeAddDeleteAppliance(unittest.TestCase):
    """
    Verify the function of "Add Appliance" and "Delete" in context menu work properly.
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.app_ip = self.drive_data["appliance_info"][0]
        self.app_user = self.drive_data["appliance_info"][1]
        self.app_pwd = self.drive_data["appliance_info"][2]
        self.tree = DynaTree()
        self.apps = self.tree.getAppliances()
        for app in self.apps:
            if self.app_ip in app:
                self.tree.deleteAppliance(app)

    def test_treeAddDeleteAppliance(self):
        group = self.tree.getParent(self.apps[0])
        role = self.drive_data["appliance_role"][random.randint(0,2)]
        protocol = self.drive_data["appliance_protocol"][random.randint(0,2)]
        self.step.genStep("Add appliance %s with role %s and protocol %s" % (self.app_ip, role, protocol))
        appliance = {"ipname":self.app_ip, "role":role, "username":self.app_user, "password": self.app_pwd, "protocol": protocol}
        assert_true(self.tree.addAppliance(appliance, group))
        app_name = "%s (Unknown)" % self.app_ip
        self.step.genStep("Verify appliance %s is present" % app_name)
        assert_true(self.tree.isNodePresent(app_name))
        self.step.genStep("Verify the parent node of appliance %s" % app_name)
        assert_equal(self.tree.getParent(app_name), group)
        
        self.step.genStep("Delete appliance %s" % app_name)
        assert_true(self.tree.deleteAppliance(app_name))
        self.step.genStep("Verify appliance %s is not present" % app_name)
        assert_false(self.tree.isNodePresent(app_name))
        
    def tearDown(self):
        try:
            for app in self.tree.getAppliances():
                if self.app_ip in app:
                    self.tree.deleteAppliance(app)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
