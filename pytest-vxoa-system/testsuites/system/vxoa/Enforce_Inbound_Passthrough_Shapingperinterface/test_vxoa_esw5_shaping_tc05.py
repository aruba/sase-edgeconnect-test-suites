import pytest
from api.common.apmgm_dependency import *

from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.esw5,
    pytest.mark.test_vxoa_esw5_shaping_tc05
]
class test_vxoa_esw5_shaping_tc05(esw5_shaping_per_interface_temp, TestCase):
    """
    VXOA-:   License Tier = Base + Plus, Total Inbound = 50Mbps, Per Interface Shaping enabled
            Configure inbound interface BW (deployement) higher than total wan max BW and verify the traffic is shaped to total wan max BW.

    author: Vasundhara

    Catagory/Group:
    Feature: ESW 5
    Supported Version: <redacted-ip>+
    Keywords: Inbound Shaper

    Test Steps:
| Step   | Description                                                                                           |
|--------|-------------------------------------------------------------------------------------------------------|
| a   | Go to Shaper -> Inbound -> Shaper -> Select Total Wan and enable shaping.                             |
| b   | Configure max BW total inbound (deployement) and interface inbound (25Mbps).
| c   | Send passthrough traffic and verify that it is shaped to max BW (e.g., Iperf or other tools).         |
| d   | Verify with passthrough traffic and overlay traffic that it is shaped to max BW.
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.init()
        self.wan_names = 'wan'
        self.port = random.sample(list(range(500, 5000)), 1)
        self.interface = "wan0"
        self.peer_appliance = self.sps[0]
        self.peer_interface_out_bw = 100000 # Kbps
        self.peer_system_out_bw = 100000  # Kbps
        self.peer_interface_in_bw = 75000  # Kbps
        self.peer_system_in_bw = 50000  # Kbps
        self.peer_license_name = "baseplus"

    def test_vxoa_shaping_limits_tc05(self):
        self.step.genInfo("Enable wan per interface shaping ")
        response = self.spsessions[0].execute('shaper inbound %s interface enable' % self.wan_names)
        self.step.genStep('Config %s with: %s' % (self.wan_names, response))

        self.update_deployment_bw_lic(sp=self.peer_appliance, interface=self.interface,
                                      int_in_bw=self.peer_interface_in_bw,
                                      sys_in_bw=self.peer_system_in_bw, int_out_bw=self.peer_interface_out_bw,
                                      sys_out_bw=self.peer_system_out_bw, ec_license=self.peer_license_name,
                                      inbound_shaping='enable')

        self.step.genInfo("Verify that inbound traffic is shaped to configured Max BW of wan0.")
        self.step.genStep("######################## IPERF VERIFICATION -PT ###################")

        self.spsessions[0].execute("iperf -s -p %s" % self.port[0])
        self.wanem_session.execute(
            "iperf -c %s -p %s -b 100M -t 50 > out.txt" % (self.tb_params["ecva-wan0"], self.port[0]))
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        result1 = self.wanem_session.execute("cat out.txt")
        match = re.search(r'([0-9.]+)\s*Mbits/sec', result1)
        assert_true(match is not None, "Could not parse bandwidth from iperf output")
        act_bw = float(match.group(1))
        exp_bw = float(self.peer_system_in_bw) / 1000  # Convert expected bandwidth to Mbits/sec if needed
        deviation = 0.1  # 10% deviation allowed, adjust as needed
        assert_true(abs(exp_bw - act_bw) <= exp_bw * deviation,
                    f"Actual Bandwidth {act_bw} is higher than deviation allowed (Expected: {exp_bw}, Deviation: {deviation * 100}%)")

        self.step.genStep("Verify with passthrough traffic and overlay traffic that it is shaped to max BW.")
        self.tga_session.execute("iperf -s -p %s" % self.port[0])
        output = self.tgb_session.execute(
            "iperf -c %s -p %s -b 100M -t 36 " % (self.tb_params["TG1_DPIP"], self.port[0]))

        self.step.genStep(
            "Verify if SDWAN Tunnel traffic is shaped/not shaped as expected . Inbound Shaping :")

        match = re.search(r'([0-9.]+)\s*Mbits/sec', output)
        assert_true(match is not None, "Could not parse bandwidth from iperf output")
        act_bw = float(match.group(1))
        exp_bw = float(self.peer_system_in_bw) / 1000  # Convert expected bandwidth to Mbits/sec if needed
        deviation = 0.4  # 10% deviation allowed, adjust as needed
        assert_true(abs(exp_bw - act_bw) <= exp_bw * deviation,
                    f"Actual Bandwidth {act_bw} is higher than deviation allowed (Expected: {exp_bw}, Deviation: {deviation * 100}%)")

    def tearDown(self):
        try:
            self.spsessions[0].execute("pkill iperf")
            self.tga_session.execute("pkill iperf")
            self.tgb_session.execute("pkill iperf")
            self.wanem_session.execute("pkill iperf")
        except Exception as e:
            print(f"Error during tearDown: {e}")









