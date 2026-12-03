import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_dns_proxy_opcode_temp import SystemVxoaVrfDNSProxyOpcodeTemp

pytestmark = [
    pytest.mark.systemtest_vrf_dns_proxy_opcode,
    pytest.mark.test_aa_vrf_dns_proxy_opcode_setup
]
class TestVrfDnsProxyOpcodeSetup(SystemVxoaVrfDNSProxyOpcodeTemp, TestCase):
    """
    VXOA-62174: Setup for vrf dns proxy Opcode testcases

    Description:
    1. on TG-A edit the /etc/resolv.conf to use only a public DNS server like google as shown below :-
        search speak.local
        nameserver <redacted-ip>
    2. on TG-A add the route to the above public DNS using the link to EC-A as the next-hop e.g eth1
        <redacted-ip>         <redacted-ip>    255.255.255.255         UG    0      0        0 eth1
       If ECVA eth1 is the default route in tga, no need for this step
    3. Configure a loopback on ECVA, this will be used by the DNS Proxy feature e.g lo0 with <redacted-ip>/32
    4. Configure DNS Proxy on ECVA with server A address as <redacted-ip>, server B address as <redacted-ip> and ServerA Domain \
       as *.google.com,*.yahoo.com for lo interface lo0
    5. Create BIO with internet local breakout as INET1 label

    Features: VRF, DNS, DNS proxy, DNS proxy Opcode, loopback, SNAT, udp, Route policy
    author: Anil Rao
    """

    def test_aa_vrf_dns_proxy_opcode_setup(self):
        self.add_segments()
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sp1) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.update_deployment_profile_vrf(self.sp2) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.step.genStep("Remove all nameserver entries in /etc/resolv.conf file of tga")
        list(map(lambda x: self.remove_nameserver_tg(tg=self.traffic_src[0], nameserver=x), [self.dnsserversA_addr2, self.dnsserversB_addr2]))
        self.step.genStep(("Add nameserver " + lab_credentials.get('ip_0385') + " in /etc/resolv.conf file of tga"))
        self.add_nameserver_tg(tg=self.traffic_src[0], nameserver=self.dnsserversA_addr1)
        self.add_tg_route(tg=self.traffic_src[0], target_network=self.dnsserversA_addr1, mask=("255.255.255.255"), gw=self.src_ip[2], dev="eth1")
        self.step.genStep(("Add loopback lo0 on ECVA with IP " + lab_credentials.get('ip_2374') + "/32"))
        loopback_data = {
            self.loopbackint0: {
                "admin": 'true',
                "ipaddr": self.loopbackip0,
                "nmask": self.loopbackmask0,
                "label": "",
                "zone": self.loopbackzone0,
                "vrf_id": self.loopbackvrf0
            }
        }
        self.addloopback_vrf(sps=[self.sps[0]], multiple=True, loopback_data=loopback_data)
        self.setdnsproxy(sp=self.sps[0], vrf=self.dnsservervrf[0], loopback=self.loopbackint0, serverA_caching='on',
                         serverB_caching='on', serverA_addr=self.dnsserversA_addr1,
                         serverB_addr=self.dnsserversB_addr1, serverA_domains=self.dnsserversA_domain)
        self.MPLS1 = self.get_label_id(label_names=[self.drive_data['all_wan_labels'][0]], int_type="wan")
        self.INET1 = self.get_label_id(label_names=[self.drive_data['all_wan_labels'][2]], int_type="wan")
        BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": self.MPLS1, "backup": []},
                     'boostTraffic': True,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["local_breakout"],
                                        "localBreakout": {"primary": self.INET1, "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO_vrf(BIOdetail=BIOdetail)
        self.applyBIO(BIO=self.BIO1, sps=[self.sp1, self.sp2])