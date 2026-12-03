import pytest
from templates.vxoa.system_vxoa_tunnel_in_tunnel_temp import *


pytestmark = [
    pytest.mark.systemtest_08_tun_in_tun_verify_reboot_applaince,
    pytest.mark.tunnel_in_tunnel
]
class systemtest_08_tun_in_tun_verify_reboot_applaince(SystemVxoaTunnelInTunnelTemp, TestCase):
    """
    Verify tunnel in tunnel and icmp traffic after appliance reboot
    Description:Verify tunnel in tunnel and icmp traffic after appliance reboot
    Supported Version: <redacted-ip>+
    Category/group:security
    Feature:tunnel in tunnel
    author: shankar

    steps:
        1.reboot appliance ecva1
        2.cerify tunnel in tunnel is intact
        3.verify ICMP traffic between tga1 and tgb1
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.components = ApMgmGlobals.getTestbed().testbed["components"]
        self.tb_para = ApMgmGlobals.getTestbed().testbed["parameters"]
        self.tg_names = ["SQA-AUTO14-TGA1", "SQA-AUTO14-TGB1"]
        self.sp_names = ["SQA-AUTO14-ECVA1"]
        self.vr_names = ["SQA-AUTO14-VR1"]
        self.overlay_name = "Tunnel_In_Tunnel"
        self.expected_tunnel = f"to_SQA-AUTO14-ECVB1_{self.overlay_name}"
        self.src_ip=self.tb_para["TGA1-ETH1"]
        self.dest_ip=self.tb_para["TGB1-ETH1"]
        self.traffic_type = "ping"

    def test_08_tun_in_tun_verify_reboot_appliance(self):
        self.tg_client=self.tgs[0]
        self.tg_server=self.tgs[1]
        self.step.genStep("verify tunnels after reboot")
        self.reboot()
        time.sleep(20)
        self.step.genStep("send icmp traffic and verify flow between ecva1 and ecvb1 TG's")
        expected_tunnel=f"to_SQA-AUTO14-ECVB1_{self.overlay_name}"
        self.sendTraffic(self.tb_para["TGB1-ETH1"])
        time.sleep(10)
        flow_details = self.getFlowDetailRestByIPs(val="0", ips=[self.tb_para["TGA1-ETH1"], self.tb_para["TGB1-ETH1"]],sps=self.sps[0])
        self.step.genStep('verify Tx Action in flow: expected: %s, actual: %s' % (expected_tunnel, flow_details[0]['General']["Route"]["Tx Action"]))
        assert_equal(flow_details[0]['General']["Route"]["Tx Action"],expected_tunnel)
        self.step.genStep('verify Rx Action in flow: expected: %s, actual: %s' % (expected_tunnel, flow_details[0]['General']["Route"]["Rx Action"]))
        assert_equal(flow_details[0]['General']["Route"]["Rx Action"], expected_tunnel)
        self.step.genStep('verify WAN routing in flow: expected: %s, actual: %s' % (expected_tunnel, flow_details[0]['General']["Route"]["WAN routing"]))
        assert_equal(flow_details[0]['General']["Route"]["WAN routing"], expected_tunnel)


    def tearDown(self):
        try:
            #self.tearDown_Case()
            clearAllVRInfo(self.vrs)
            self.step.genStep("Restore all settings.")
            if len(self.tgs) > 0:
                for tgs in self.tgs:
                    tgs["tgsess"].execute("killall ping")
                    tgs["tgsess"].execute("killall iperf")

            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)