import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6,
    pytest.mark.functionality_ipv6_tunnel_common,
    pytest.mark.TestFunctionalityIPV6TunnelShowCommand
]
class TestFunctionalityIPV6TunnelShowCommand(SystemVxoaIPV6Temp, TestCase):
    """
    VXOA-28953: Functionality of IPv6 Tunnel show commands for Tunnel
    author: ytan
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'

    def init(self):
        self.wanIPs = [[self.tb_para["SP1_APPIPV6"].lower(), self.tb_para["SP2_APPIPV6"].lower()]]
        self.tgdpIPs = [[self.tb_para["TG1_DPIPV6"].lower(), self.tb_para["TG2_DPIPV6"].lower()]]
        self.is_ipv4_traffic = False
        self.is_ipv6_traffic = False

    def before(self):
        pass

    def after(self):
        for tunnel in self.tunnels:
            output = self.spsessions[0].execute("show tunnel %s" % tunnel[0])
            lines = output.splitlines()
            for line in lines:
                fields = line.split(":")
                if len(fields) > 1:
                    if "Admin" in fields[0].strip():
                        assert_equal(fields[1].strip(), "up")
                    if  "Oper" in fields[0].strip():
                        assert_true("Up - Active" in fields[1].strip())
                    if "Local IP address" in fields[0].strip():
                        assert_equal(":".join(fields[1:]).strip(), self.wanIPs[0][0])
                    if "Remote IP address" in fields[0].strip() :
                        assert_equal(":".join(fields[1:]).strip(), self.wanIPs[0][1])

    def test_FunctionalityIPV6TunnelShowCommand(self):
        self.systemVxoaIPV6Temp()



