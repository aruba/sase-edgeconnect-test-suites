import pytest
import random
import re
from unittest import TestCase
from api.common.apmgm_dependency import *
from api.common.temp_dependency import esw5_shaping_per_interface_temp
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.esw5,
    pytest.mark.test_vxoa_esw5_shaping_tc01_bw25k
]
class test_vxoa_esw5_shaping_tc01_bw25k(esw5_shaping_per_interface_temp, FlowsHelpers, TestCase):
    """
    VXOA-:  License Tier = Base + Plus, Total Inbound = 50Mbps, No Per Interface Shaping

    author: Vasundhara

    Catagory/Group:
    Feature: ESW 5
    Supported Version: <redacted-ip>+
    Keywords: Inbound Shaper

    Test Steps:
| Step   | Description                                                                                           |
|--------|-------------------------------------------------------------------------------------------------------|
| a   | Go to Shaper -> Inbound -> Shaper -> Select Total Wan and enable shaping.                             |
| b   | Configure max BW (25Mbps)  < total inbound (deployement).                                                      |
| c   | Send passthrough traffic and verify that it is shaped to max BW (e.g., Iperf or other tools).         |
| d   | Verify with passthrough traffic and overlay traffic that it is shaped to max BW.                      |


    """
    def setUp(self):
        self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.wan_names = ['wan']
        self.port = random.sample(list(range(500, 5000)), 1)
        self.interface = "wan"
        self.bw = 25000

    def test_vxoa_esw5_shaping_tc01_bw25k(self):
        self.step.genInfo("Enable total wan inbound shaping and not per interface .")
        self.spsessions[0].execute("config t")
        self.spsessions[0].execute('shaper inbound %s max-bandwidth %s' % (self.interface, self.bw))
        self.spsessions[0].execute("exit")

        self.step.genInfo("Verify inbound traffic is shaped to configured Max BW.")
        inbound_shaper = "\s+Max\sRate\(cfg/dyn\)\s:\s25000"
        state = self.spsessions[0].execute("show shaper configured")
        assert_true(len(re.findall(inbound_shaper, state)) == 1, "inbound shaper max ha not found")

        self.step.genStep("######################## IPERF VERIFICATION -PT ###################")
        self.spsessions[0].execute("iperf -s -p %s" % self.port[0])
        self.wanem_session.execute("iperf -c %s -p %s -b 100M -t 50 > out.txt" % (self.tb_params["ecva-wan0"], self.port[0]))
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        result1 = self.wanem_session.execute("cat out.txt")
        match = re.search(r'([0-9.]+)\s*Mbits/sec', result1)
        assert_true(match is not None, "Could not parse bandwidth from iperf output")
        act_bw = float(match.group(1))
        exp_bw = float(self.bw) / 1000  # Convert expected bandwidth to Mbits/sec if needed
        deviation = 0.1  # 10% deviation allowed, adjust as needed
        assert_true(abs(exp_bw - act_bw) <= exp_bw * deviation,
                    f"Actual Bandwidth {act_bw} is higher than deviation allowed (Expected: {exp_bw}, Deviation: {deviation*100}%)")

        self.step.genStep("Verify with passthrough traffic and overlay traffic that it is shaped to max BW.")
        self.tga_session.execute("iperf -s -p %s" % self.port[0])
        output = self.tgb_session.execute("iperf -c %s -p %s -b 100M -t 36 " % (self.tb_params["TG1_DPIP"], self.port[0]))

        self.step.genStep(
            "Verify if SDWAN Tunnel traffic is shaped/not shaped as expected . Inbound Shaping :" )

        match = re.search(r'([0-9.]+)\s*Mbits/sec', output)
        assert_true(match is not None, "Could not parse bandwidth from iperf output")
        act_bw = float(match.group(1))
        exp_bw = float(self.bw) / 1000  # Convert expected bandwidth to Mbits/sec if needed
        deviation = 0.4  # 10% deviation allowed, adjust as needed
        assert_true(abs(exp_bw - act_bw) <= exp_bw * deviation,
                    f"Actual Bandwidth {act_bw} is higher than deviation allowed (Expected: {exp_bw}, Deviation: {deviation*100}%)")

    def tearDown(self):
        try:
            self.spsessions[0].execute("pkill iperf")
            self.tga_session.execute("pkill iperf")
            self.tgb_session.execute("pkill iperf")
            self.wanem_session.execute("pkill iperf")
            self.spsessions[0].close()
        except Exception as e:
            print(f"Error during tearDown: {e}")
