import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_port_forwarding,
    pytest.mark.inbound_port_forwarding_dmz_inline,
    pytest.mark.test_portforwarding_dmz_ilrm_stateful_with_10_dmz_rules,
    pytest.mark.skip()
]
class TestPortForwardingDMZILRMStatefulWith10DMZRUles(SystemInboundPortForwardingDmzTemp, TestCase):
    """
    VXOA-46266 - DMZ: Inline Router Mode: Stateful SNAT Security Mode: With source IP and destination IP address
    author: lyang
    """
    def init(self):
        # security-mode 3: Stateful + SNAT, 2: Stateful, 0: Allow All, 1: Harden
        self.security_mode = self.security_modes[3]
        self.system_mod = 'inline'
        self.ipf_dest_port = 2015

    def before(self):
        # system mode: bridge, inline
        sys_info = getSystemInfo(self.spsessions[self.sps_num])
        if self.system_mod not in sys_info['System Mode']:
            self.changeApplianceMode(sps_num=self.sps_num, tgsession=self.tgsession, dest_mode=self.system_mod)
        else:
            self.configureTG()

        self.port_configuration_list = []
        for i in range(9):
            self.port_configuration_list.append({
                                                "srcSubnet": ("0.0.0.0/0"),
                                                "destSubnet": "10.8.218.%s/32" % (i + 12),
                                                "destPort": "",
                                                "protocol": "",
                                                "targetIp": "",
                                                "targetPort": "",
                                                "gms_marked": False,
                                                "comment": "port service"
                                              })

    def configure_port_forwarding(self, nepk, port_configuration):
        postGmsRestSession(GmsRestURL.GMS_PORTFORWARDING2 % nepk, port_configuration)

    def verify_port_forwarding(self, nepk, port_configuration):
        logging.info("Verify DMZ configuration counts.")
        for i in range(20):
            current_port_forwarding = getGmsRestSession(GmsRestURL.GMS_PORTFORWARDING % nepk)
            self.step.genInfo("Current portForwarding: %s, expected portForwarding: %s" % (current_port_forwarding, port_configuration))
            if len(port_configuration) == 0 and len(current_port_forwarding) == 0:
                self.step.genInfo("Pass: expected no portForwarding configured")
                return True
            elif len(port_configuration) > 10 and len(current_port_forwarding) == 10:
                self.step.genInfo("Pass: Only allow 10 portForwarding rules configured")
                return True
            elif len(current_port_forwarding) == len(port_configuration):
                self.step.genInfo("Pass: portForwarding configured")
                return True

            time.sleep(5)
        self.step.genInfo("Fail: portForwarding is not configured correctly")
        return False

    def systemInboundPortForwardingDMZTemp(self):
        if not self.beyond819:
            self.step.genInfo(
                ("Expected " + lab_credentials.get('ip_0356') + " or higher version"))
            return

        self.before()
        self.configure_security_mode(sps_num=self.sps_num)
        self.configure_port_forwarding(nepk=self.b_ne, port_configuration=self.port_configuration_list)
        self.verify_port_forwarding(nepk=self.b_ne, port_configuration=self.port_configuration_list)
        self.step.genStep("Verify that traffic should reaches iperf %s server" % self.prot)
        self.sendTrafficAndVerifyFlowsCount(expect=1)
        self.after()

    def test_portforwarding_dmz_ilrm_stateful_with_10_dmz_rules(self):
        self.systemInboundPortForwardingDMZTemp()
