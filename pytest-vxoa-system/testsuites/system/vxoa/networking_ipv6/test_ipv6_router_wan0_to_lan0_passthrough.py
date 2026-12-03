import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_router_wan0_to_lan0_passthrough
]
class TestIPV6RouterWan0toLan0Passthrough(SystemVxoaDataIPv6Temp,TestCase):
    """
    vxoa-39066: Router Mode - WAN0 to LAN0 - Pass-Through - IPv6
    author: Roxanne
    """

    def init(self):
        self.sps_name = ['vxa1']
        self.tgs_name = ['tga1', 'tgc1']
        self.vrs_name = ['VR1']
        self.wan_ips = [self.tb_params['vxa1-wan0-ip']]
        self.wan_nh = self.tb_params['VR1-G2']
        self.def_tunnel = 'nexthop_%s_wan0' % self.wan_nh
        self.cus_tunnel = genRandomChar('alphabet', 8)
        self.def_wan_routing = '%s (%s)' % (self.pass_through, self.def_tunnel)
        self.cus_wan_routing = '%s (%s)' % (self.cus_tunnel, self.def_tunnel)
        self.def_lan_routing = ''
        self.lan_sub = re.findall(r'.*::', self.tb_params['tgc1-eth1'])[0]

    def test_ipv6_router_wan0_to_lan0_passthrough(self):
        self.systemVxoaIPv6PassthroughTemp()

    def changeDeployment(self):
        self.step.genStep("Change appliance to single router mode.")
        self.spsessions[0].execute('no system router rtr2')
        self.spsessions[0].execute('no system router rtr3')
        self.spsessions[0].execute('no system router rtr4')
        output = self.spsessions[0].execute('show system')
        assert_true('lan0' not in output)
        assert_true('wan1' not in output)
        assert_true('lan1' not in output)

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        cmds = [x for x in self.sps[0]['init_script'].splitlines() if 'rtr2' in x or 'rtr3' in x or 'rtr4' in x]
        for cmd in cmds: self.spsessions[0].execute(cmd)

    def before(self):
        self.step.genStep("Configure %s default router." % self.vrs_name[0])
        self.confVrRoute(self.vrs[0]['vr_sess'], self.lan_sub + "/64", self.tb_params['vxa1-wan0-ip'], 'set')

    def restore(self):
        self.step.genStep("Configure %s default router." % self.vrs_name[0])
        self.confVrRoute(self.vrs[0]['vr_sess'], self.lan_sub + "/64", None, 'delete')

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