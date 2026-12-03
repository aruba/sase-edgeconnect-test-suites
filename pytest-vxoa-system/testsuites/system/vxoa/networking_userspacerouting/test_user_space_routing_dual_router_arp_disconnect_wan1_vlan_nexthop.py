import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_mini,
    pytest.mark.test_user_space_routing_dual_router_arp_disconnect_wan1_vlan_nexthop
]
class TestUserSpaceRoutingDualRouterArpDisconnectWan1VlanNexthop(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-31233: USR-TC-697:Verify Arp table - Dual Router Mode - WAN1, with VLAN side static route, Admin down WAN1 VLAN next hop
    author: yizhang
    """

    def init(self):
        self.sps_name = ['vxa1']
        self.nexthop = self.tb_params['VR3-G2-VLAN-IP']
        self.vrs_name = ['VR3']

    def test_user_space_routing_dual_router_arp_disconnect_wan1_vlan_nexthop(self):
        self.systemVxoaUserSpaceRoutingArpDisconnectTemp()

    def changeDeployment(self):
        self.step.genStep("Add VLAN interface to wan1.")
        self.spsessions[0].execute('no system router rtr3')
        self.spsessions[0].execute('system router rtr3 create interface wan1 both')
        self.spsessions[0].execute('system router rtr3 ip %s /24 nexthop %s vlan %s' % (
        self.tb_params['vxa1-wan1-vlan-ip'], self.nexthop, self.tb_params['vxa1-wan1-vlan-id']))

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        cmds = ["no system router rtr3"] + [x for x in self.sps[0]['init_script'].splitlines() if 'rtr3' in x]
        for cmd in cmds: self.spsessions[0].execute(cmd)
        self.spsessions[0].execute('wr mem')
        self.spsessions[0].execute('reboot')
        time.sleep(180)
        self.spsessions[0] = ApplianceSession(self.sps[0])

    def restore(self):
        self.adminDownVRInterface(self.vrs[0]['vr_sess'], self.nexthop, down=False)
