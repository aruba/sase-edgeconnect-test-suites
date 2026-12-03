import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_dual_router_arp_disconnect_wan0_vlan_nexthop
]
class TestIPV6DualRouterArpDisconnectWan0VlanNexthop(SystemVxoaDataIPv6Temp, TestCase):
    """
    VXOA-39089: Verify Arp table - Dual Router Mode - WAN0, with VLAN side static route, Admin down WAN0 VLAN next hop
    author:
    """

    def init(self):
        self.sps_name = ['vxa1']
        self.nexthop = self.tb_params['VR1-G2-VLAN-IP']
        self.vrs_name = ['VR1']
        self.interface = 'eth1'

    def test_ipv6_dual_router_arp_disconnect_wan0_vlan_nexthop(self):
        self.systemVxoaIPv6ArpDisconnectTemp()

    def changeDeployment(self):
        self.step.genStep("Change appliance to dual router mode.")
        self.spsessions[0].execute('no system router rtr3')
        self.spsessions[0].execute('no system router rtr4')
        output = self.spsessions[0].execute('show system')
        assert_true('wan1' not in output)
        assert_true('lan1' not in output)

        self.step.genStep("Add VLAN interface to wan0.")
        self.spsessions[0].execute('system router rtr1 ip %s /64 nexthop %s vlan %s' % (
            self.tb_params['vxa1-wan0-vlan-ip'], self.nexthop, self.tb_params['vxa1-wan0-vlan-id']))

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        cmds = ["no system router rtr1"] + [x for x in self.sps[0]['init_script'].splitlines() if 'rtr1' in x or 'rtr3' in x or 'rtr4' in x]
        for cmd in cmds: self.spsessions[0].execute(cmd)
        self.spsessions[0].execute('reboot')
        time.sleep(180)
        self.spsessions[0] = ApplianceSession(self.sps[0])

    def restore(self):
        self.adminDownVRInterface(self.vrs[0]['vr_sess'], self.nexthop, down=False)

    def adminDownVRInterface(self, vr_session, nexthop, down=True):
        """
        Admin down or bring up interface on VR(vyos).
        :param vr_session:
        :param nexthop: interface IP
        :param down: True: admin down; False: bring up
        :return:
        """
        self.step.genStep("Admin down interface with IP %s: %s." % (nexthop, down))
        action = "set" if down else "delete"
        cmd = "%s interfaces ethernet %s vif %s disable" % (action, self.interface, self.tb_params['vxa1-wan0-vlan-id'])
        vr_session.execute("configure")
        vr_session.execute(cmd)
        vr_session.execute("commit")
        vr_session.execute("save")
        vr_session.execute("exit")
        self.step.genInfo(vr_session.execute("show interfaces"))