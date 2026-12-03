import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6,
    pytest.mark.functionality_ipv6_tunnel_common,
    pytest.mark.TestFunctionalityIPV6TunnelShowRunConfig
]
class TestFunctionalityIPV6TunnelShowRunConfig(SystemVxoaIPV6Temp, TestCase):
    """
    VXOA-30172: Show running config should have IPv6 related information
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
        self.spsessions[0].execute("no cli session paging enable")
        output = self.spsessions[0].execute("show running-config")
        assert_true("interface bvi0:1 ip address %s" % self.wanIPs[0][0].lower() in output)
        assert_true("interface tunnel gms_SYSTEM4-ECVA_SYSTEM4-ECVB create %s" % self.wanIPs[0][0].lower() in output)
        
    def test_FunctionalityIPV6TunnelShowRunConfig(self):
        self.systemVxoaIPV6Temp()



