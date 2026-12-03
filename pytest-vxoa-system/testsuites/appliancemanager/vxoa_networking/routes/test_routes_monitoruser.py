import pytest
from api.common.apmgm_dependency import *
import re

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.test_conf_routes_monitoruser,
    pytest.mark.monitoruser
]
class TestIpRouteMonitorUser(unittest.TestCase):
    """
    Verify monitor user can not do any operation in Configuration-Routes page
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login(self.drive_data["monitoruser"][0], self.drive_data["monitoruser"][1]))
    
    def test_IpRouteMonitorUser(self):
        self.page = ConfRoutes()
        self.step.genStep("Add a new entry.")
        self.page.be.button(ui_name=self.page.el["button mgmt_add_new_route"]).click(1)
        mgmt_subnet_ip = "%s.%s.%s.0" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        mgmt_nexthop = "%s.%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255),random.randint(0,255))
        self.entry_val_orig = {self.page.el['table hdr_mgmt_subnet']: [mgmt_subnet_ip,'24'],
                               self.page.el['table hdr_mgmt_nexthop']: mgmt_nexthop}
        self.page.mgmt_tb.set(value=self.entry_val_orig)
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(1)
        self.step.genStep("Verify the prompt message: '%s'." % self.page.be.el['common_element']['text no_permission'])
        save_text = self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg']).text
        assert_equal(self.page.be.el['common_element']['text no_permission'], save_text)
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
