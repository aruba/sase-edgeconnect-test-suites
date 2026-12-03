import pytest
from templates.vxoa.system_vxoa_tunnel_in_tunnel_temp import *
import time


pytestmark = [
    pytest.mark.systemtest_06_tun_in_tun_verify_vti_alarm_and_cli_debug_command,
    pytest.mark.tunnel_in_tunnel
]
class systemtest_06_tun_in_tun_verify_vti_alarm_and_cli_debug_command(SystemVxoaTunnelInTunnelTemp, TestCase):
    """
    Tunnel in Tunnel vti cli command and alarm verification
    Description: flap the vti interface and verify alarms are generated in cli output.
    Supported Version: <redacted-ip>+
    Category/group:security
    Feature:tunnel in tunnel
    author: shankar

    steps:
        1. flap the vti interface using cli commands
        2. verify alarms are generated
        3. verify tunnels are re-established.
        4. Send ping between tga1 and tgb1 abd verify flow
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.components = ApMgmGlobals.getTestbed().testbed["components"]
        self.tb_para = ApMgmGlobals.getTestbed().testbed["parameters"]
        self.tg_names = ["SQA-AUTO14-TGA1", "SQA-AUTO14-TGB1"]
        self.sp_names = ["SQA-AUTO14-ECVA1","SQA-AUTO14-ECVB1"]
        self.vr_names = ["SQA-AUTO14-VR1", "SQA-AUTO14-VR2"]
        self.overlay_name = "Tunnel_In_Tunnel"
        self.expected_tunnel = f"to_SQA-AUTO14-ECVB1_{self.overlay_name}"
        self.src_ip=self.tb_para["TGA1-ETH1"]
        self.dest_ip=self.tb_para["TGB1-ETH1"]
        self.traffic_type = "ping"

    def test_06_tun_in_tun_verify_vti_alarm_and_cli_debug_command(self):
        self.tg_client=self.tgs[0]
        self.tg_server=self.tgs[1]
        self.step.genStep('flap vti10 interface in ecvb1')
        self.clear_buffer(self.spsessions[1])
        self.spsessions[1].execute("interface vti10 shutdown\n")
        for i in range(5):
            time.sleep(20)
            alarm_output = self.spsessions[1].execute("show alarms")
            logger.info(alarm_output)
            if "tunnel_down" in alarm_output:
                break
            else:
                continue
        self.step.genStep('verify tunnel is in down state')
        assert_true("tunnel_down" in alarm_output)
        self.clear_buffer(self.spsessions[1])
        for i in range(5):
            self.spsessions[1].execute("no interface vti10 shutdown\n")
            time.sleep(30)
            alarm_output = self.spsessions[1].execute("show alarms")
            if "tunnel_down" in alarm_output:
                continue
            else:
                break
        self.step.genStep('verify tunnel is in up state')
        assert_false("tunnel_down" in alarm_output)
        self.step.genStep("send icmp traffic between tga1 and tgb1")
        self.sendTraffic(self.tb_para["TGB1-ETH1"])
        time.sleep(10)
        flow_details = self.getFlowDetailRestByIPs(val="0", ips=[self.tb_para["TGA1-ETH1"], self.tb_para["TGB1-ETH1"]],sps=self.sps[0])
        self.step.genStep('verify Tx Action in flow: expected: %s, actual: %s' % (self.expected_tunnel, flow_details[0]['General']["Route"]["Tx Action"]))
        assert_equal(flow_details[0]['General']["Route"]["Tx Action"],self.expected_tunnel)
        self.step.genStep('verify Rx Action in flow: expected: %s, actual: %s' % (self.expected_tunnel, flow_details[0]['General']["Route"]["Rx Action"]))
        assert_equal(flow_details[0]['General']["Route"]["Rx Action"], self.expected_tunnel)
        self.step.genStep('verify WAN routing in flow: expected: %s, actual: %s' % (self.expected_tunnel, flow_details[0]['General']["Route"]["WAN routing"]))
        assert_equal(flow_details[0]['General']["Route"]["WAN routing"], self.expected_tunnel)

    def tearDown(self):
        try:
            #self.tearDown_Case()
            clearAllVRInfo(self.vrs)
            self.step.genStep("Restore all settings.")
            for i in range(5):
                self.spsessions[1].execute("no interface vti10 shutdown\n")
                time.sleep(30)
                alarm_output = self.spsessions[1].execute("show alarms")
                if "tunnel_down" in alarm_output:
                    continue
                else:
                    break
            self.step.genStep('verify tunnel is in up state')
            assert_false("tunnel_down" in alarm_output)
            if len(self.tgs) > 0:
                for tgs in self.tgs:
                    tgs["tgsess"].execute("killall ping")
                    tgs["tgsess"].execute("killall iperf")

            clearAllTgInfos(self.tgs)
            self.step.genStep("Reset flows in appliances")
            for sp in self.spsessions:
                sp.execute("active-flows reset-all")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)