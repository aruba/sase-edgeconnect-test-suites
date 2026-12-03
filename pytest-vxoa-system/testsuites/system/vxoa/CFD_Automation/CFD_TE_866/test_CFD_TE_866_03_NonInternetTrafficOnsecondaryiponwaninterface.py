import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re
from api.common.cli_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_CFD_Automation,
    pytest.mark.test_CFD_TE_866_03_NonInternetTrafficOnsecondaryiponwaninterface,
    pytest.mark.TE_866
]

class test_CFD_TE_866_03_NonInternetTrafficOnsecondaryiponwaninterface(SystemVxoaVRFTemp,TestCase):
    """
    VXOA-61931
    Features: CFD TE-866
    Steps:
    1. Enable NAT on wan1 interface as it is connected to internet.
    2. Create Subinterface to wan1 and enable NAT.
    3. Create underlay tunnel to between subinterface created in app. A
       and wan1(Interface connected to internet) in app.B
    4. Create route policy on Appliance a for traffic destination as underlay tunnel created
       in step 3
    5. Validate traffic to non-internet (tag2 to tgc2) goes via sub-interface created for wan1

    Note: Note: Run Test case test_CFD_866_setup for configuring step 1 and 2
    author: Natasha
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)

    def init(self):
        self.vrf_init()
        self.sp1 = ApMgmGlobals.getApplianceByIndex('a')
        self.sp2 = ApMgmGlobals.getApplianceByIndex('c')
        self.spsessions = [ApplianceSession(self.sp1),ApplianceSession(self.sp2)]

        self.tgs = createSpecificTgInfos('tga2', 'full')
        self.tga = self.tgs[1]

        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.flow_src_ip = self.tb_para['autovrf-tga2-eth1']
        self.flow_dst_ip = self.tb_para['autovrf-tgc2-eth1']

        self.ut_name = "a_to_c_INET2_wan1"

        self.tCli = TunnelsCli()


    def test_CFD_TE_866_03_NonInternetTrafficOnsecondaryiponwaninterface(self):

        self.init()

        self.addUnderlayTunnels(alias=self.ut_name,source=self.tb_para['SP1_wan1_SUBIP'],destination=self.tb_para['SP3_WAN1_IP'],sps=self.sp1)
        self.addUnderlayTunnels(alias=self.ut_name,source=self.tb_para['SP3_WAN1_IP'],destination=self.tb_para['SP1_wan1_SUBIP'],sps=self.sp2)

        assert_true(self.tCli.verifyTunnelUp(self.spsessions[0], self.ut_name), "Tunnel %s did not come up" % self.ut_name)

        self.addpolicyroute(sp=self.sp1,spsession=self.spsessions[0],tunnel=self.ut_name, map="map1" )

        self.step.genStep("Reset flows before sending Traffic")
        self.spsessions[0].execute("active-flows reset-all")

        self.step.genStep("Send Traffic,ssh from tga to %s" % self.flow_dst_ip)
        self.tga['tgsess'].execute("ping %s -c 1000" % self.flow_dst_ip)

        self.step.genStep("Expected flow")
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': self.ut_name
             }
        ]

        self.step.genStep("Verifying flows")
        time.sleep(10)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.flow_dst_ip, sp=self.sp1, port='0', multiple_details=True, expected_flow_details=expected_flow_details))


    def addpolicyroute(self, sp=None, spsession=None, tunnel="", map="map1"):
        self.step.genStep("Add policy route for tunnels.")
        spsession.execute("en")
        spsession.execute("no cli session paging enable")
        spsession.execute("no route-map map1 10")
        spsession.execute("write mem")
        response = spsession.execute("show tunnel brief")
        assert_true(tunnel in response, "Expected Tunnel not found")
        pattern = 'Tunnel ' + tunnel + r'.*'
        tun_name = re.search(pattern, response).group()
        tun_id = ((tun_name.split(" ")[1]).split("(")[1]).split(")")[0]
        policyroute_data = {
            "options": {
                "merge": "true",
                "activeMap": map,
                "templateApply": "false"
              },
              "data": {
                map: {
                  "self": map,
                  "prio": {
                    "10": {
                      "self": 10,
                      "comment": "",
                      "gms_marked": "false",
                      "match": {
                        "0": {
                          "self": 0,
                          "acl": ""
                        }
                      },
                      "set": {
                        "0": {
                          "self": 0,
                          "auto_ena": "false",
                          "auto_mod": "default",
                          "auto_overlay": 0,
                          "auto_prefif": "none",
                          "down_action": "pass-through",
                          "drop_ena": "false",
                          "passthru_ena": "false",
                          "passthru_shape_ena": "true",
                          "peer": "",
                          "tun_pri": tun_id
                        }
                      }
                    }
                  }
                }
              }
            }
        appliancePostBySp(RestURL.ROUTE_MAPS, policyroute_data, sp)

    def addUnderlayTunnels(self,alias,source,destination,sps):
        """
        Add 2000 IPSecUDP tunnels.
        :return:
        """
        self.step.genStep("create tunnel a_to_c on ecvc")
        data={"tunnelUi_2":{"alias":alias,"mode":"udp","source":source,"destination":destination,"admin":"up","pkt":{"fec_enable_str":"disable","reorder_wait":100,"fec_reset_intvl":10,"fec_max_ratio":10,"fec_min_ratio":0},"threshold":{"retry_count":30,"fastfail":0,"latency":0,"loss":0,"jitter":0,"fastfail-wait-base":150,"fastfail-wait-rtt":2},"ctrl_pkt":{"dscp":"be"},"auto_mtu":True,"max_bw_auto":True,"min_bw":100,"udp_dest_port":4163,"udp_flows":256}}
        appliancePostBySp("addMultipleTunnels",data,sp=sps)
        time.sleep(5)


    def tearDown(self):
        try:
            self.step.genStep("Abort Traffic")
            self.tga['tgsess'].execute("killall -9 ping")
            self.step.genStep("Delete Route Policy")
            self.spsessions[0].execute("en")
            self.spsessions[0].execute("no route-map map1 10")
            self.spsessions[0].execute("write mem")
            self.spsessions[0].close()

            self.step.genStep("Delete all tunnels.")
            for sp in [self.sp1,self.sp2]:
                tunnels = [x for x in list(applianceGetBySp(RestURL.TUNNELS, sp).keys()) if "default" not in x and "pass-through" not in x]
                appliancePostBySp(RestURL.DELETEMULTIPLETUNNELS, tunnels, sp)

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)