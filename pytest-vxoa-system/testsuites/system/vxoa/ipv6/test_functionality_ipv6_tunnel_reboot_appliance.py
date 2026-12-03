import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6,
    pytest.mark.functionality_ipv6_tunnel_common,
    pytest.mark.TestFunctionalityIPV6TunnelReboot
]
class TestFunctionalityIPV6TunnelReboot(SystemVxoaIPV6Temp, TestCase):
    """
    VXOA-30469: Rebooting SP: should not loose IPv6 tunnels and associated settings
    author: ytan
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'

    def init(self):
        self.wanIPs = [[self.tb_para["SP1_APPIPV6"].lower(), self.tb_para["SP2_APPIPV6"].lower()]]
        self.tgdpIPs = [[self.tb_para["TG1_DPIPV6"].lower(), self.tb_para["TG2_DPIPV6"].lower()]]
        self.flow_test_required = False

    def after(self):
        self.reboot()
        time.sleep(10)
        self.spsessions[0] = ApplianceSession(self.sps[0])

        self.spsessions[0].execute("no cli session paging enable")
        output = self.spsessions[0].execute("show running-config")
        assert_true("interface bvi0:1 ip address %s" % self.wanIPs[0][0].lower() in output)
        assert_true("interface tunnel gms_SYSTEM4-ECVA_SYSTEM4-ECVB create %s" % self.wanIPs[0][0].lower() in output)

    def test_FunctionalityIPV6TunnelReboot(self):
        self.systemVxoaIPV6Temp()



