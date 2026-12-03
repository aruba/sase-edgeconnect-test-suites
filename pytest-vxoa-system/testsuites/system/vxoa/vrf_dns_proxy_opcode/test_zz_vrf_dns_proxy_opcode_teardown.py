import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_dns_proxy_opcode_temp import SystemVxoaVrfDNSProxyOpcodeTemp

pytestmark = [
    pytest.mark.systemtest_vrf_dns_proxy_opcode,
    pytest.mark.test_zz_vrf_dns_proxy_opcode_teardown
]
class TestVrfDnsProxyOpcodeTeardown(SystemVxoaVrfDNSProxyOpcodeTemp, TestCase):
    """
    VXOA-62185: Teardown for vrf dns proxy Opcode testcases

    Description:
    1. on TG-A revert back the /etc/resolv.conf as shown below :-
        search speak.local
        nameserver <redacted-ip>
        nameserver <redacted-ip>
    2. on TG-A remove the route to the public DNS
        <redacted-ip>         <redacted-ip>    255.255.255.255         UG    0      0        0 eth1
       If ECVA eth1 is the default route in tga, no need for this step
    3. Disable DNS Proxy on ECVA
    4. Remove the loopback on ECVA e.g lo0 with <redacted-ip>/32
    5. Remove the BIO
    6. On ECVA configure logging level to info
    7. Remove segments and disable VRF

    Features: VRF, DNS, DNS proxy, DNS proxy Opcode, loopback, SNAT, udp, Route policy
    author: Anil Rao
    """

    def test_zz_vrf_dns_proxy_opcode_teardown(self):
        self.step.genStep("Remove all nameserver entries in /etc/resolv.conf file of tga")
        list(map(lambda x: self.remove_nameserver_tg(tg=self.traffic_src[0], nameserver=x), [self.dnsserversA_addr1]))
        self.step.genStep(("Add back nameserver " + lab_credentials.get('ip_2158') + " and " + lab_credentials.get('ip_2159') + " in /etc/resolv.conf file of tga"))
        list(map(lambda x: self.add_nameserver_tg(tg=self.traffic_src[0], nameserver=x), [self.dnsserversA_addr2, self.dnsserversB_addr2]))
        self.del_tg_route(tg=self.traffic_src[0], target_network=self.dnsserversA_addr1, mask=("255.255.255.255"), gw=self.src_ip[2], dev="eth1")
        self.deletednsproxy(sp=self.sp1)
        self.step.genStep("Delete loopback lo0 on ECVA")
        self.deleteLoopback(sp=self.sp1, interfaces=[self.loopbackint0])
        self.removeBIO()
        self.configure_logging_level(sps=[self.sp1], log_level="info")
        self.delete_segments()
        self.disable_vrf()