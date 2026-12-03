import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6
]
class TestIPV6SingleInlineRouterArpDisconnectWan0VLanNexthopAdditionalWanSideStaticRouteWithVLan(SystemVxoaDataIPv6Temp, TestCase):
    """
    vxoa-39116: Verify Arp table - Single Inline Router Mode - Additional Wan Side Static route with VLAN,
               Down VLAN interface-IPv6
    author: Roxanne
    """

    def init(self):
        self.sps_name = ['vxc1']
        self.nexthop = self.tb_params['VR26-G2-VLAN-IP']
        self.wan_nh = self.tb_params['VR14-G2-VLAN-IP']
        self.lan_nh = self.tb_params['VR17-G1-VLAN-IP']
        self.interface = 'eth1'
        self.vrs_name = ['VR26']

    def test_ipv6_single_inline_router_arp_disconnect_wan0_vlan_nexthop_additional_wanside_static_route_with_vlan(self):
        self.systemVxoaIPv6ArpDisconnectTemp()

    def changeDeployment(self):
        self.step.genStep("Change to single inline router mode.")
        self.spsessions[0].execute('no system router rtr2')
        self.spsessions[0].execute('no system router rtr4')
        output = self.spsessions[0].execute('show system')
        assert_true('lan1' not in output)
        assert_true('wan1' not in output)

        self.step.genStep("Add VLAN interfaces lan0.x and wan0.x.")
        self.spsessions[0].execute('system router rtr1 ip %s /64 nexthop %s vlan %s' %
                                   (self.tb_params['vxc1-lan0-vlan-ip'], self.lan_nh,
                                    self.tb_params['vxc1-lan0-vlan-id']))
        self.spsessions[0].execute('system router rtr3 ip %s /64 nexthop %s vlan %s' %
                                   (self.tb_params['vxc1-wan0-vlan-ip'], self.nexthop,
                                    self.tb_params['vxc1-wan0-vlan-id-add']))
        time.sleep(10)

    def restore(self):
        self.adminDownVRInterface(self.vrs[0]['vr_sess'], self.nexthop, down=False)

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        cmds = ["no system router rtr1", "no system router rtr3"] + [x for x in self.sps[0]['init_script'].splitlines() if 'rtr' in x]
        for cmd in cmds: self.spsessions[0].execute(cmd)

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
        cmd = "%s interfaces ethernet %s vif %s disable" % (action, self.interface, self.tb_params['vxc1-wan0-vlan-id-add'])
        vr_session.execute("configure")
        vr_session.execute(cmd)
        vr_session.execute("commit")
        vr_session.execute("save")
        vr_session.execute("exit")
        self.step.genInfo(vr_session.execute("show interfaces"))