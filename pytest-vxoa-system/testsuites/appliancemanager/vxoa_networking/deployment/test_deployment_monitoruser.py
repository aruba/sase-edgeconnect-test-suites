import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking,
    pytest.mark.deployment,
    pytest.mark.test_deployment_monitoruser,
    pytest.mark.monitoruser
]
class TestDeploymentMonitorUser(unittest.TestCase):
    """
    sel-723: Verify monitor user can not apply
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login(self.drive_data["monitor_user"][0], self.drive_data["monitor_user"][1]))
        
    def test_DeploymentMonitorUser(self):
        dep = ConfDeployment()
        self.step.genStep("Get original configuration from rest")
        dep_rest = applianceGet(RestURL.DEPLOYMENT)
        orig_rest = dep.parseBridgeRest(dep_rest)
        prefix = "%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        ip = "%s.10/24" % prefix
        nh = "%s.1" % prefix
        ips = [[orig_rest[0][0],[None,None,ip,'',None,None,None,None,nh]]]
        self.step.genStep("Make some changes and apply")
        dep.configBridgeInterfaces(ips)
        dep.configIfShaper([dep_rest['sysConfig']['maxBW']/2, dep_rest['sysConfig']['maxBW']/2])
        dep.be.button(ui_name=dep.el['button def_apply']).click(2)
        self.step.genStep("Verify the warning message is displayed.")
        msg_bar = dep.be.icon(attr=dep.be.el['common_element']['icon global_msg'])
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, dep.be.el['common_element']['text no_permission'])
        self.step.genStep("Verify the changes are not applied")
        assert_equal(orig_rest, dep.parseBridgeRest(applianceGet(RestURL.DEPLOYMENT)))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
