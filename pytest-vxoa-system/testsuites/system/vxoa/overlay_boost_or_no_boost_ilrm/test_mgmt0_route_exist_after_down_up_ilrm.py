import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.appliancecli import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_ar_testbed,
    pytest.mark.mgmt_route_ilrm,
    pytest.mark.test_mgmt0_route_exist_after_down_up_ilrm
]
class TestMgmt0RouteExistAfterDownUpIlrm(SystemVxoaBoostPerOverlayIlrmTemp, FlowsHelpers, TestCase):
    """
    VXOA-62354: Verify mgmt route exists after down and up in ILRM mode
    author: ytan, lab_user
    """

    def init_sps(self):
        self.spa = "a"
        self.spb = "b"

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.init_sps()
        # Nodes info for both appliances
        self.sps = [dict(ApMgmGlobals.getApplianceByIndex(self.spa))]
        # CLI Sessions for both appliances
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = [None, None]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.skip_errors = True
        self.init()
        self.beyond9100 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0402')))
        if self.beyond9100:
            self.sh_route_cmd = "show management route"
        else:
            self.sh_route_cmd = "show ip route"

    def init(self):
        self.tgs = createSpecificTgInfos(["tga1"], params_match_rule='full')  # This name is from Components section

    def test_mgmt0_route_exist_after_down_up_ilrm(self):
        self.spsessions[0].execute(("ip route " + lab_credentials.get('ip_0118') + " /24 %s mgmt0 50") % self.tb_para['mgmt-gw'])
        output = self.spsessions[0].execute(self.sh_route_cmd)
        assert_true((lab_credentials.get('ip_0118')) in output)
        assert_true("mgmt0" in output)
        self.step.genStep("Login to spa on tga. ")
        self.tgs[0]['tgsess'].execute("sshpass -p admin ssh -o StrictHostKeyChecking=no admin@%s" % self.tb_para["ecva-lan0"], timeout=10)
        self.step.genStep("Shutdown mgmt0.")
        self.tgs[0]['tgsess'].execute("en", timeout=10)
        self.tgs[0]['tgsess'].execute("con t", timeout=10)
        self.tgs[0]['tgsess'].execute("interface mgmt0 shutdown", timeout=10)
        self.tgs[0]['tgsess'].execute("exit", timeout=10)

        self.step.genStep("Check ip table on spa.")
        output = self.tgs[0]['tgsess'].execute(self.sh_route_cmd, timeout=10)
        self.step.genInfo(output)
        assert_false((lab_credentials.get('ip_0118')) in output)

        self.step.genStep("Up mgmt0.")
        self.tgs[0]['tgsess'].execute("en", timeout=10)
        self.tgs[0]['tgsess'].execute("con t", timeout=10)
        self.tgs[0]['tgsess'].execute("no interface mgmt0 shutdown", timeout=10)
        self.tgs[0]['tgsess'].execute("exit", timeout=10)

        self.step.genStep("Check ip table.")
        output = self.tgs[0]['tgsess'].execute(self.sh_route_cmd, timeout=10)
        self.step.genInfo(output)
        assert_true((lab_credentials.get('ip_0118')) in output)
        assert_true("mgmt0" in output)
        self.spsessions[0].close()

        self.spsessions[0] = ApplianceSession(self.sps[0])

    def tearDown_Case(self):
        # self.spsessions[0].execute("no ip route <redacted-ip> /24 <redacted-ip> mgmt0")
        route_json = {"mgmt":[]}
        appliancePostBySp(RestURL.NETWORK_ROUTES, route_json, self.sps[0])

    def tearDown(self):
        try:
            self.tearDown_Case()
            if len(self.tgs) > 0:
                clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
