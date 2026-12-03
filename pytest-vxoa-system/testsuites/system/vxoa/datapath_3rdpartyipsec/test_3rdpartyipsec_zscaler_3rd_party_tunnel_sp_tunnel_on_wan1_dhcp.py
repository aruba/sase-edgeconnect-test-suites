import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_zscaler,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_zscaler_3rd_party_tunnel_sp_tunnel_on_wan1_dhcp
]
class Test3rdPartyIpsecZscaler3rdPartyTunnelSpTunnelOnWan1Dhcp(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-42523: Configure 3rd Party IPSec & appliance-to-appliance IPSec using same DHCP enabled interface.

    author: yizhang
    """
    def init(self):
        self.ike_identifier_type = self.ike_identifier_type_data[1] #address
        self.ike_identifier = self.public_ip[1]
        self.ipsec_encryption = self.ipsec_encryption_data[0]  # null
        self.route_priority = '10'
        self.route_internet_flow = ''

    def changeDeployment(self):
        self.step.genStep("Enable DHCP on interface wan1.")
        deployment = {"sysConfig":{"mode":"router","bonding":False,"tenG":False,"maxBW":"200000","maxInBWEnabled":False,"maxInBW":"","useMgmt0":False,"propagateLinkDown":False,"singleBridge":False,"inline":True,"license":{"ecMini":False,"ecPlus":False,"ecBoost":False,"ecBoostBW":0},"haIf":""},"modeIfs":[{"devNum":"rtr1","ifName":"lan0","ifSide":"lan","applianceIPs":[{"ip":(lab_credentials.get('ip_1286')),"mask":"24","subif":None,"wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"4","maxBW":{},"zone":0,"comment":""}]},{"devNum":"rtr3","ifName":"lan1","ifSide":"lan","applianceIPs":[{"ip":(lab_credentials.get('ip_1230')),"mask":"24","subif":None,"wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{},"zone":0,"comment":""}]},{"devNum":"rtr2","ifName":"wan0","ifSide":"wan","applianceIPs":[{"ip":(lab_credentials.get('ip_2929')),"mask":"26","subif":None,"wanNexthop":(lab_credentials.get('ip_2928')),"wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"1","maxBW":{"inbound":"100000","outbound":"100000"},"zone":0,"comment":""},{"ip":(lab_credentials.get('ip_2930')),"mask":"26","subif":None,"wanNexthop":(lab_credentials.get('ip_2928')),"wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{"inbound":"100000","outbound":"100000"},"zone":0,"comment":""}]},{"devNum":"rtr4","ifName":"wan1","ifSide":"wan","applianceIPs":[{"ip":"","mask":"","subif":None,"wanNexthop":"","wanSide":True,"lanSide":False,"dhcp":True,"harden":0,"behindNAT":"none","label":"2","maxBW":{"inbound":"100000","outbound":"100000"},"zone":0,"comment":""}]}],"dpRoutes":[],"dhcpFailover":{}}
        appliancePostBySp(RestURL.DEPLOYMENT, deployment, self.sps[0])
        self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)
        self.step.genInfo("Verify DHCP is enabled on interface wan1.")
        response = self.spsessions[0].execute("show system")
        assert_true(re.findall(r'wan1.*dhcp', response))
        self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)

    def configureRoutePolicy(self, tunnel):
        deleteRoutePolicies(self.spsessions[0])
        self.spsessions[0].execute("route-map map1 10 match protocol ip any any")
        self.spsessions[0].execute("route-map map1 10 set tunnel %s" % tunnel)

    def sendFlows(self):
        self.step.genStep("Send icmp traffic to %s." % self.tb_params['TG2-eth1'])
        self.tg['tgsess'].execute("nohup ping %s &" % self.tb_params['TG2-eth1'])
        self.step.genInfo("Sleep 3 seconds.")
        time.sleep(3)

    def test_3rdpartyipsec_zscaler_3rd_party_tunnel_sp_tunnel_on_wan1_dhcp(self):
        self.changeDeployment()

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
        self.route_wan_routing = self.pt_tunnel[0]
        self.runFlowTest()

        self.step.genStep("Verify flow could go over SP tunnel.")
        self.configureRoutePolicy(sp_tunnel)
        self.route_wan_routing = sp_tunnel_alias
        self.runFlowTest()

    def restore(self):
        deleteRoutePolicies(self.spsessions[0])
        self.step.genStep("Restore deployment mode.")
        self.spsessions[0].execute("no system router rtr1")
        self.spsessions[0].execute("no system router rtr2")
        self.spsessions[0].execute("no system router rtr3")
        self.spsessions[0].execute("no system router rtr4")
        cmds = [x for x in self.sps[0]['init_script'].splitlines() if 'system rout' in x]
        list(map(lambda x: self.spsessions[0].execute(x), cmds))
