import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.system_test_vrf_dns_resolver,
    pytest.mark.test_zz_vrf_dns_resolver_teardown
]
class TestVrfDnsResolverTeardown(SystemVxoaVrfDNSResolverTemp, TestCase):
    """
    VXOA-: Clear configurations done for vrf dns resolver.
    author: mchavda
    """

    def test_zz_vrf_dns_resolver_teardown(self):
        self.configureDnsInAppliance_vrf(sp=self.sp1,
                                         dns_servers=[self.dst_ip_globaldns[0], self.dst_ip_globaldns[0]],
                                         srcinf=["any", "any"],
                                         vrf_ids=[self.default_segment_id, self.default_segment_id])
        self.delete_segments()
        self.gmsrest.removeApplyOverlay()
