import lab_credentials
import pytest
import re

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
from api.cli.vspherecli import VsphereCli
from api.common.appliancecli import *
from api.common.appliancerestsession import *
from datetime import datetime

pytestmark = [
    pytest.mark.systemtest_TE_1416_VXOA_77137,
    pytest.mark.test_TE_1416_VXOA_77137
]
class test_TE_1416_VXOA_77137(SystemVxoaTemp, TestCase):
    """
    VXOA-xxxx: Automation for CFD VXOA-77317 TE-1416
    author: Nithya Veluswamy
    Category/group: BG& OSPF
    CFD: TE-1416 VXOA 77137
    Supported version:
    Test Steps:
    1. Create & assign Labels to wan interfaces in ECVA & ECVB
    2. Configure FW mode on wan1 as "Stateful SNAT"
    3. Configure & apply BIO Catchall & verify Tunnel status
    4. Send PING Traffic from TG to <redacted-ip>
    5. Verify if PING Passes as Traffic Breaks out locally
    6. Configure Route Policy
    7. Configure Static Route with Tag FROM WAN
    8. Send PING Traffic from TGA to <redacted-ip>
    9. Verify Flow details if Traffic is routed thru' lan1 but NO ROUTE is seen
    10. Change Static Route TAG to ANY
    11. Send PING TRaffic from TGA to <redacted-ip>
    12. Verify Flow details if traffic is routed thru' lan1 & Lan1 ip is seen under wan routing
    field.
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.testbed_name = ApMgmGlobals.getTestbed().name
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tga_eth1 = self.tb_para['TGA-ETH1'] #<redacted-ip>
        self.tga2_eth1 = self.tb_para['TGA2-ETH1'] #<redacted-ip>
        self.ecva_wan1 = self.tb_para['ECVA-WAN1'] #"<redacted-ip>"
        self.dest_ip = (lab_credentials.get('ip_0383'))

        self.gmsrest = GmsRest()
        self.sps = GmsTestGlobals().getTestbed().SPs()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.beyond9300 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0422')))

        self.tgs_name = self.drive_data['tg_names']
        self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.src_tg_sess = self.tgs[0]['tgsess']
        self.flow_count = 1
        self.flow_index = 0


    def test_TE_1416_VXOA_77137(self):

        self.step.genStep("######## Create & Assign Labels to Wan ports ########")
        self._add_Lan_WAN_label(interface="wan0", sp=self.sps[0], lable="MPLS1", type="wan")
        self._add_Lan_WAN_label(interface="wan1", sp=self.sps[0], lable="INET1", type="wan")
        self._add_Lan_WAN_label(interface="wan0", sp=self.sps[1], lable="MPLS1", type="wan")
        self._add_Lan_WAN_label(interface="wan1", sp=self.sps[1], lable="INET1", type="wan")

        self.step.genStep("######## Set WAN1 FW Zone as \"Stateful SNAT\" ########")
        self.spsessions[0].execute(("system router rtr5 ip " + lab_credentials.get('ip_2178') + " security-mode 3"))

        self.step.genStep("######## Configure & Apply BIO Catchall ########")
        BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": ['1'], "backup": []},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["local_breakout"],
                                        "localBreakout": {"primary": ['2'], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":"
                                       "{\"permit\":true,\"comment\":\"\"}}}},\"options\":"
                                       "{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO()
        time.sleep(120)

        self.check_tunnel_status(sp=self.sps[0])
        self.check_tunnel_status(sp=self.sps[1])

        self.step.genStep(("######## Send traffic from TGA to " + lab_credentials.get('ip_0383') + " ########"))
        self.src_tg_sess.execute("ip route del default")
        self.src_tg_sess.execute(("ip route add default via " + lab_credentials.get('ip_1741') + " dev eth1"))
        ping_output = self.src_tg_sess.execute("ping %s -c 5" % self.dest_ip)
        self.step.genInfo("PING OUTPUT : %s" % ping_output)

        self.step.genStep("######## Verify if PING Passes as Traffic Breaks out locally ########")
        if re.search("5 received",ping_output):
            self.step.genInfo("PING SUCCESSFUL by LOCAL BREAKOUT")
        else:
            self.step.genInfo("PING FAILED")
            assert("PING FAILED")
        self.src_tg_sess.execute("pkill ping")


        self.step.genStep("Configure Route Policy")
        self.spsessions[0].execute("no route-map map1 10")
        self.delete_static_routes(self.sps[0])

        self.spsessions[0].execute("route-map map1 10 match matchstr src_ip:%s/32,"
                                   "dst_ip:%s/32" % (self.tga_eth1,self.dest_ip))
        self.spsessions[0].execute("route-map map1 10 set tunnel passThrough_3 if-down pass-through")

        self.step.genStep("Configure Static Route with Tag FROM WAN")

        self.spsessions[0].execute("subnet 0.0.0.0/0  nexthop %s "
                                   "interface lan1 metric 50" % (self.tga2_eth1))
        self.spsessions[0].execute("subnet 0.0.0.0/0 nexthop %s "
                                   "interface lan1" % (self.tga2_eth1))
        self.spsessions[0].execute("subnet 0.0.0.0/0 nexthop %s "
                                   "interface lan1 dir from-wan" % (self.tga2_eth1))
        time.sleep(20)

        self.step.genStep(("Send PING traffic from TGA to " + lab_credentials.get('ip_0383')))
        self.src_tg_sess.execute("pkill ping")
        time.sleep(60)
        ping_output = self.src_tg_sess.execute("ping %s -c 20" % self.dest_ip)

        expected_flow_details1 = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': 'icmp'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'WAN routing',
             'value': 'Passthrough_lan1 (NO ROUTE)'
             }
        ]

        b = 'Passthrough_lan1 (%s,lan1)' % self.tga2_eth1
        expected_flow_details2 = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': 'icmp'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'WAN Routing',
             'value': b
             }
        ]

        self.step.genStep("Verify Flow details if Traffic is routed thru' lan1 but NO ROUTE is seen")

        if self.beyond9300:
            assert_true(
                self.verifyFlowDetail(src_ip=self.tga_eth1, dst_ip=self.dest_ip, port=0,
                                  sp=self.sps[0],
                                  multiple_details=True,
                                  expected_flow_details=expected_flow_details1),
                                  "Traffic Not routed as per Route Policy & Static Route")
        else:
            assert_true(
                self.verifyFlowDetail(src_ip=self.tga_eth1, dst_ip=self.dest_ip, port=0,
                                      sp=self.sps[0],
                                      multiple_details=True,
                                      expected_flow_details=expected_flow_details2),
                                      "Traffic Not routed as per Route Policy & Static Route")


        self.src_tg_sess.execute("pkill ping")

        self.step.genStep("Change Static Route TAG to ANY")
        self.spsessions[0].execute("subnet 0.0.0.0/0 nexthop %s "
                                   "interface lan1 dir any" % (self.tga2_eth1))

        time.sleep(5)

        self.src_tg_sess.execute("pkill ping")
        time.sleep(10)
        self.step.genStep(("Send PING traffic from TGA to " + lab_credentials.get('ip_0383')))
        ping_output = self.src_tg_sess.execute("ping %s -c 5" % self.dest_ip)

        b = 'Passthrough_lan1 (%s,lan1)' % self.tga2_eth1
        expected_flow_details2 = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': 'icmp'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'WAN routing',
             'value': b
             }
        ]

        self.step.genStep("Verify Flow details if traffic is routed thru' lan1 & "
                          "Lan1 nexthop ip is seen under wan routing field.")

        assert_true(
            self.verifyFlowDetail(src_ip=self.tga_eth1, dst_ip=self.dest_ip, port=0,
                                  sp=self.sps[0],
                                  multiple_details=True,
                                  expected_flow_details=expected_flow_details2),"Traffic not "
                                                "routed to lan1 as per Route Policy and static "
                                                                                "route")

        self.src_tg_sess.execute("pkill ping")

    def tearDown(self):
        self.step.genStep(" ######## Remove BIO ########")
        self.removeBIO()
        self.step.genStep("######## Delete Route Policiy ########")
        self.spsessions[0].execute("no route-map map1 10")
        self.step.genStep("######## Delete all Static Routes ########")
        self.delete_static_routes(self.sps[0])
        self.src_tg_sess.execute(("ip route del default via " + lab_credentials.get('ip_1741') + " dev eth1"))
        self.src_tg_sess.execute(("ip route add default via " + lab_credentials.get('ip_2174') + " dev eth0"))



