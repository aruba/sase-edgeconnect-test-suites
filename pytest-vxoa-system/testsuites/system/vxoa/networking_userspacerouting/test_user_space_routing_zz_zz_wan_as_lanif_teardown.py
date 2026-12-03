import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_mini,
    pytest.mark.networking_userspacerouting_common,
    pytest.mark.test_user_space_routing_zz_zz_wan_as_lanif_teardown
]
class TestUserSpaceRoutingZzZzWanAsLanifTeardown(TestCase):
    """
    Restore for wan interfaces as lanif, change mac addresses, change deployment.

    author: yizhang
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.sp = ApMgmGlobals.getApplianceByIndex('vxc1')
        self.spsession = ApplianceSession(self.sp)
        self.mac_addr_cmd = [x for x in self.sp['init_script'].splitlines() if 'mac address' in x]
        self.deployment_cmd = [x for x in self.sp['init_script'].splitlines() if 'system rout' in x]

    def test_user_space_routing_zz_zz_wan_as_lanif_teardown(self):
        self.step.genStep("Re-allocate mac addresses for interfaces.")
        self.spsession.execute("no interface lan0 mac address")
        self.spsession.execute("no interface lan1 mac address")
        self.spsession.execute("no interface wan0 mac address")
        self.spsession.execute("no interface wan1 mac address")
        for cmd in self.mac_addr_cmd:
            self.spsession.execute(cmd)

        self.step.genStep("Change deployment.")
        self.spsession.execute("no system router rtr1")
        self.spsession.execute("no system router rtr2")
        self.spsession.execute("no system router rtr3")
        self.spsession.execute("no system router rtr4")
        for cmd in self.deployment_cmd:
            self.spsession.execute(cmd)

        self.step.genStep("Save changes and reboot.")
        self.spsession.execute("write memory")
        self.spsession.execute("reboot")
        session.waitForAppliancesToReboot([self.spsession])
        self.step.genInfo("Sleep 20 seconds.")
        time.sleep(20)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.spsession.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)