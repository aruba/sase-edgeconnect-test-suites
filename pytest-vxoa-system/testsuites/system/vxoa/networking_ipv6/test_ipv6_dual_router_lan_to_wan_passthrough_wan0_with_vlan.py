import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_dual_router_lan_to_wan_passthrough_wan0_with_vlan
]
class TestIPV6RouterLantoWanPassthroughWAN0WithVlan(SystemVxoaDataIPv6Temp,TestCase):
    """
    vxoa-38613: Dual Router Mode - WAN0, with Vlan, Passthrough LAN to WAN - IPv6
    author: Roxanne
    """

    def init(self):
        self.sps_name = ['vxa1']
        self.tgs_name = ['tga2', 'tga1']
        self.vrs_name = ['VR1', 'VR2']
        self.wan_nh = self.tb_params['VR1-G2-VLAN-IP']
        self.lan_nh = self.tb_params['VR2-G2']
        self.wan_ips = [self.tb_params['vxa1-wan0-vlan-ip']]
        self.def_tunnel = 'nexthop_%s_lan0' % self.lan_nh
        self.cus_tunnel = genRandomChar('alphabet', 8)
        self.def_wan_routing = '%s (%s)' % (self.pass_through, self.def_tunnel)
        self.cus_wan_routing = '%s (nexthop_%s_wan0.%s)' % (self.cus_tunnel, self.wan_nh, self.tb_params['vxa1-wan0-vlan-id'])
        self.def_lan_routing = ''
        self.lan_sub = re.findall(r'.*::', self.tb_params['tga2-eth1'])[0]
        self.wan_sub = re.findall(r'.*::', self.tb_params['tga1-eth1'])[0]

    def test_ipv6_dual_router_lan_to_wan_passthrough_wan0_with_vlan(self):
        self.systemVxoaIPv6PassthroughTemp()

    def addSubnets(self):
        self.step.genStep("Add subnets.")
        self.spsessions[0].execute("subnet %s/64 nexthop %s" % (self.lan_sub, self.lan_nh))  # LAN side route
        self.spsessions[0].execute("subnet %s/64 nexthop %s" % (self.wan_sub, self.wan_nh))  # WAN side route

    def changeDeployment(self):
        self.step.genStep("Change appliance to dual router mode.")
        self.spsessions[0].execute('no system router rtr3')
        self.spsessions[0].execute('no system router rtr4')
        output = self.spsessions[0].execute('show system')
        assert_true('wan1' not in output)
        assert_true('lan1' not in output)

        self.step.genStep("Add VLAN interface to wan0.")
        self.spsessions[0].execute('system router rtr1 ip %s /64 nexthop %s vlan %s' % (
            self.tb_params['vxa1-wan0-vlan-ip'], self.wan_nh, self.tb_params['vxa1-wan0-vlan-id']))

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        cmds = ["no system router rtr1"] + [x for x in self.sps[0]['init_script'].splitlines() if 'rtr1' in x or 'rtr3' in x or 'rtr4' in x]
        for cmd in cmds: self.spsessions[0].execute(cmd)
        self.spsessions[0].execute('reboot')
        time.sleep(180)
        self.spsessions[0] = ApplianceSession(self.sps[0])

    def before(self):
        self.step.genStep("Configure %s default router." % self.vrs_name[0])
        self.confVrRoute(self.vrs[0]['vr_sess'], self.lan_sub + "/64", self.tb_params['vxa1-wan0-vlan-ip'], 'set')
        self.step.genStep("Configure %s default router." % self.vrs_name[1])
        self.confVrRoute(self.vrs[1]['vr_sess'], self.wan_sub + "/64", self.tb_params['vxa1-lan0-ip'], 'set')

    def restore(self):
        self.step.genStep("Configure %s default router." % self.vrs_name[0])
        self.confVrRoute(self.vrs[0]['vr_sess'], self.lan_sub + "/64", None, 'delete')
        self.step.genStep("Configure %s default router." % self.vrs_name[1])
        self.confVrRoute(self.vrs[1]['vr_sess'], self.wan_sub + "/64", None, 'delete')

    def confVrRoute(self, vr_session, dst_ip, nexthop, action):
        self.step.genStep("Configure vr route nexthop with ip %s." % nexthop)
        if action == 'set':
            cmd = "%s protocols static route6 %s next-hop %s " % (action, dst_ip, nexthop)
        elif action == 'delete':
            cmd = "%s protocols static route6 %s" % (action, dst_ip)
        vr_session.execute("configure")
        self.step.genInfo(vr_session.execute(cmd))
        self.step.genInfo(vr_session.execute("commit"))
        self.step.genInfo(vr_session.execute("save"))
        self.step.genInfo(vr_session.execute("show protocols static route6"))
        vr_session.execute("exit")