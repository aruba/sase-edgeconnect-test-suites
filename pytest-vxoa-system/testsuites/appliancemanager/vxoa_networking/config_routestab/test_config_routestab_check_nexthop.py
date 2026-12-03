import pytest
from api.common.apmgm_dependency import *
import re

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.config_routestab,
    pytest.mark.test_config_routestab_check_nexthop
]
class TestConfigRoutesTabCheckNexthop(unittest.TestCase):
    """
    Vxoa-41779: Check nexthop tunnels
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_config_routestab_check_nexthop(self):
        self.page = ConfRoutesTab()
        rest_data = applianceGet(RestURL.NEXTHOP,other_app = 'no')
        self.step.genStep("get the nexthop data")
        self.step.genInfo("rest data:%s"% rest_data)
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        wan0_set = self.tb_para['WANEM_DPIP1']
        self.step.genInfo("get wan0_set data:%s"% wan0_set)
        result_eth0 = [x for x in rest_data if x['nhop_ifname'] == 'bvi0']
        self.step.genInfo("get result_eth0 data:%s"% result_eth0)
        assert_equal(result_eth0[0]['nhop_ip'],wan0_set)
        
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_search'], section=self.page.be.icon(attr=self.page.el['icon search'],ignore_hidden=True)).set(wan0_set)
        ui_data = self.page.tb.data(columns=[self.page.el['table next_hop']],included=True)
        assert_true([wan0_set] in ui_data)

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
