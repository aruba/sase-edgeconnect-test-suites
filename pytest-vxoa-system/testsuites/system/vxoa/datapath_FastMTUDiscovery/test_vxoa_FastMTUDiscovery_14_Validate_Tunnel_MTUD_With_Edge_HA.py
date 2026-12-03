import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.FastMTUDiscovery,
    pytest.mark.test_vxoa_FastMTUDiscovery_14_Validate_Tunnel_MTUD_With_Edge_HA
]
class TestFastMTUDiscoveryValidateMTUDWithEdgeHA(SystemVxoaFastMTUDiscoveryTemp, FlowsHelpers, TestCase):
    """
    VXOA-63807: Validate Fast & Auto MTUD Over IPSec UDP Tunnel
    author: Nithya Veluswamy

    Catagory/Group:SDWAN
    Feature: Fast MTU Discovery
    Supported Version: <redacted-ip>+

    1.Create HA between ECVA & ECVB
    2.SETTING TUNNEL TYPE AS IPSEC UDP
    3.SETTING WANEM EGRESS MTU -1500
    4.Create Overlay with 'MPLS1' Label as Primary & Apply Overlay & Verify Tunnels are up
    5.VERIFY FAST MTU DISCOVERY SUCCEEDED MSG IN AUDIT LOG
    6.Verify Underlay Tunnel MTU is 1488
    7.SETTING WANEM EGRESS MTU -1200
    8.FLAP UNDERLAY TUNNEL
    9.VERIFY FAST MTU DISCOVERY SUCCEEDED MSG IN AUDIT LOG
    10.VERIFY MTU is 1488

    """
    def init(self):
        pass


    def test_vxoa_FastMTUDiscovery_Validate_Tunnel_MTUD_With_Edge_HA(self):
        self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.nepk1 = ''
        self.nepk2 = ''

        for appliance in self.appliances:
            if 'ECVA' in appliance['hostName']:
                self.nepk1 = appliance['id']
            elif 'ECVB' in appliance['hostName']:
                self.nepk2 = appliance['id']

        # if compareApplianceVersion(self.spsessions[0], '<redacted-ip>'):
        #     json_data = '''["%s","%s"]''' % (self.nepk1, self.nepk2)
        #     json_data = json.loads(json_data)
        #     postGmsRestSession(GmsRestURL.CLUSTER_INIT_EDGEHA, json_data)

        self.step.genStep("################ Create HA between ECVA & ECVB #####################")
        self.createHAgroup(appliance1=self.HA_apps[0], appliance2=self.HA_apps[1], haint1="lan1", haint2="lan1")

        self.step.genStep("######### SETTING TUNNEL TYPE AS IPSEC UDP ######################")
        self.setTunnelTypeforLables(labels_list=['MPLS1', 'INET1'], tunnel_type='ipsec_udp')

        self.step.genStep("################### SETTING WANEM EGRESS MTU -1500 ###################")
        self.modWanemMtu(self.wanem_session,mtu_list=[1500, 1500, 1500,1500])

        self.step.genStep("################### CREATE AND APPLY BIO - 1 UNDERLAY TUNNEL #############################")
        BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": ['1','7'], "backup": []},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                        "localBreakout": {"primary": [], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,"
                                       "\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail)
        self.applyBIO()
        self.verifyTunnelsUpCount(self.spsessions, 3, loops=30, interval=15, passthroughinclude=False)

        self.step.genStep(
            "################### VERIFY FAST MTU DISCOVERY SUCCEEDED MSG IN AUDIT LOG #############################")
        self.verifyMTUDInAuditLogs(peer1_session=self.allspsessions[0], peer2_session=self.allspsessions[2],
                                   pattern="\"Auto FASTMTU discovery succeeded\"", validate=True)

        self.step.genStep("################### VERIFY MTU is 1488 #############################")

        self.verifyTunnelMTU(self.spsessions[0], self.ha_tunnel_name_ecva[0], 1488)  # a-c eth3
        self.verifyTunnelMTU(self.spsessions[0], self.ha_tunnel_name_ecva[1], 1488)  # a-c eth3
        self.verifyTunnelMTU(self.spsessions[1], self.ha_tunnel_name_ecvc[0], 1488)  # c-a eth1
        self.verifyTunnelMTU(self.spsessions[1], self.ha_tunnel_name_ecvc[1], 1488)  # c-a eth1
        self.verifyTunnelMTU(self.allspsessions[1], self.ha_tunnel_name_ecvb[0], 1488)  # b-c eth3
        self.verifyTunnelMTU(self.allspsessions[1], self.ha_tunnel_name_ecvb[1], 1488)  # b-c eth3
        self.verifyTunnelMTU(self.spsessions[1], self.ha_tunnel_name_ecvc[2], 1488)  # c-b eth2
        self.verifyTunnelMTU(self.spsessions[1], self.ha_tunnel_name_ecvc[3], 1488)  # c-b eth2

        self.step.genStep("################### SETTING WANEM EGRESS MTU -1200 ###################")
        self.modWanemMtu(self.wanem_session, mtu_list=[1200, 1200, 1200,1200], interface_list=self.wanem_interfaces1)

        self.step.genStep("####################### FLAP UNDERLAY TUNNEL ######################")
        self.change_tunnel_state(sp=self.sps[1], tunnel_alias=self.ha_tunnel_name_ecva[0], state="down")
        self.change_tunnel_state(sp=self.sps[1], tunnel_alias=self.ha_tunnel_name_ecva[1], state="down")
        time.sleep(60)
        self.change_tunnel_state(sp=self.sps[1], tunnel_alias=self.ha_tunnel_name_ecva[0], state="up")
        self.change_tunnel_state(sp=self.sps[1], tunnel_alias=self.ha_tunnel_name_ecva[1], state="up")
        time.sleep(60)

        self.step.genStep(
            "################### VERIFY FAST MTU DISCOVERY SUCCEEDED MSG IN AUDIT LOG #############################")
        self.verifyMTUDInAuditLogs(peer1_session=self.spsessions[0], peer2_session=self.spsessions[1],
                                   pattern="\"FASTMTUD failed\"", validate=True)
        self.verifyMTUDInAuditLogs(peer1_session=self.spsessions[0], peer2_session=self.spsessions[1],
                                   pattern="\"Auto MTU discovery succeeded\"", validate=True)

        self.step.genStep("################### VERIFY MTU is 1488 #############################")

        self.verifyTunnelMTU(self.spsessions[0], self.ha_tunnel_name_ecva[0], 1200) #a-c eth3
        self.verifyTunnelMTU(self.spsessions[0], self.ha_tunnel_name_ecva[1], 1200)  # a-c eth3
        self.verifyTunnelMTU(self.spsessions[1], self.ha_tunnel_name_ecvc[0], 1200) #c-a eth1
        self.verifyTunnelMTU(self.spsessions[1], self.ha_tunnel_name_ecvc[1], 1200)  #c-a eth1
        self.verifyTunnelMTU(self.allspsessions[1], self.ha_tunnel_name_ecvb[0], 1200) #b-c eth3
        self.verifyTunnelMTU(self.allspsessions[1], self.ha_tunnel_name_ecvb[1], 1200) #b-c eth3
        self.verifyTunnelMTU(self.spsessions[1], self.ha_tunnel_name_ecvc[2], 1200) #c-b eth2
        self.verifyTunnelMTU(self.spsessions[1], self.ha_tunnel_name_ecvc[3], 1200)  #c-b eth2


    def tearDown(self):
        self.step.genStep("Testcase TearDown")
        self.step.genStep("################### SETTING WANEM EGRESS MTU -1500 ###################")
        self.modWanemMtu(self.wanem_session, mtu_list=[1500, 1500, 1500,1500], interface_list=self.wanem_interfaces1)
        self.removeBIO()
        self.deleteHAgroup()
