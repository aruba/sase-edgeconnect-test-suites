import pytest
import time

from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_cgnat,
    pytest.mark.test_tc01_cgnat_behind_nat
]
class TestCGNATBehindNAT(SystemVxoaCGNATTemp, TestCase):
    """
    VXOA-61586: Testcase to Verify no duplicate IP alarm is thrown, with behind NAT configured for all wan interfaces.
    features: CGNAT
    author: rbaranwal
    Steps:
    1. Enable behind NAT for appliance wan interfaces(with overlay applied in setup).
    2. Verify Tunnels are up
    3. Verify no duplicate ip alarm is seen
    4. flap wan0 interface on appliance and verify tunnels come back up and no duplicate ip alarm is seen
    5. 4. reboot appliance and verify tunnels come back up and no duplicate ip alarm is seen
    """

    def test_tc01_cgnat_behind_nat(self):
        self.update_deployment_profile(sp=self.sps[1], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=["auto"])
        self.update_deployment_profile(sp=self.sps[2], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=["auto"])
        self.update_deployment_profile(sp=self.sps[3], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=["auto"])
        assert_true(self.verifyTunnels())
        time.sleep(60)
        assert_false(self.verifyAlarms(), "Alarm Interfaces with duplicate IP exists")

        cmd = "interface %s shutdown" % self.dep_interfaces[0]
        self.spsession[self.sps[1]['name']].execute(cmd)
        time.sleep(60)
        cmd = "no interface %s shutdown" % self.dep_interfaces[0]
        self.spsession[self.sps[1]['name']].execute(cmd)

        assert_true(self.verifyTunnels())
        time.sleep(60)
        assert_false(self.verifyAlarms(), "Alarm Interfaces with duplicate IP exists")

        self.reboot(self.spsession[self.sps[1]['name']])
        time.sleep(90)
        self.spsessions=[]
        for sp in self.sps:
            app_sess = ApplianceSession(sp)
            self.spsessions.append(app_sess)
            self.spsession[sp['name']] = app_sess

        assert_true(self.verifyTunnels())
        time.sleep(60)
        assert_false(self.verifyAlarms(), "Alarm Interfaces with duplicate IP exists")

    def tearDown(self):
        self.update_deployment_profile(sp=self.sps[1], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=[None])
        self.update_deployment_profile(sp=self.sps[2], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=[None])
        self.update_deployment_profile(sp=self.sps[3], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=[None])
