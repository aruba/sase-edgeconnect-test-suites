import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_learn_src_based_dns_cache,
    pytest.mark.test_aa_vrf_SB_DNS_Cache_setup
]
class TestVrfSrcBasedDnsCacheSetup(SystemVxoaVrfSrcBasedDNSCacheTemp, TestCase):
    """
    VXOA-: Setup for vrf src based dns cache testcases.
    author: mchavda
    """
    def test_aa_vrf_SB_DNS_Cache_setup(self):
        self.add_segments()
        self.enableSubnetSharing_vrf(self.sps)
        self.gmsrest.renameInterfaceLabels(["MPLS1", "INET1", "LTE", "Voice", "Data", "MPLS2", "INET2"])
        self.update_deployment_profile_vrf(self.sp1) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.update_deployment_profile_vrf(self.sp2) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment=self.vrf_blue,
                                   dst_segment="Default", action="allow")
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment=self.vrf_red,
                                   dst_segment="Default", action="allow")
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment=self.vrf_green,
                                   dst_segment="Default", action="allow")
        self.add_nameserver_tg(tg=self.traffic_src1, nameserver=self.dst_ip_localdns[2])
        self.add_nameserver_tg(tg=self.traffic_src1, nameserver=self.dst_ip_localdns[1])
        self.add_nameserver_tg(tg=self.traffic_src1, nameserver=self.dst_ip_localdns[0])
        self.add_nameserver_tg(tg=self.traffic_src2, nameserver=self.dst_ip_localdns[2])
        self.add_nameserver_tg(tg=self.traffic_src2, nameserver=self.dst_ip_localdns[1])
        self.add_nameserver_tg(tg=self.traffic_src2, nameserver=self.dst_ip_localdns[0])
        self.add_nameserver_tg(tg=self.traffic_src3, nameserver=self.dst_ip_localdns[2])
        self.add_nameserver_tg(tg=self.traffic_src3, nameserver=self.dst_ip_localdns[1])
        self.add_nameserver_tg(tg=self.traffic_src3, nameserver=self.dst_ip_localdns[0])
        self.createBIO_vrf()
        self.applyBIO(BIO=self.BIO1, sps=[self.sp1, self.sp2])
