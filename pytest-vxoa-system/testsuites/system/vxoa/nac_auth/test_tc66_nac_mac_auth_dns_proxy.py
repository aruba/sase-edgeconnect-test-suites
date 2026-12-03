import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_mac_auth,
    pytest.mark.test_tc66_nac_mac_auth_dns_proxy
]
class TestTC66NACMacAuthDNSProxy(SystemVxoaNACAuthTemp, TestCase):
    """
        VXOA-xxxxx: Verify dns proxy with nac authentication + segmentaation disabled
        Test Steps:
            1. Add loopback interface on appliance
            2. Configure dns proxy on appliance
            3. Configure mac auth on appliance lan interface
            4. Fetch URL from TG.
            5. Verify flow on orch.
        Topology:

        Supported VXOA version: 9.5.4+
        Feature: NAC Authentication
        Keyword: NAC Authentication
        Category/Group: NAC Authentication
    """

    def init(self):
        pass

    def test_tc66_nac_mac_auth_dns_proxy(self):
        self.configure_mac_auth(self.sp1)
        self.tg_client1['tgsess'].execute(("route add default gw " + lab_credentials.get('ip_0957')))
        self.tg_client1['tgsess'].execute(("sed -i '1i nameserver " + lab_credentials.get('ip_0385') + "' /etc/resolv.conf"))
        self.tg_client1['tgsess'].execute("systemctl start systemd-resolved.service")
        self.tg_client1['tgsess'].execute("sudo systemd-resolve --flush-caches")
        self.addloopback(sps=[self.sp1], interface=self.loopbackint, ip=self.loopbackip, mask=self.loopbackmask)

        dns_proxy_data = {
            "0": { "enable": True, "interface": self.loopbackint,
                   "profile": {
                       "profile_A": {
                           "servers": self.dns_servers[0], "caching": "on"
                       },
                       "profile_B": {
                           "servers": self.dns_servers[1], "caching": "on"
                       }
                   },
                   "domaingroup": {
                       "group_A": {
                           "domains": self.dns_domains[0]
                       }
                   },
                   "map": {
                       "map1": {
                           "prio": {
                               "10": {
                                   "match": "domain_group:group_A",
                                   "set": "profile_name:profile_A",
                                   "comment": ""
                               },
                               "65535": {
                                   "match": "any",
                                   "set": "profile_name:profile_B",
                                   "comment": ""
                               }
                           }
                       }
                   },
                   "active": "map1"
                   }
        }
        appliancePostBySp(RestURL.DNS_PROXY, dns_proxy_data, self.sp1)
        self.tg_client1['tgsess'].execute("curl " + self.dns_domains[1])
        time.sleep(10)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)", auth_type="MAC")

        list(map(lambda x: x.execute("active-flows reset-all"), self.allspsessions))
        time.sleep(30)
        dns_proxy_cache_data = {}
        appliancePostBySp(RestURL.CLEAR_DNS_PROXY_CACHE, dns_proxy_cache_data, self.sp1)
        time.sleep(5)
        self.tg_client1['tgsess'].execute("nohup curl %s &" % self.dns_domains[0])
        time.sleep(5)
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Rx Action',
             'value': 'Passthrough_Voice_lan0'
             },

        ]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client1['datapath_ip'], dst_ip=self.loopbackip,
                                          sp=self.sp1, port=53, multiple_details=True,
                                          expected_flow_details=expected_flow_details))

        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'Passthrough_INET1_Default'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Rx Action',
             'value': 'Passthrough_INET1_Default'
             },
            {'section': 'NAT',
             'sub_section': 'WAN SNAT',
             'flow_field': 'Original IP',
             'value': (lab_credentials.get('ip_1141'))
             }

        ]
        assert_true(self.verifyFlowDetail(src_ip=self.loopbackip, dst_ip=self.dns_servers[0],
                                          sp=self.sp1, port=53, multiple_details=True,
                                          expected_flow_details=expected_flow_details))

    def tearDown(self):
        self.tg_client1['tgsess'].execute("sed -i -e '1d' /etc/resolv.conf")
        self.remove_nac_config(self.sp1)
        self.deleteLoopback(sp=self.sp1, interfaces=[self.loopbackint])
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])
        applianceRestDeleteBySp(RestURL.DNS_PROXY + "/0", self.sp1)
        self.tg_client1['tgsess'].execute(("route del default gw " + lab_credentials.get('ip_0957')))


