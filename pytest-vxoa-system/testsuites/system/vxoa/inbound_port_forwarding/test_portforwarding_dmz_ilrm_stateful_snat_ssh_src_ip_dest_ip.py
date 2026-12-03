import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import lab_credentials

pytestmark = [
    pytest.mark.systemtest_vxoa_port_forwarding,
    pytest.mark.inbound_port_forwarding_dmz_inline,
    pytest.mark.test_portforwarding_dmz_ilrm_stateful_snat_ssh_src_ip_dest_ip
]
class TestPortForwardingDMZILRMStatefulSnatSSHSrcIPDestIP(SystemInboundPortForwardingDmzTemp, TestCase):
    """
    VXOA-45430 - Verify DMZ with SSH connections.
    author: lyang
    """
    def init(self):
        # security-mode 3: Stateful + SNAT, 2: Stateful, 0: Allow All, 1: Harden
        self.security_mode = self.security_modes[3]
        self.system_mod = 'inline'

    def before(self):
        # system mode: bridge, inline
        sys_info = getSystemInfo(self.spsessions[self.sps_num])
        if self.system_mod not in sys_info['System Mode']:
            self.changeApplianceMode(sps_num=self.sps_num, tgsession=self.tgsession, dest_mode=self.system_mod)
        else:
            self.configureTG()
        # self.tg_ip is set after config TG
        self.tg_ip = self.tgsession.execute(
            "ip addr show eth2 |grep 'inet ' | sed 's/^.*inet //g'|sed 's#/24.*$##g'")
        self.port_configuration = [
            {
                "srcSubnet": "%s/32" % self.wanem_ip,
                "destSubnet": "%s/32" % self.tg_ip,
                "destPort": "",
                "protocol": "",
                "targetIp": "",
                "targetPort": "",
                "comment": ""
            }
        ]

    def systemInboundPortForwardingDMZTemp(self):
        if not self.beyond819:
            self.step.genInfo(
                ("Expected " + lab_credentials.get('ip_0356') + " or higher version"))
            return

        self.before()

        self.configure_security_mode(sps_num=self.sps_num)
        self.configure_port_forwarding(nepk=self.b_ne, port_configuration=self.port_configuration)
        self.step.genInfo("Sleep 15s")
        time.sleep(15)
        response = self.wanemsession.execute("sshpass -p %s ssh root@%s" % (lab_credentials.get('root_password'), self.tg_ip), timeout=30)
        self.step.genInfo("Response:%s" % response)
        assert_true("Last login:" in response)
        self.after()

    def test_portforwarding_dmz_ilrm_stateful_snat_ssh_src_ip_dest_ip(self):
        self.systemInboundPortForwardingDMZTemp()
