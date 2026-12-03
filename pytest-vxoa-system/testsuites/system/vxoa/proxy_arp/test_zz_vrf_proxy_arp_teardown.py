import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_proxy_arp_temp import SystemVxoaVrfProxyARPTemp

pytestmark = [
    pytest.mark.test_vrf_proxy_arp,
    pytest.mark.test_zz_vrf_proxy_arp_teardown
]
class TestVrfProxyARPTeardown(SystemVxoaVrfProxyARPTemp, TestCase):
    """
    VXOA-: Teardown for vrf proxy ARP test cases.
    Features: VRF, ARP, Proxy-ARP, Security policy
    author: Anil Rao
    """

    def test_zz_vrf_proxy_arp_teardown(self):
        self.removeBIO()
        self.delete_segments()
