import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_cgnat,
    pytest.mark.test_tc12_cgnat_behind_nat_remove_labels
]
class TestCGNATRemoveLabels(SystemVxoaCGNATTemp, TestCase):
    """
    VXOA-61593: Testcase to Verify Add and remove interface labels
                and verify that tunnels are not built and there is no duplicate alarm
    features: CGNAT
    author: rbaranwal
    Steps:
    1. Enable behind NAT for appliance wan interfaces(with overlay applied in setup).
    2. Verify Tunnels are up
    3. Verify no duplicate ip alarm is seen
    4. Remove labels for wan interfaces for all the appliances
    5. Verify no duplicate ip alarm is seen
    6. Restore labels on all the appliances wan interfaces
    7. Verify Tunnels are up
    8. Verify no duplicate ip alarm is seen
    """

    def test_tc12_cgnat_behind_nat_remove_labels(self):
        self.update_deployment_profile(sp=self.sps[1], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=['auto'])
        self.update_deployment_profile(sp=self.sps[2], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=['auto'])
        self.update_deployment_profile(sp=self.sps[3], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=['auto'])

        assert_true(self.verifyTunnels())
        time.sleep(60)
        assert_false(self.verifyAlarms(), "Alarm Interfaces with duplicate IP exists")

        # Remove labels from all the appliances wan interfaces
        self.update_deployment_profile(sp=self.sps[1], all_update=False, label_update=True,
                                       interfaces=[self.dep_interfaces[0]], labels=['NoLabel'])
        self.update_deployment_profile(sp=self.sps[2], all_update=False, label_update=True,
                                       interfaces=[self.dep_interfaces[0]], labels=['NoLabel'])
        self.update_deployment_profile(sp=self.sps[3], all_update=False, label_update=True,
                                       interfaces=[self.dep_interfaces[0]], labels=['NoLabel'])

        time.sleep(60)
        assert_false(self.verifyAlarms(), "Alarm Interfaces with duplicate IP exists")

        self.update_deployment_profile(sp=self.sps[1], all_update=False, label_update=True,
                                       interfaces=[self.dep_interfaces[0]],
                                       labels=[self.drive_data['all_wan_labels'][0]])
        self.update_deployment_profile(sp=self.sps[2], all_update=False, label_update=True,
                                       interfaces=[self.dep_interfaces[0]],
                                       labels=[self.drive_data['all_wan_labels'][0]])
        self.update_deployment_profile(sp=self.sps[3], all_update=False, label_update=True,
                                       interfaces=[self.dep_interfaces[0]],
                                       labels=[self.drive_data['all_wan_labels'][0]])

        # verify tunnels are created
        time.sleep(60)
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
