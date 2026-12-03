import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6,
    pytest.mark.functionality_ipv6_tunnel_common,
    pytest.mark.TestFunctionalityIPV6TunnelWithIpsec
]
class TestFunctionalityIPV6TunnelWithIpsec(SystemVxoaIPV6Temp, TestCase):
    """
    VXOA-29660: Functionality of IP6 Tunnels in IPSec Mode
    author: ytan
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'

    def init(self):
        self.wanIPs = [[self.tb_para["SP1_APPIPV6"].lower(), self.tb_para["SP2_APPIPV6"].lower()]]
        self.tgdpIPs = [[self.tb_para["TG1_DPIPV6"].lower(), self.tb_para["TG2_DPIPV6"].lower()]]
        self.tunnel_mode = "ipsec"

    
    def before(self):
        pass
        
    def test_FunctionalityIPV6TunnelWithIpsec(self):
        self.systemVxoaIPV6Temp()



