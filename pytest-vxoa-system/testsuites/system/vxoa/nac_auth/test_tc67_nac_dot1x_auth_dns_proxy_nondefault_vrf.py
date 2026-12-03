import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_dot1x_auth,
    pytest.mark.test_tc67_nac_dot1x_auth_dns_proxy_nondefault_vrf
]
class TestTC67NACDot1xAuthDNSProxyNonDefaultVRF(SystemVxoaNACAuthTemp, TestCase):
    """
        VXOA-xxxxx: Verify dns proxy with nac authentication + segmentaation enabled
        Test Steps:
            1. Enable segmentation
            2. Add loopback interface on appliance in non-default vrf.
            3. Configure dns proxy on appliance
            4. Configure mac authentication on appliance lan interface.
            5. Fetch URL from TG.
            6. Verify flow on orch.
        Topology:

        Supported VXOA version: 9.5.4+
        Feature: NAC Authentication
        Keyword: NAC Authentication
        Category/Group: NAC Authentication
    """

    def init(self):
        pass

    def test_tc67_nac_dot1x_auth_dns_proxy_nondefault_vrf(self):
        self.vrf_init()
        self.enable_vrf()
        self.add_segments()
        time.sleep(120)
        self.enable_subnet_sharing_per_vrf(sps=[self.sp1, self.sp2], vrf=self.all_segments[0])
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.dep_interfaces[1]], vrfs=[self.all_segments[0]],
                                           zones=["Default"], only_vrf_update=True)
        self.addloopback_vrf(sps=[self.sp1], interface=self.loopbackint, ip=self.loopbackip, mask=self.loopbackmask, vrf=self.all_segments[0],
                             zone=self.loopbackzone)
        self.addSecurityPolicy_vrf(src_zone='Default', dst_zone='Default', src_segment=self.all_segments[0],
                                   dst_segment='Default', action="allow")
        self.configure_mac_auth(self.sp1)
        self.tg_client1['tgsess'].execute("route add default gw %s" % self.tg_route_subnet_gws[1])
        self.tg_client1['tgsess'].execute(("sed -i '1i nameserver " + lab_credentials.get('ip_0385') + "' /etc/resolv.conf"))
        self.tg_client1['tgsess'].execute("systemctl start systemd-resolved.service")
        self.tg_client1['tgsess'].execute("sudo systemd-resolve --flush-caches")
        self.seg_id = self.get_segment_id(segment=self.all_segments[0])


        dns_proxy_data = {
            self.seg_id: { "enable": True, "interface": self.loopbackint,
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

        self.tg_client1['tgsess'].execute("nohup curl %s &" % self.dns_domains[1])
        time.sleep(10)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)", auth_type="MAC")
        list(map(lambda x: x.execute("active-flows reset-all"), self.allspsessions))
        time.sleep(30)
        dns_proxy_cache_data = {"vrfId": self.seg_id}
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
             'value': self.loopbackip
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
        applianceRestDeleteBySp(RestURL.DNS_PROXY + "/%s" % self.seg_id, self.sp1)
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.dep_interfaces[1]],
                                           vrfs=['Default'], zones=["Default"],
                                           only_vrf_update=True)
        self.delete_segments()
        self.disable_vrf()
        self.tg_client1['tgsess'].execute("route del default gw %s" % self.tg_route_subnet_gws[1])


