import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.datapath_3rdpartyipsec_mini,
    pytest.mark.test_3rdpartyipsec_paloalto_with_remote_appliance,
    pytest.mark.skip()
]
class Test3rdPartyIpsecPaloaltoWithRemoteAppliance(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-46602: Configure Passthru-IPSec tunnels between two SP appliances, and verify traffic flows over this tunnel.

    Disabled Palo Alto testcases from 3rd party IPsec jobs till we get license renewed
     author: yizhang
    """
    def init(self):
        self.ike_preshared_key = self.preshared_key #<redacted>
        self.ike_auth = self.ike_auth_data[0] #sha1
        self.ike_encryption = self.ike_encryption_data[0] #aes128
        self.ike_dh = self.ike_dh_data[1] #14
        self.ike_lifetime = self.ike_lifetime_data[1] #60
        self.ike_identifier_type = self.ike_identifier_type_data[1] #address
        self.ike_identifier = self.public_ip[0] #<redacted-ip>
        self.ike_mode = self.ike_mode_data[1] #main
        self.ipsec_auth = self.ipsec_auth_data[0] #sha1
        self.ipsec_encryption = self.ipsec_encryption_data[3] #aes128
        self.ipsec_pfs_enable = True
        self.ipsec_pfs = self.ipsec_pfs_data[0] #14
        self.ipsec_lifetime = self.ipsec_lifetime_data[1] #60
        self.ipsec_lifebytes = self.ipsec_lifebytes_data[1] #50

        self.tg_remote = createSpecificTgInfos(['TG2'], 'full')[0]

    def test_3rdpartyipsec_paloalto_with_remote_appliance(self):
        self.pt_tunnel = self.drive_data['pt_tunnel'][:1]
        self.port = "0"
        self.ike_identifier_remote = [""]

        #Local side, create Passthrough IPSec tunnels between appliances
        self.local_ip = [self.tb_params['ecv1-wan1-ip']]
        self.remote_ip = [self.tb_params['ecv2-wan0-ip']]
        self.createPtTunnel()

        #Remote side, create Passthrough IPSec tunnels between appliances
        if self.ike_version == '2':
            self.ike_identifier = [""]
            self.ike_identifier_remote = [self.public_ip[0]] #<redacted-ip>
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

        self.createRoutePolicy()
        self.route_internet_flow = None
        self.route_priority = '10'
        self.route_wan_routing = self.pt_tunnel[0]
        self.route_lan_routing = 'lan0'
        self.runFlowTest()

    def createRoutePolicy(self):
        self.spsessions[0].execute("route-map map1 10 match protocol ip any any")
        self.spsessions[0].execute("route-map map1 10 set tunnel %s if-down pass-through" % self.pt_tunnel[0])
        self.spsessions[1].execute("route-map map1 10 match protocol ip any any")
        self.spsessions[1].execute("route-map map1 10 set tunnel %s if-down pass-through" % self.pt_tunnel[0])

    def sendFlows(self):
        self.step.genStep("Send ping traffic to remote tg.")
        self.tg['tgsess'].execute("nohup ping %s &" % self.tg_remote['datapath_ip'])
        self.step.genInfo("Sleep 3 seconds.")
        time.sleep(3)

    def restore(self):
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
        clearAllTgInfos([self.tg_remote])