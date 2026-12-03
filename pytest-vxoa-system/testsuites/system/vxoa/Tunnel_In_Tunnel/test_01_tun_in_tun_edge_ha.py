import lab_credentials
import pytest
from templates.vxoa.system_vxoa_tunnel_in_tunnel_temp import *

pytestmark = [
    pytest.mark.systemtest_01_tun_in_tun_edge_ha,
    pytest.mark.tunnel_in_tunnel
]
class systemtest_01_tun_in_tun_edge_ha(SystemVxoaTunnelInTunnelTemp, TestCase):
    """
    Verify icmp traffic with HA config
    Description:create ipsec tunnel between edge VR's and add vti configuration to verify tunnel in tunnel basic functionality with edge HA
    Supported Version: <redacted-ip>+
    Category/group:security
    Feature:tunnel in tunnel
    author: shankar

    steps:
        1.config HA config between ecva1 and ecva2
        2.verify ICMP traffic between tga1 and tgb1
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.components = ApMgmGlobals.getTestbed().testbed["components"]
        self.tb_para = ApMgmGlobals.getTestbed().testbed["parameters"]
        self.tg_names = ["SQA-AUTO14-TGA1", "SQA-AUTO14-TGB1"]
        self.sp_names = ["SQA-AUTO14-ECVA1","SQA-AUTO14-ECVA2"]
        self.vr_names = ["SQA-AUTO14-VR1"]
        self.overlay_name = "Tunnel_In_Tunnel"
        self.expected_tunnel = f"to_SQA-AUTO14-ECVB1_{self.overlay_name}"
        self.src_ip=self.tb_para["TGA1-ETH1"]
        self.dest_ip=self.tb_para["TGB1-ETH1"]
        self.traffic_type = "ping"

    def test_01_tun_in_tun_edge_ha(self):
        expected_tunnel = f"to_SQA-AUTO14-ECVB1_{self.overlay_name}"
        self.tg_client=self.tgs[0]
        self.tg_server=self.tgs[1]
        self.step.genStep("configure Edge HA config between ecva1 and ecva2")
        self.config_HA()
        self.step.genStep("send icmp traffic between tga1 and tgb1")
        self.sendTraffic(self.tb_para["TGB1-ETH1"])
        time.sleep(10)
        flow_details = self.getFlowDetailRestByIPs(val="0", ips=[self.tb_para["TGA1-ETH1"], self.tb_para["TGB1-ETH1"]],sps=self.sps[0])
        self.step.genStep('verify Tx Action in flow: expected: %s, actual: %s' % (expected_tunnel, flow_details[0]['General']["Route"]["Tx Action"]))
        assert_equal(flow_details[0]['General']["Route"]["Tx Action"],expected_tunnel)
        self.step.genStep('verify Rx Action in flow: expected: %s, actual: %s' % (expected_tunnel, flow_details[0]['General']["Route"]["Rx Action"]))
        assert_equal(flow_details[0]['General']["Route"]["Rx Action"], expected_tunnel)
        self.step.genStep('verify WAN routing in flow: expected: %s, actual: %s' % (expected_tunnel, flow_details[0]['General']["Route"]["WAN routing"]))
        assert_equal(flow_details[0]['General']["Route"]["WAN routing"], expected_tunnel)

    def config_HA(self):
        "Configure HA between ecva and ecvb lan1 interface"
        data={
              "0": {
                "appliances": [
                  {
                    "nePk": self.nepks[0],
                    "haIf": "lan1",
                    "haSyncInfo": {
                      "haSyncInterface": "lan1.164",
                      "localIP": (lab_credentials.get('ip_2867')),
                      "peerIP": (lab_credentials.get('ip_2866')),
                      "vlanMask": 0
                    }
                  },
                  {
                    "nePk": self.nepks[1],
                    "haIf": "lan1",
                    "haSyncInfo": {
                      "haSyncInterface": "lan1.164",
                      "localIP": (lab_credentials.get('ip_2866')),
                      "peerIP": (lab_credentials.get('ip_2867')),
                      "vlanMask": 0
                    }
                  }
                ],
                "subnet": (lab_credentials.get('ip_2853') + "/24"),
                "mask": 30,
                "vlanStart": 100
              }
            }
        postGmsRestSession(GmsRestURL.HAGROUPS, data)


    def tearDown(self):
        try:
            #self.tearDown_Case()
            postGmsRestSession(GmsRestURL.HAGROUPS, {})
            clearAllVRInfo(self.vrs)
            self.step.genStep("Restore all settings.")
            if len(self.tgs) > 0:
                for tgs in self.tgs:
                    tgs["tgsess"].execute("killall ping")
                    tgs["tgsess"].execute("killall iperf")

            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)