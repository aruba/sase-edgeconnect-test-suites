import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_zscaler,
    pytest.mark.datapath_3rdpartyipsec_mini,
    pytest.mark.test_3rdpartyipsec_zscaler_3rd_party_tunnel_sp_tunnel_on_wan1
]
class Test3rdPartyIpsecZscaler3rdPartyTunnelSpTunnelOnWan1(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-42522: Configure 3rd Party IPSec & appliance-to-appliance IPSec using same interface.

    author: yizhang
    """
    def init(self):
        self.ike_identifier_type = self.ike_identifier_type_data[1] #address
        self.ike_identifier = self.public_ip[1]
        self.ipsec_encryption = self.ipsec_encryption_data[0]  # null
        self.route_priority = '10'
        self.route_internet_flow = ''

    def configureRoutePolicy(self, tunnel):
        deleteRoutePolicies(self.spsessions[0])
        self.spsessions[0].execute("route-map map1 10 match protocol ip any any")
        self.spsessions[0].execute("route-map map1 10 set tunnel %s" % tunnel)

    def sendFlows(self):
        self.step.genStep("Send icmp traffic to %s." % self.tb_params['TG2-eth1'])
        self.tg['tgsess'].execute("nohup ping %s &" % self.tb_params['TG2-eth1'])
        self.step.genInfo("Sleep 3 seconds.")
        time.sleep(3)

    def test_3rdpartyipsec_zscaler_3rd_party_tunnel_sp_tunnel_on_wan1(self):
        self.step.genStep("Create 3rd party IPSec tunnel on ECV1 wan1, verify it's UP.")
        self.pt_tunnel = self.drive_data['pt_tunnel'][:1]
        self.port = "0"
        self.ike_identifier_remote = [""]

        # Local side, create Passthrough IPSec tunnels between appliances
        self.local_ip = [self.tb_params['ecv1-wan1-ip']]
        self.remote_ip = [self.tb_params['ecv2-wan0-ip']]
        self.createPtTunnel()

        # Remote side, create Passthrough IPSec tunnels between appliances
        #if self.ike_version == '2':
        self.ike_identifier = [""]
        self.ike_identifier_remote = [self.public_ip[1]]
        self.local_ip = [self.tb_params['ecv2-wan0-ip']]
        self.remote_ip = [self.tb_params['ecv1-wan1-ip']]
        self.sps = [ApMgmGlobals.getApplianceByIndex('2')]
        list(map(lambda x: x.close(), self.spsessions))
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.createPtTunnel()

        self.sps = [ApMgmGlobals.getApplianceByIndex('1'), ApMgmGlobals.getApplianceByIndex('2')]
        list(map(lambda x: x.close(), self.spsessions))
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.verifyTunnelUp()

        sp_tunnel_alias = "to_%s_INET1-INET1" % self.sps[1]['name']
        sp_tunnel_cli_data = self.spsessions[0].execute("show tunnel %s summary" % sp_tunnel_alias)
        sp_tunnel = re.findall(r'tunnel_\S+', sp_tunnel_cli_data)[0]
        self.step.genStep("Verify SP tunnel %s is UP." % sp_tunnel)
        assert_true(self.tun_cli.verifyTunnelUp(self.spsessions[0], sp_tunnel))

        self.step.genStep("Verify flow could go over 3rd party IPSec tunnel.")
        self.configureRoutePolicy(self.pt_tunnel[0])
        self.sendFlows()
        self.route_wan_routing = self.pt_tunnel[0]
        times = 0
        while self.verifyFlowDetail() is False and times < 6:
            self.abortFlows()
            self.sendFlows()
            times += 1
        assert_true(times < 6)
        self.abortFlows()

        self.step.genStep("Verify flow could go over SP tunnel.")
        self.configureRoutePolicy(sp_tunnel)
        self.sendFlows()
        self.route_wan_routing = sp_tunnel_alias
        times = 0
        while self.verifyFlowDetail() is False and times < 6:
            self.abortFlows()
            self.sendFlows()
            times += 1
        assert_true(times < 6)
        self.abortFlows()

    def restore(self):
        deleteRoutePolicies(self.spsessions[0])
