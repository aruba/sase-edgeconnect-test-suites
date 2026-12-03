import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr_core,
    pytest.mark.networking_userspacerouting,
    pytest.mark.test_user_space_routing_core_bridge_functionality_tagged_vlan_bvi0_untagged_vlan_bvi1
]
class TestUserSpaceRoutingCoreBridgeFunctionalityTaggedVlanBvi0UntaggedVlanBvi1(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-43379: Bridge, configure tagged vlan only on bvi0 & untagged vlan on bvi1; verify functionality.
    author: yizhang
    """

    def init(self):
        self.sps_name = ['b1']

    def test_user_space_routing_core_bridge_functionality_tagged_vlan_bvi0_untagged_vlan_bvi1(self):
        self.changeDeployment()
        self.step.genStep("Verify appliance inserts default routes appropriately for tagged/untagged vlans interfaces.")
        self.verifySubnetUP('default', self.tb_params['VR8-G2-VLAN-IP'])
        self.verifySubnetUP('default', self.tb_params['VR9-G2'])

    def changeDeployment(self):
        interfaces = [[[self.tb_params['vxb1-bvi0-vlan-ip'], self.tb_params['vxb1-bvi0-vlan-id'], self.tb_params['VR8-G2-VLAN-IP']]],
                      [[self.tb_params['vxb1-bvi1-ip'], "", self.tb_params['VR9-G2']]]]
        postDeploymentByRestURL("bridge", interfaces, 24, self.sps[0])
        self.spsessions = [ApplianceSession(x) for x in self.sps]

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        interfaces = [[[self.tb_params['vxb1-bvi0-ip'], "", self.tb_params['VR8-G2']]],
                      [[self.tb_params['vxb1-bvi1-ip'], "", self.tb_params['VR9-G2']]]]
        postDeploymentByRestURL("bridge", interfaces, 24, self.sps[0])
        self.spsessions = [ApplianceSession(x) for x in self.sps]
